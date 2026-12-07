from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.db.models import Sum
from django.db.models.fields.json import KeyTextTransform
from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response

from apps.identity.permissions import IsActiveStaff, require_permission
from apps.identity.serializers import StrictSerializer
from common.api import CookieMutationAPIView

from .models import ExternalReceipt, OrderBatch, OrderItem, ServiceSession
from .services import OPEN_STATES
from .settlement import NET_RECEIPT

VOID_ITEMS = ("CANCELLED", "REJECTED")
ZERO = Decimal("0.00")


class PeriodInput(StrictSerializer):
    period = serializers.ChoiceField(
        choices=["today", "yesterday", "week", "month", "year", "custom"], default="today"
    )
    start = serializers.DateField(required=False)
    end = serializers.DateField(required=False)

    def validate(self, attrs):
        start, end = attrs.get("start"), attrs.get("end")
        if attrs["period"] == "custom" and (not start or not end or start > end or end == date.max):
            raise serializers.ValidationError("Informe um período válido.")
        return attrs


def report_dates(today, data):
    match data["period"]:
        case "custom":
            return data["start"], data["end"]
        case "yesterday":
            yesterday = today - timedelta(days=1)
            return yesterday, yesterday
        case "week":
            return today - timedelta(days=today.weekday()), today
        case "month":
            return today.replace(day=1), today
        case "year":
            return today.replace(month=1, day=1), today
        case _:
            return today, today


class SalesReportView(CookieMutationAPIView):
    permission_classes = [IsActiveStaff]

    def get(self, request):
        require_permission(request.auth, "VIEW_REPORTS")
        query = PeriodInput(data=request.query_params)
        query.is_valid(raise_exception=True)
        unit = request.auth.staff.unit
        zone = ZoneInfo(unit.timezone)
        start, end = report_dates(timezone.localdate(timezone=zone), query.validated_data)
        lower = datetime.combine(start, time.min, zone)
        upper = datetime.combine(end + timedelta(days=1), time.min, zone)

        sessions = ServiceSession.objects.filter(unit=unit)
        closed = sessions.filter(status="CLOSED", closed_at__gte=lower, closed_at__lt=upper)
        open_sessions = sessions.filter(
            status__in=OPEN_STATES, opened_at__gte=lower, opened_at__lt=upper
        )
        orders = OrderBatch.objects.filter(
            session__unit=unit, created_at__gte=lower, created_at__lt=upper
        )
        items = OrderItem.objects.filter(batch__session__unit=unit)
        billable = items.exclude(status__in=VOID_ITEMS)
        sold = billable.filter(batch__session__in=closed)
        receipts = ExternalReceipt.objects.filter(session__unit=unit)

        sales = sold.aggregate(total=Sum("line_total"))["total"] or ZERO
        consumption = (
            billable.filter(batch__in=orders).aggregate(total=Sum("line_total"))["total"] or ZERO
        )
        methods = list(
            receipts.filter(created_at__gte=lower, created_at__lt=upper)
            .values("method")
            .annotate(total=Sum(NET_RECEIPT))
            .order_by("method")
        )
        received = sum((row["total"] for row in methods), ZERO)
        pending_consumption = (
            billable.filter(batch__session__in=open_sessions).aggregate(total=Sum("line_total"))[
                "total"
            ]
            or ZERO
        )
        pending_received = (
            receipts.filter(session__in=open_sessions).aggregate(total=Sum(NET_RECEIPT))["total"]
            or ZERO
        )
        closed_count = closed.count()
        products = (
            sold.values("product_id", name=KeyTextTransform("name", "snapshot"))
            .annotate(
                quantity=Sum("quantity"),
                total=Sum("line_total"),
            )
            .order_by("-quantity", "product_id", "name")[:10]
        )
        categories = (
            sold.values(name=KeyTextTransform("category_name", "snapshot"))
            .annotate(
                total=Sum("line_total"),
            )
            .order_by("-total", "name")
        )
        return Response(
            {
                "unit": unit.name,
                "start": start,
                "end": end,
                "sales": str(sales),
                "received": str(received),
                "consumption": str(consumption),
                "pending": str(pending_consumption - pending_received),
                "closed": closed_count,
                "orders": orders.count(),
                "average": f"{sales / closed_count:.2f}" if closed_count else str(ZERO),
                "canceled": items.filter(
                    status__in=VOID_ITEMS, updated_at__gte=lower, updated_at__lt=upper
                ).count(),
                "products": [{**row, "total": str(row["total"])} for row in products],
                "categories": [
                    {"name": row["name"] or "Sem categoria registrada", "total": str(row["total"])}
                    for row in categories
                ],
                "methods": [
                    {
                        "name": ExternalReceipt.Method(row["method"]).label,
                        "total": str(row["total"]),
                    }
                    for row in methods
                ],
            }
        )
