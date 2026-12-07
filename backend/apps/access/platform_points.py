from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.http import HttpResponse
from django.urls import path
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.catalog.models import Menu
from apps.commerce.models import Tag
from apps.commerce.services import READY
from apps.identity.models import PlatformAuditEvent
from apps.identity.platform import PlatformView, lock_platform_admin
from apps.identity.serializers import ListQuery
from apps.identity.services import rate_limit
from apps.organizations.models import Company, Unit
from common.idempotency import Conflict, remember, replay
from common.registration_mode import activation_code_mode

from .models import ServicePoint
from .platform_nfc import PlateInput, change_plate, development_origin, plate_data
from .qr import qr_name, qr_response, svg_for
from .serializers import PointBatchInput, PointInput, PointOutput, PointUpdateInput
from .services import (
    batch_point_rows,
    check_point_duplicates,
    create_unit_points,
    filter_points,
    point_url,
    update_point,
)

MAX_QR_EXPORT = 100


class CreateInput(PointInput):
    active = serializers.BooleanField(default=True)


def validated(serializer, payload):
    fields = serializer(data=payload)
    fields.is_valid(raise_exception=True)
    return fields.validated_data


def render_point(point, *, detail=False):
    tag = next(iter(point.platform_tags), None)
    data = {**PointOutput(point).data, "label": point.label, "plate": plate_data(tag, with_url=detail)}
    if detail:
        data["url"] = point_url(point)
    return data


