# Graph Report - tapserve-novo  (2026-12-10)

## Corpus Check
- 441 files · ~270,413 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .css 14, .example 8, (none) 5)

## Summary
- 3784 nodes · 13787 edges · 160 communities (112 shown, 48 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1562 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e0e365e1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- identity/platform.py
- post_with_csrf
- request
- AuditEvent
- lib/api.ts
- platform_points.py
- orders/views.py
- .post
- uuid
- shipping.py
- config/urls.py
- test_google_login.py
- Conflict
- Icon
- env
- ESTADO_DO_PROJETO.md
- documents.tsx
- identity/views.py
- provisioning.py
- Project Operations Documentation
- test_commerce.py
- record
- django_db
- realtime.py
- Build and Secret Validation
- test_saas_billing.py
- site/package.json
- test_update.py
- OwnerScreen.tsx
- google-identity.test.mjs
- access/services.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- fetch_signing_keys
- test_distributed_realtime.py
- compilerOptions
- LoadingSkeleton
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- PlatformCommerce.tsx
- subprocess
- google_login.py
- video.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- identity/models.py
- SessionSettlement.tsx
- StaffScreen.tsx
- AdminBilling.tsx
- access/services.py
- GoogleLink.tsx
- Integrações comerciais do TapServe
- ProbeClient
- webhooks.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformPointManagement.tsx
- StrictSerializer
- PhysicalOrders.tsx
- TapServe Wordmark Design
- French Fries Demo Image
- accounts.py
- ExternalReceipt
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento final da landing page TapServe — 13/11/2026
- owner_client
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- ui.tsx
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- ref_node_assert
- 11. Entregas em ordem de execução
- demo.py
- Separate DEV and persistent QA environments
- pages.tsx
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- Product
- os
- populate
- Matriz de páginas e experiência
- test_foundation.py
- BLOQUEIOS_EXTERNOS.md
- access/views.py
- change_settlement
- re
- setup_platform.py
- RealtimeConnection
- video_metadata.py
- DeviceAuthentication
- Entrega do site TapServe V3
- catalog/views.py
- billing/views.py
- test_local_environments.py
- Implantação e recuperação do TapServe
- ActivationDetailsInput
- owner-redesign.test.mjs
- QA técnico — 13/11/2026
- browser.mjs
- Socket
- change_request
- local-env.test.mjs
- RequestOutput
- customer-refinement.mjs
- ref_react
- verify_environment.py
- Command
- token
- Form
- Input
- NoRedirect
- workspace_media
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- 0002_plans.py
- 0008_commercial_plans.py
- 0005_product_applied_option_groups_and_more.py
- Command
- 0014_remove_servicerequest_request_kind_valid_and_more.py

## God Nodes (most connected - your core abstractions)
1. `request()` - 129 edges
2. `post_with_csrf()` - 122 edges
3. `AuditEvent` - 121 edges
4. `Conflict` - 117 edges
5. `StrictSerializer` - 103 edges
6. `ServicePoint` - 100 edges
7. `owner_client()` - 99 edges
8. `OrderItem` - 96 edges
9. `customer()` - 94 edges
10. `record()` - 88 edges

## Surprising Connections (you probably didn't know these)
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py
- `Auditoria visual e funcional concluída` --references--> `decode()`  [INFERRED]
  docs/site/REFINAMENTO_FINAL_LANDING_2026-11-13.md → frontend/src/features/staff/SectorAssignments.tsx

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (160 total, 48 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "identity/platform.py"
Cohesion: 0.10
Nodes (12): CompanyInput, CompanyOutput, Meta, IsPlatformOperator, PlatformAuthentication, PlatformCompanyView, PlatformIdentityOutput, PlatformLoginInput (+4 more)

### Community 2 - "post_with_csrf"
Cohesion: 0.07
Nodes (66): ItemEditInput, OrderBatch, Channel, Meta, OrderItem, Fulfillment, Meta, State (+58 more)

### Community 3 - "request"
Cohesion: 0.07
Nodes (78): Toast(), submit(), active, available, CatalogManagement(), closeEditor(), save(), entity() (+70 more)

### Community 4 - "AuditEvent"
Cohesion: 0.11
Nodes (30): AuditEvent, Meta, assert_no_refresh(), test_abandoned_mfa_session_cannot_open_staff_websocket(), scenario(), test_listener_failure_is_logged_closed_and_next_connection_resubscribes(), scenario(), unavailable() (+22 more)

### Community 5 - "lib/api.ts"
Cohesion: 0.10
Nodes (32): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+24 more)

### Community 6 - "platform_points.py"
Cohesion: 0.09
Nodes (21): audit_plate(), change_binding(), change_plate(), development_origin(), plate_data(), PlateInput, record_reading(), PlatformPlateList (+13 more)

### Community 7 - "orders/views.py"
Cohesion: 0.06
Nodes (44): PointOutput, Meta, live_devices(), PublicView, PublicProductImageView, ProductionItemOutput, Meta, work_items() (+36 more)

### Community 8 - ".post"
Cohesion: 0.16
Nodes (10): activate_owner(), CompanyOnboardingView, configure_initial_points(), create_registration(), memberships(), owner_session(), provision_owner(), GoogleResumeView (+2 more)

### Community 9 - "uuid"
Cohesion: 0.08
Nodes (43): Permission, SessionLifecycleEvent, Meta, RequestBoundaryMiddleware, test_public_menu_and_quote_enforce_scope_choices_and_stale_availability(), pin_client(), post_with_csrf(), test_company_and_sibling_unit_are_scoped_in_every_staff_method() (+35 more)

### Community 10 - "shipping.py"
Cohesion: 0.09
Nodes (20): cipher(), NoRedirects, ShippingConnection, settings_data(), access_token(), api(), authorization_url(), configured() (+12 more)

### Community 11 - "config/urls.py"
Cohesion: 0.04
Nodes (61): AdmissionClaimView, AdmissionDecisionView, AdmissionPollView, NfcAuthorizeView, RevokePointDevicesView, StaffAdmissionsView, CanManagePoints, PointMenuOptionDetailView (+53 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.25
Nodes (20): GoogleCredentialChallenge, GoogleIdentity, gis_start(), gis_submit(), post(), start(), test_existing_email_is_linked_only_after_password_authentication(), test_gis_activation_creates_owner_only_after_valid_invitation() (+12 more)

### Community 13 - "Conflict"
Cohesion: 0.05
Nodes (84): create_point_record(), validated(), validated_password(), CancelView, PlatformPlanChangeView, attempt(), run(), attach_label() (+76 more)

### Community 14 - "Icon"
Cohesion: 0.08
Nodes (51): Origem e fidelidade das interfaces, NotFound(), FulfillmentBadge(), Button(), CustomerHeader(), EmptyState(), Icon(), ParticipantChip() (+43 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (42): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+34 more)

### Community 16 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.12
Nodes (13): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente, Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério (+5 more)

### Community 17 - "documents.tsx"
Cohesion: 0.14
Nodes (13): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+5 more)

### Community 18 - "identity/views.py"
Cohesion: 0.11
Nodes (23): Role, Meta, ContextOutput, ListQuery, PasswordLoginInput, PinLoginInput, RoleOutput, Meta (+15 more)

### Community 19 - "provisioning.py"
Cohesion: 0.22
Nodes (5): Command, configure_unit(), assign_responsible(), provision_first_unit(), initialize_roles()

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "test_commerce.py"
Cohesion: 0.09
Nodes (36): admission_for(), active_device(), exchange(), usable_tag(), commercial_operation_allowed(), company_has_financial_access(), operation_restricted(), next_month() (+28 more)

### Community 22 - "record"
Cohesion: 0.06
Nodes (81): FulfillmentSelector(), QuantitySelector(), normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, afterFailedSubmission(), decodeCart() (+73 more)

### Community 24 - "django_db"
Cohesion: 0.02
Nodes (63): Migration, Migration, Migration, Migration, Migration, revoke_legacy_access(), Migration, Migration (+55 more)

### Community 25 - "realtime.py"
Cohesion: 0.13
Nodes (7): acquire(), audience(), connection_parameters(), DomainConsumer, listen(), renew(), socket_meta()

### Community 26 - "Build and Secret Validation"
Cohesion: 0.14
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "test_saas_billing.py"
Cohesion: 0.10
Nodes (63): create_checkout(), grace_days(), lock_managed_company(), require_capacity(), require_operation(), cancel_provider(), expire_canceled_periods(), queue_notifications() (+55 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "test_update.py"
Cohesion: 0.10
Nodes (39): resolve_staff(), StaffIdentity, StaffSessionAuthentication, Staff, Meta, checked_grants(), create_staff(), delete_staff() (+31 more)

### Community 30 - "OwnerScreen.tsx"
Cohesion: 0.12
Nodes (32): Checkout, GoogleConfig, Plan, phoneDisplay(), phoneValue(), validPhone(), methods, contractSteps (+24 more)

### Community 31 - "google-identity.test.mjs"
Cohesion: 0.07
Nodes (13): hooks, hooks, output, parent, report, root, { values }, port (+5 more)

### Community 32 - "access/services.py"
Cohesion: 0.06
Nodes (49): admission_data(), AdmissionDecision, decide_admission(), _decide_admission(), invalidate_admissions(), NfcActionInput, create_points(), batch_point_rows() (+41 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.20
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "fetch_signing_keys"
Cohesion: 0.17
Nodes (13): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, jwks_ttl(), provider_json(), signing_key(), verify_token() (+5 more)

### Community 37 - "test_distributed_realtime.py"
Cohesion: 0.08
Nodes (11): connection(), test_customer_profile(), test_committed_order_notifies_two_independent_native_asgi_processes(), scenario(), test_operational_profile(), test_lab_backup_never_overwrites_existing_archive(), test_lab_restore_rejects_non_disposable_or_nonlocal_configuration(), test_production_examples_preserve_transport_and_token_log_boundaries() (+3 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "LoadingSkeleton"
Cohesion: 0.07
Nodes (64): ErrorState(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), DeliveryAction(), ItemContent(), Operation(), load() (+56 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "PlatformCommerce.tsx"
Cohesion: 0.12
Nodes (19): addressFields, AddressFields(), Audit, boxFields, Code, Detail, Form(), NDEF() (+11 more)

### Community 44 - "subprocess"
Cohesion: 0.24
Nodes (6): database_arguments(), executable(), main(), configure_local_tokens(), main(), main()

### Community 45 - "google_login.py"
Cohesion: 0.09
Nodes (22): allow_request(), sign_in_owner(), signup_enabled(), authorize_intent(), callback_uri(), complete_link(), configured(), CredentialInput (+14 more)

### Community 46 - "video.py"
Cohesion: 0.19
Nodes (10): validate_video(), box(), element(), mp4_metadata(), webm_metadata(), test_video_content_validation_rejects_spoofs_oversize_and_missing_probe(), test_presence_counts_live_acknowledged_devices_and_expires(), test_video_accepts_large_bounded_content_and_rejects_mismatched_extension() (+2 more)

### Community 47 - "SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE"
Cohesion: 0.10
Nodes (19): 0. Instrução decisiva: integrações completas agora; credenciais depois, 10. Melhor Envio — integração completa preparada para preencher chaves depois, 11. Entrega física, entrega presencial e exceções, 12. Cancelamento, devolução, reembolso e garantia, 13. UI/UX, design e acesso, 15. Testes completos, cenários obrigatórios e migrações, 16. Ordem de execução e definição de pronto, 17. Entrega obrigatória do Codex ao finalizar (+11 more)

### Community 48 - "qa_postgres.py"
Cohesion: 0.32
Nodes (14): chunks(), check_identity(), environment(), main(), notify(), parameters(), prepare(), run() (+6 more)

### Community 49 - "Authentication Schema Configuration"
Cohesion: 0.14
Nodes (5): IdentityConfig, DeviceCookieScheme, PlatformCookieScheme, StaffCookieScheme, OrganizationsConfig

### Community 50 - "Prompts finais"
Cohesion: 0.10
Nodes (20): D01 — D01-demo-burger, D02 — D02-demo-fries, D03 — D03-demo-soda, D04 — D04-demo-water, D05 — D05-demo-brownie, D06 — D06-demo-milkshake, D07 — D07-demo-chicken, D08 — D08-demo-salad (+12 more)

### Community 51 - "identity/models.py"
Cohesion: 0.07
Nodes (50): DeviceAccess, Meta, DeviceAdmission, Meta, ServicePoint, Kind, Meta, connected_devices() (+42 more)

### Community 52 - "SessionSettlement.tsx"
Cohesion: 0.12
Nodes (23): count, dateLabel(), Group, periods, Report, ReportBreakdown(), SalesReportResults(), Action (+15 more)

### Community 53 - "StaffScreen.tsx"
Cohesion: 0.06
Nodes (52): ErrorBoundary, SecretInput(), SuccessContext, ToastProvider(), AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector() (+44 more)

### Community 54 - "AdminBilling.tsx"
Cohesion: 0.11
Nodes (31): subscriptionStatusPath, AdminBilling(), load(), save(), authorization, checks, notices, Billing (+23 more)

### Community 55 - "access/services.py"
Cohesion: 0.10
Nodes (22): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, PhotoOutput, Meta, available_products() (+14 more)

### Community 56 - "GoogleLink.tsx"
Cohesion: 0.20
Nodes (16): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+8 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "webhooks.py"
Cohesion: 0.12
Nodes (34): api(), AsaasRejected, AsaasUnavailable, hosted_checkout(), hosted_document(), json_body(), money(), resource() (+26 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformPointManagement.tsx"
Cohesion: 0.17
Nodes (21): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, readTag(), verifyTag(), Window (+13 more)

### Community 63 - "StrictSerializer"
Cohesion: 0.07
Nodes (31): AdmissionOutput, Meta, AdmissionQuery, OwnerContextView, TokenInput, CheckoutInput, OnboardingUpdateInput, UnitCreateInput (+23 more)

### Community 64 - "PhysicalOrders.tsx"
Cohesion: 0.13
Nodes (21): money(), monthlyQuote(), Contract(), changeStep(), checkout(), Summary(), PrimaryAction(), cardFields (+13 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "accounts.py"
Cohesion: 0.06
Nodes (65): AccountEmailView, AccountTokenView, ActivationCompanyInput, CompanyInput, OwnerLoginView, PasswordRecoveryView, PasswordResetView, ProvisionLogoutView (+57 more)

### Community 68 - "ExternalReceipt"
Cohesion: 0.33
Nodes (5): ExternalReceipt, Meta, Method, ExternalReceiptOutput, Meta

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.09
Nodes (19): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída (+11 more)

### Community 93 - "owner_client"
Cohesion: 0.07
Nodes (29): Role, test_menu_summary_uses_canonical_point_identification(), patch(), test_identifier_rotation_disable_association_and_qr_preserve_session(), test_video_upload_retry_replace_remove_range_and_failed_write_cleanup(), test_point_number_name_optional_reason_preserves_token_and_session(), test_reusable_groups_direct_options_quote_snapshots_and_scope(), test_staff_idempotency_same_name_soft_delete_and_revocation() (+21 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "ui.tsx"
Cohesion: 0.21
Nodes (9): App(), notFoundRoute, routeFor(), routes, root, route, render(), port (+1 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "ref_node_assert"
Cohesion: 0.06
Nodes (15): contrast(), css, luminance(), call, cancellations, concurrentPolicy, errors, launchers (+7 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "demo.py"
Cohesion: 0.30
Nodes (12): point_url(), admitted_device(), advance(), browser_request(), call(), new_batch(), scenarios(), validated() (+4 more)

### Community 103 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 104 - "pages.tsx"
Cohesion: 0.15
Nodes (35): Validações e evidências, Demo(), DesktopScreen(), journey, Journey(), NfcPlaque(), OperationFlow(), PhonePreview() (+27 more)

### Community 105 - "1. Identidade, layout e fotografia"
Cohesion: 0.50
Nodes (4): 1. Identidade, layout e fotografia, Card físico — regra visual obrigatória, Linguagem, Paleta

### Community 106 - "8. Comportamento responsivo"
Cohesion: 0.50
Nodes (4): 8. Comportamento responsivo, Desktop (≥ 1024 px), Mobile (320–767 px), Tablet (768–1023 px)

### Community 107 - "Termos de Uso do site institucional — minuta"
Cohesion: 0.20
Nodes (9): 1. Responsável e finalidade, 2. Conteúdo comercial, 3. Demonstração interativa, 4. Uso permitido e integridade, 5. Marca, conteúdo e imagens, 6. Links e aplicativos externos, 7. Privacidade, disponibilidade e responsabilidade, 8. Contato, versão e solução de questões (+1 more)

### Community 108 - "2. Navegação pública (sitemap)"
Cohesion: 0.67
Nodes (3): 2. Navegação pública (sitemap), Canais oficiais — regra obrigatória para todo o site, O que lançar primeiro

### Community 109 - "Auditoria jurídica e de dados — TapServe"
Cohesion: 0.18
Nodes (9): Segurança, privacidade e operação, Auditoria jurídica e de dados — TapServe, Bloqueio de lançamento e revisão, Capturas reais e acesso seguro, Escopo e método, Fontes oficiais consultadas em 13/11/2026, Funcionalidades e alegações comerciais, Inventário do site e decisão sobre cookies (+1 more)

### Community 110 - "Cancelamento e reembolso — minuta"
Cohesion: 0.22
Nodes (8): 1. Escopo e responsável, 2. Como iniciar uma solicitação, 3. Efeito, renovação e cobrança, 4. Arrependimento, reembolso e cobranças discutidas, 5. Implantação e material físico, 6. Dados após o encerramento, 7. Aprovação e consistência, Cancelamento e reembolso — minuta

### Community 111 - "Execução do site TapServe V3"
Cohesion: 0.22
Nodes (8): 14/11/2026 — Preloader do site, Conferências e ajustes finais, Decisões e conflitos registrados antes da implementação, Direção de arte, Execução do site TapServe V3, Fases em sequência, Fontes e escopo, Segurança da implementação

### Community 112 - "Product"
Cohesion: 0.06
Nodes (42): Migration, Category, Meta, Menu, Option, Meta, OptionGroup, Meta (+34 more)

### Community 113 - "os"
Cohesion: 0.18
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 114 - "populate"
Cohesion: 0.22
Nodes (14): atomic_write(), credential_path(), credentials(), ensure(), load_manifest(), make_catalog(), make_point(), populate() (+6 more)

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 118 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.21
Nodes (6): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release

### Community 119 - "access/views.py"
Cohesion: 0.07
Nodes (31): CreateInput, AccessInput, DeviceOutput, Meta, IdentifierInput, PointBatchInput, PointBatchOutput, PointInput (+23 more)

### Community 120 - "change_settlement"
Cohesion: 0.27
Nodes (8): identity(), settle(), change_settlement(), ExternalReceiptInput, ReceiptReverseInput, SessionCommand, SessionReopenInput, race()

### Community 121 - "re"
Cohesion: 0.21
Nodes (3): Migration, number_existing_tables(), validate_traceability()

### Community 124 - "video_metadata.py"
Cohesion: 0.27
Nodes (5): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader

### Community 126 - "Entrega do site TapServe V3"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original (+4 more)

### Community 127 - "catalog/views.py"
Cohesion: 0.04
Nodes (53): CatalogSchema, search_catalog(), AssociationIds, CategoryInput, Meta, CategoryOutput, Meta, GroupInput (+45 more)

### Community 128 - "billing/views.py"
Cohesion: 0.10
Nodes (33): onboarding_data(), configured(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), subscription_allows_access(), usage_for() (+25 more)

### Community 130 - "test_local_environments.py"
Cohesion: 0.11
Nodes (4): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 132 - "ActivationDetailsInput"
Cohesion: 0.22
Nodes (8): ActivationDetailsInput, ActivationRegisterInput, ContactInput, EmailInput, LoginInput, RegisterInput, ActivationCompleteInput, CompleteInput

### Community 133 - "owner-redesign.test.mjs"
Cohesion: 0.39
Nodes (7): focusObscured(), keyboardGeometry(), watchMobileKeyboard(), clearGeometry(), schedule(), update(), hook

### Community 134 - "QA técnico — 13/11/2026"
Cohesion: 0.33
Nodes (6): Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados

### Community 135 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 139 - "change_request"
Cohesion: 0.24
Nodes (4): change_request(), RequestCommand, StaffRequestCommand, claim()

### Community 141 - "RequestOutput"
Cohesion: 0.29
Nodes (5): PublicRequestsView, RequestOutput, Meta, RequestQuery, requests()

### Community 142 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 143 - "ref_react"
Cohesion: 0.11
Nodes (25): ActionNotice, ActionPopup(), ConfirmDialog(), Feedback(), Modal(), PendingChanges(), Call, CallAction() (+17 more)

### Community 144 - "verify_environment.py"
Cohesion: 0.26
Nodes (6): validate_destination(), Command, client(), order(), expect(), post()

### Community 146 - "token"
Cohesion: 0.20
Nodes (11): attempt(), upload(), b64(), google(), provider(), number(), token(), rotated() (+3 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1191 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **48 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `test_saas_billing.py` to `access/services.py`, `billing/views.py`, `identity/platform.py`, `accounts.py`, `platform_points.py`, `demo.py`, `Conflict`, `Auditoria jurídica e de dados — TapServe`, `Product`, `populate`, `provisioning.py`, `test_commerce.py`, `webhooks.py`?**
  _High betweenness centrality (0.302) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `test_saas_billing.py`?**
  _High betweenness centrality (0.299) - this node is a cross-community bridge._
- **Are the 78 inferred relationships involving `AuditEvent` (e.g. with `_decide_admission()` and `NfcAuthorizeView`) actually correct?**
  _`AuditEvent` has 78 INFERRED edges - model-reasoned connections that need verification._
- **Should `identity/platform.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._