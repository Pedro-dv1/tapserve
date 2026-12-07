from django.urls import path

from common.registration_mode import commercial_only

from . import accounts, activation, google_login, views
from .webhooks import asaas_webhook

urlpatterns = [
    path("auth/register/", accounts.RegisterView.as_view()),
    path("auth/verify-email/", accounts.AccountTokenView.as_view()),
    path("auth/resend-verification/", accounts.AccountEmailView.as_view()),
    path("auth/login/", accounts.OwnerLoginView.as_view()),
    path("auth/google/", google_login.GoogleView.as_view()),
    path("auth/google/challenge/", google_login.GoogleChallengeView.as_view()),
    path("auth/google/credential/", google_login.GoogleCredentialView.as_view()),
    path("auth/google/callback/", google_login.GoogleCallbackView.as_view()),
    path("auth/google/resume/", google_login.GoogleResumeView.as_view()),
    path("auth/password/recovery/", accounts.PasswordRecoveryView.as_view()),
    path("auth/password/reset/", accounts.PasswordResetView.as_view()),
    path("auth/contexts/", accounts.OwnerContextView.as_view()),
    path("onboarding/company/", commercial_only(accounts.CompanyOnboardingView.as_view())),
    path("onboarding/logout/", accounts.ProvisionLogoutView.as_view()),
    path("onboarding/units/", views.UnitsView.as_view()),
    path("onboarding/status/", views.OnboardingStatusView.as_view()),
    path("onboarding/complete/", views.OnboardingCompleteView.as_view()),
    path("platform/activation-codes/", activation.ActivationCodesView.as_view()),
    path("platform/activation-codes/<uuid:identifier>/revoke/", activation.RevokeActivationCodeView.as_view()),
]

urlpatterns += [
    path(route, commercial_only(view)) for route, view in (
        ("billing/plans/", views.PlansView.as_view()),
        ("billing/checkouts/", views.CheckoutsView.as_view()),
        ("billing/subscription/", views.SubscriptionView.as_view()),
        ("billing/payments/", views.PaymentsView.as_view()),
        ("billing/payments/<int:identifier>/", views.PaymentsView.as_view()),
        ("billing/payments/<int:identifier>/pix/", views.PaymentPixView.as_view()),
        ("billing/plan-changes/", views.PlanChangeView.as_view()),
        ("billing/cancel/", views.CancelView.as_view()),
        ("billing/webhooks/asaas/", asaas_webhook),
        ("platform/billing/<str:section>/", views.PlatformBillingView.as_view()),
        ("platform/billing/webhooks/<int:identifier>/retry/", views.PlatformReplayView.as_view()),
        ("platform/billing/changes/<int:identifier>/close/", views.PlatformPlanChangeView.as_view()),
        ("platform/billing/changes/<int:identifier>/apply/", views.PlatformPlanApplyView.as_view()),
        ("platform/billing/test/<uuid:identifier>/", views.PlatformTestView.as_view()),
    )
]
