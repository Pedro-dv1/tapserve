from common.registration_mode import commercial_path as path

from . import owner, platform, shipping

urlpatterns = [
    path("commerce/orders/", owner.OrdersView.as_view()),
    path("commerce/units/", owner.UnitsView.as_view()),
    path("commerce/quotes/", owner.QuoteView.as_view()),
    path("commerce/representative/reserve/", owner.ReserveView.as_view()),
    path("commerce/orders/<uuid:identifier>/payment/", owner.OrderPaymentView.as_view()),
    path("commerce/shipments/<uuid:identifier>/", owner.ShipmentOwnerView.as_view()),
    path("commerce/contract/card/", owner.CardView.as_view()),
    path("commerce/contract/action/", owner.ContractActionView.as_view()),
    path("commerce/webhooks/melhor-envio/", shipping.webhook),
    path("platform/commerce/settings/", platform.SettingsView.as_view()),
    path("platform/commerce/operators/", platform.OperatorsView.as_view()),
    path(
        "platform/commerce/operators/<int:identifier>/disable/",
        platform.OperatorDisableView.as_view(),
    ),
    path("platform/commerce/codes/", platform.CodesView.as_view()),
    path("platform/commerce/codes/<uuid:identifier>/revoke/", platform.RevokeCodeView.as_view()),
    path("platform/commerce/orders/", platform.OrdersView.as_view()),
    path("platform/commerce/orders/<uuid:identifier>/", platform.DetailView.as_view()),
    path("platform/commerce/orders/<uuid:identifier>/finance/", platform.FinanceView.as_view()),
    path("platform/commerce/tags/", platform.TagsView.as_view()),
    path("platform/commerce/tags/scan/", platform.TagScanView.as_view()),
    path("platform/commerce/tags/<str:identifier>/", platform.TagView.as_view()),
    path("platform/commerce/shipments/<uuid:identifier>/", platform.ShipmentView.as_view()),
    path("platform/commerce/cases/", platform.CasesView.as_view()),
    path("platform/commerce/cases/<uuid:identifier>/", platform.CaseView.as_view()),
    path("platform/commerce/melhor-envio/start/", platform.OAuthStartView.as_view()),
    path("platform/commerce/melhor-envio/callback/", platform.OAuthCallbackView.as_view()),
    path("platform/commerce/pending/", platform.PendingView.as_view()),
    path("platform/commerce/pending/<str:identifier>/retry/", platform.RetryEventView.as_view()),
    path("platform/commerce/audit/", platform.AuditView.as_view()),
]