class PlatformPointAccess(PlatformView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not activation_code_mode():
            raise NotFound()
        if request.method in {"POST", "PATCH"}:
            rate_limit(f"platform-points:{request.auth.pk}", 90, 60)

    def unit(self, company_id, unit_id, *, lock=False, require_active=True):
        units = Unit.objects.select_related("company").filter(pk=unit_id, company_id=company_id)
        if lock:
            # ASVS V8: every mutator checks the company-to-unit scope before touching a point.
            companies = Company.objects.select_for_update().filter(pk=company_id)
            if require_active:
                companies = companies.filter(active=True)
                units = units.filter(active=True)
            if not companies.first():
                raise NotFound()
            units = units.select_for_update(of=("self",))
        unit = units.first()
        if not unit:
            raise NotFound()
        return unit

    def points(self, unit):
        return ServicePoint.objects.filter(unit=unit).prefetch_related(Prefetch(
            "tag_set", queryset=Tag.objects.filter(revoked_at__isnull=True, state__in=READY),
            to_attr="platform_tags",
        ))

    def point(self, unit, identifier):
        point = self.points(unit).filter(pk=identifier).first()
        if not point:
            raise NotFound()
        return point


class PlatformPointList(PlatformPointAccess):
    def get(self, request, company_id, unit_id):
        unit = self.unit(company_id, unit_id)
        points = self.points(unit)
        linked = Q(type="TABLE", tag__revoked_at__isnull=True, tag__state__in=READY)
        stats = points.aggregate(
            tables=Count("pk", filter=Q(type="TABLE"), distinct=True),
            active_count=Count("pk", filter=Q(active=True), distinct=True),
            qr=Count("pk", filter=Q(active=True, access_enabled=True, qr_enabled=True), distinct=True),
            linked=Count("pk", filter=linked, distinct=True),
            verified=Count("pk", filter=linked & Q(
                tag__checked_at__isnull=False, tag__verified_origin=settings.PUBLIC_APP_ORIGIN,
            ), distinct=True),
        )
        stats["active"] = stats.pop("active_count")
        stats["pending"] = stats["linked"] - stats["verified"]
        operational = unit.active and unit.company.active
        if not operational:
            stats["qr"] = 0
        query = validated(ListQuery, request.query_params)
        pager = PageNumberPagination()
        ordered = filter_points(points, query).order_by("number", "name", "id")
        page: list[ServicePoint] | None = pager.paginate_queryset(ordered, request)
        response = pager.get_paginated_response([render_point(point) for point in (page or [])])
        response.data.update({
            "company": unit.company.name, "unit": unit.name,
            "operational": operational, "paused": unit.new_orders_paused, "stats": stats,
            "development_origin": development_origin(),
            "menus": list(Menu.objects.filter(unit=unit, active=True).order_by("name", "id").values("id", "name")[:100]),
        })
        return response

    def post(self, request, company_id, unit_id):
        return create_points(
            self, request, company_id, unit_id, validated(CreateInput, request.data), batch=False,
        )


class PlatformPointBatch(PlatformPointAccess):
    def post(self, request, company_id, unit_id):
        return create_points(
            self, request, company_id, unit_id, validated(PointBatchInput, request.data), batch=True,
        )


@transaction.atomic
def create_points(view, request, company_id, unit_id, data, *, batch):
    operator = lock_platform_admin(request.auth)
    unit = view.unit(company_id, unit_id, lock=True)
    actor, target = f"platform:{operator.pk}", str(unit.pk)
    action = "PLATFORM_POINT_BATCH" if batch else "PLATFORM_POINT_CREATE"
    previous = replay(actor, action, target, data["idempotency_key"], data)
    if previous:
        return Response(previous.response, status=previous.status)
    rows = batch_point_rows(data) if batch else [data]
    check_point_duplicates(unit, rows)
    points = create_unit_points(unit, rows)
    PlatformAuditEvent.objects.bulk_create([
        PlatformAuditEvent(operator=operator, action="POINT_CREATED", resource_id=str(point.pk))
        for point in points
    ])
    response = {"points": PointOutput(points, many=True).data}
    remember(unit, actor, action, target, data["idempotency_key"], data, response, 201)
    return Response(response, status=201)


class PlatformPointDetail(PlatformPointAccess):
    def get(self, request, company_id, unit_id, identifier):
        unit = self.unit(company_id, unit_id)
        return Response(render_point(self.point(unit, identifier), detail=True), headers={
            "Cache-Control": "private, no-store",
        })

    @transaction.atomic
    def patch(self, request, company_id, unit_id, identifier):
        data = validated(PointUpdateInput, request.data)
        operator = lock_platform_admin(request.auth)
        unit = self.unit(company_id, unit_id, lock=True)
        point = ServicePoint.objects.select_for_update().filter(unit=unit, pk=identifier).first()
        if not point:
            raise NotFound()
        if data.get("name") and ServicePoint.objects.filter(
            unit=unit, name__iexact=data["name"],
        ).exclude(pk=point.pk).exists():
            raise Conflict("Nome já cadastrado nesta unidade.")
        update_point(point, data)
        PlatformAuditEvent.objects.create(
            operator=operator, action="POINT_UPDATED", resource_id=str(point.pk), reason=data["reason"],
        )
        return Response(PointOutput(point).data)


class PlatformPointQr(PlatformPointAccess):
    def get(self, request, company_id, unit_id, identifier, kind):
        if kind not in {"svg", "png", "print"}:
            raise NotFound()
        unit = self.unit(company_id, unit_id)
        point = self.point(unit, identifier)
        if not point.qr_enabled:
            raise NotFound()
        filename = f"{slugify(unit.company.name)[:40]}-{slugify(unit.name)[:40]}-{qr_name(point)}"
        return qr_response(point, kind, filename)


class PlatformPointExport(PlatformPointAccess):
    def get(self, request, company_id, unit_id):
        unit = self.unit(company_id, unit_id)
        query = validated(ListQuery, request.query_params)
        points = filter_points(ServicePoint.objects.filter(unit=unit, qr_enabled=True), query)
        points = list(points.order_by("number", "name", "id")[:MAX_QR_EXPORT + 1])
        if len(points) > MAX_QR_EXPORT:
            raise ValidationError("Use os filtros para exportar até 100 pontos por arquivo.")
        if not points:
            raise NotFound()
        company_folder = slugify(unit.company.name)[:60] or str(unit.company_id)
        unit_folder = slugify(unit.name)[:60] or str(unit.pk)
        output = BytesIO()
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            for point in points:
                archive.writestr(f"{company_folder}/{unit_folder}/{qr_name(point)}.svg", svg_for(point))
        response = HttpResponse(output.getvalue(), content_type="application/zip")
        response["Content-Disposition"] = f'attachment; filename="{company_folder}-{unit_folder}-qr.zip"'
        response["Cache-Control"] = "private, no-store"
        return response


class PlatformPointPlate(PlatformPointAccess):
    @transaction.atomic
    def post(self, request, company_id, unit_id, identifier):
        data = validated(PlateInput, request.data)
        operator = lock_platform_admin(request.auth)
        unit = self.unit(
            company_id, unit_id, lock=True, require_active=data["action"] not in {"UNLINK", "REVOKE"},
        )
        point = self.point(unit, identifier)
        tag = change_plate(operator, point, data)
        return Response({"plate": plate_data(tag, with_url=True)}, headers={
            "Cache-Control": "private, no-store",
        })


class PlatformPlateList(PlatformPointAccess):
    def get(self, request, company_id, unit_id):
        self.unit(company_id, unit_id)
        query = validated(ListQuery, request.query_params)
        plates = Tag.objects.filter(
            operational_company_id=company_id, revoked_at__isnull=True,
        ).select_related("point__unit").order_by("code")
        if search := query["search"]:
            plates = plates.filter(Q(code__icontains=search) | Q(point__name__icontains=search))
        pager = PageNumberPagination()
        page: list[Tag] | None = pager.paginate_queryset(plates, request)
        return pager.get_paginated_response([{
            "code": tag.pk, "version": tag.binding_version,
            "location": f"{tag.point.unit.name} · {tag.point.label}" if tag.point else None,
        } for tag in (page or [])])


urlpatterns = [
    path("", PlatformPointList.as_view()),
    path("batch/", PlatformPointBatch.as_view()),
    path("qr.zip", PlatformPointExport.as_view()),
    path("plates/", PlatformPlateList.as_view()),
    path("<uuid:identifier>/", PlatformPointDetail.as_view()),
    path("<uuid:identifier>/qr/<str:kind>/", PlatformPointQr.as_view()),
    path("<uuid:identifier>/nfc/", PlatformPointPlate.as_view()),
]
