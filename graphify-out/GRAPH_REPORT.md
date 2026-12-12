# Graph Report - tapserve-impressao-alertas  (2026-12-12)

## Corpus Check
- 449 files · ~273,816 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 33 file(s) not represented in the graph (top: .css 15, .example 8, (none) 5)

## Summary
- 3838 nodes · 13725 edges · 183 communities (104 shown, 79 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1328 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d78910bf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- Company
- payments.py
- request
- customer
- LoadingSkeleton
- realtime.py
- orders/views.py
- production.py
- post_with_csrf
- StrictSerializer
- test_activation_codes.py
- test_google_login.py
- commerce/platform.py
- owner-redesign.test.mjs
- env
- ui-regressions.mjs
- lib/api.ts
- catalog/views.py
- customer
- Project Operations Documentation
- access/services.py
- record
- re
- django_db
- config/urls.py
- Build and Secret Validation
- billing/views.py
- site/package.json
- AuditEvent
- OwnerScreen.tsx
- preview.mjs
- interventions.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- test_realtime.py
- test_settlement.py
- compilerOptions
- SessionSettlement.tsx
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- test_unit_branding.py
- subprocess
- google_login.py
- video.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- form-changes.test.mjs
- django_db_models_deletion
- StaffScreen.tsx
- test_foundation.py
- BLOQUEIOS_EXTERNOS.md
- frontend/tests/contrast.test.mjs
- Refinamento final da landing page TapServe — 13/11/2026
- Integrações comerciais do TapServe
- ProbeClient
- shipping.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformPointManagement.tsx
- OwnerContextView
- os
- TapServe Wordmark Design
- French Fries Demo Image
- test_saas_billing.py
- browser.mjs
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- QA técnico — 13/11/2026
- test_service_requests.py
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- ref_node_assert
- 11. Entregas em ordem de execução
- RequestBoundaryMiddleware
- Separate DEV and persistent QA environments
- pages.tsx
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- pytest
- google_login.py
- google-identity.test.mjs
- Matriz de páginas e experiência
- DomainConsumer
- ESTADO_DO_PROJETO.md
- settlement.py
- qa_node_probe.mjs
- token
- RealtimeConnection
- local-env.test.mjs
- AccountTokenView
- Entrega do site TapServe V3
- .put
- test_local_environments.py
- Implantação e recuperação do TapServe
- GroupInput
- Socket
- demo.py
- DeviceAuthentication
- NoRedirect
- customer-refinement.mjs
- ui-harness.tsx
- 0002_plans.py
- 0008_auditevent_details_auditevent_device_and_more.py
- HasDeviceAccess
- uuid
- 0008_commercial_plans.py
- 0010_mfa.py
- 0006_deviceadmission.py
- IsPlatformOperator
- orders/migrations/0001_initial.py
- OrderLineInput
- 0007_deviceaccess_tag.py
- 0004_planchangerequest.py
- 0005_product_applied_option_groups_and_more.py
- Command
- 0005_production_guards.py
- 0014_remove_servicerequest_request_kind_valid_and_more.py
- 0005_unit_menu_layout_unit_unit_menu_layout_valid.py
- access/migrations/0001_initial.py
- 0008_operational_nfc.py
- 0016_domainevent_payload_domainevent_recipient.py
- organizations/migrations/0001_initial.py
- 0003_subscription_last_polled_at.py
- 0009_planchangerequest_effective_due_and_more.py
- 0010_activation_code.py
- 0002_scope_guards.py
- 0004_operational_nfc.py
- 0002_integrity_guards.py
- 0005_idempotencyrecord.py
- 0009_staff_deleted_at.py
- 0012_platformoperator_role.py
- 0003_scope_guards.py
- 0008_orderbatch_notes.py
- 0010_terminal_item_guard.py
- 0002_unit_customer_edit_window_minutes_and_more.py
- 0006_unit_new_orders_paused.py
- 0007_unit_delivery_recipient.py

## God Nodes (most connected - your core abstractions)
1. `request()` - 133 edges
2. `post_with_csrf()` - 125 edges
3. `Conflict` - 113 edges
4. `AuditEvent` - 111 edges
5. `StrictSerializer` - 104 edges
6. `owner_client()` - 103 edges
7. `customer()` - 98 edges
8. `ServicePoint` - 92 edges
9. `OrderItem` - 92 edges
10. `record()` - 90 edges

## Surprising Connections (you probably didn't know these)
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
- `Auditoria visual e funcional concluída` --references--> `decode()`  [INFERRED]
  docs/site/REFINAMENTO_FINAL_LANDING_2026-11-13.md → frontend/src/features/staff/SectorAssignments.tsx
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (183 total, 79 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "Company"
Cohesion: 0.10
Nodes (46): checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), usage_for(), OwnerRegistration, Meta, Plan (+38 more)

### Community 2 - "payments.py"
Cohesion: 0.07
Nodes (63): api(), AsaasRejected, AsaasUnavailable, configured(), hosted_document(), json_body(), money(), resource() (+55 more)

### Community 3 - "request"
Cohesion: 0.05
Nodes (110): ConfirmDialog(), normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, Toast(), update(), removeParticipant() (+102 more)

### Community 4 - "customer"
Cohesion: 0.06
Nodes (48): DeviceAccess, Meta, cipher(), connected_devices(), digest(), live_devices(), Command, MfaChallenge (+40 more)

### Community 5 - "LoadingSkeleton"
Cohesion: 0.08
Nodes (49): FulfillmentBadge(), EmptyState(), LoadingSkeleton(), useSuccessToast(), Batch, decodeBatches(), DeliveryAction(), ItemContent() (+41 more)

### Community 6 - "realtime.py"
Cohesion: 0.11
Nodes (7): PlatformAuthentication, PlatformIdentityOutput, acquire(), socket_meta(), client_address(), test_forwarded_client_address_requires_explicit_proxy_trust(), test_pin_login_from_public_address_requires_https()

### Community 7 - "orders/views.py"
Cohesion: 0.06
Nodes (42): PointOutput, Meta, search_catalog(), ProductionItemOutput, Meta, work_items(), BatchOutput, Meta (+34 more)

### Community 8 - "production.py"
Cohesion: 0.03
Nodes (72): admission_data(), admission_for(), AdmissionClaimView, AdmissionDecision, AdmissionDecisionView, AdmissionOutput, Meta, AdmissionPollView (+64 more)

### Community 9 - "post_with_csrf"
Cohesion: 0.08
Nodes (50): Permission, Role, test_images_are_reencoded_and_invalid_content_is_rejected(), test_public_menu_and_quote_enforce_scope_choices_and_stale_availability(), patch(), test_identifier_rotation_disable_association_and_qr_preserve_session(), test_committed_order_notifies_two_independent_native_asgi_processes(), scenario() (+42 more)

### Community 10 - "StrictSerializer"
Cohesion: 0.05
Nodes (50): ActivationCompanyInput, CompanyInput, EmailInput, LoginInput, TokenInput, ActivationCodesView, ActivationCodeView, code_data() (+42 more)

### Community 11 - "test_activation_codes.py"
Cohesion: 0.13
Nodes (32): digest_code(), client(), code_mode(), generate(), operator(), registration(), test_code_is_rolled_back_after_provisioning_and_routes_stay_closed(), fail_after_creation() (+24 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.15
Nodes (24): jwks_ttl(), b64(), gis_start(), gis_submit(), post(), start(), test_existing_email_is_linked_only_after_password_authentication(), test_gis_activation_creates_owner_only_after_valid_invitation() (+16 more)

### Community 13 - "commerce/platform.py"
Cohesion: 0.06
Nodes (45): validated(), hosted_checkout(), PlatformPlanApplyView, PlatformPlanChangeView, PlatformReplayView, CommerceEvent, RepresentativeCode, ServiceCase (+37 more)

### Community 14 - "owner-redesign.test.mjs"
Cohesion: 0.39
Nodes (7): focusObscured(), keyboardGeometry(), watchMobileKeyboard(), clearGeometry(), schedule(), update(), hook

### Community 15 - "env"
Cohesion: 0.05
Nodes (42): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+34 more)

### Community 16 - "ui-regressions.mjs"
Cohesion: 0.11
Nodes (14): batches, frame(), item, longNote, ready, testOrderAlerts(), open(), call (+6 more)

### Community 17 - "lib/api.ts"
Cohesion: 0.06
Nodes (43): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+35 more)

### Community 18 - "catalog/views.py"
Cohesion: 0.05
Nodes (56): PublicView, PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, CategoryOutput, Meta (+48 more)

### Community 19 - "customer"
Cohesion: 0.10
Nodes (37): OrderBatch, Channel, Meta, ServiceSession, Meta, State, SessionParticipant, Meta (+29 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "access/services.py"
Cohesion: 0.13
Nodes (25): active_device(), usable_tag(), next_month(), commercial(), payload(), ready(), rep(), tag() (+17 more)

### Community 22 - "record"
Cohesion: 0.05
Nodes (106): Origem e fidelidade das interfaces, FulfillmentSelector(), Button(), CustomerHeader(), ParticipantChip(), PopularityBadge(), PriceAction(), ProductImage() (+98 more)

### Community 23 - "re"
Cohesion: 0.21
Nodes (3): Migration, number_existing_tables(), validate_traceability()

### Community 24 - "django_db"
Cohesion: 0.06
Nodes (16): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+8 more)

### Community 25 - "config/urls.py"
Cohesion: 0.04
Nodes (46): CreateInput, AccessInput, DeviceOutput, Meta, IdentifierInput, PointBatchInput, PointBatchOutput, PointInput (+38 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.14
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "billing/views.py"
Cohesion: 0.07
Nodes (41): onboarding_data(), commercial_operation_allowed(), company_has_financial_access(), lock_managed_company(), operation_restricted(), require_capacity(), require_operation(), subscription_allows_access() (+33 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "AuditEvent"
Cohesion: 0.11
Nodes (40): StaffIdentity, AuditEvent, Meta, DomainEvent, Meta, ItemStatusEvent, OrderItem, Fulfillment (+32 more)

### Community 30 - "OwnerScreen.tsx"
Cohesion: 0.04
Nodes (105): subscriptionStatusPath, ErrorState(), AdminBilling(), load(), save(), authorization, checks, notices (+97 more)

### Community 31 - "preview.mjs"
Cohesion: 0.17
Nodes (6): port, root, server, types, catalogue, root

### Community 32 - "interventions.py"
Cohesion: 0.05
Nodes (50): IdempotencyRecord, Meta, rate_limit(), change_item(), _change_item(), item_record(), ItemCancelInput, ItemCommand (+42 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.18
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "test_realtime.py"
Cohesion: 0.13
Nodes (28): Audience, test_catalog_invalidation_is_point_scoped_and_rolled_back(), other_unit_client(), test_only_recipient_gets_one_notice_when_the_whole_order_is_ready(), scenario(), test_print_reads_the_selected_order_and_respects_unit_and_sector(), assert_no_refresh(), test_abandoned_mfa_session_cannot_open_staff_websocket() (+20 more)

### Community 37 - "test_settlement.py"
Cohesion: 0.35
Nodes (9): SessionLifecycleEvent, Meta, open_session(), test_closing_session_disconnects_existing_customer_websocket(), test_closure_requires_final_items_and_receipt_corrections_are_append_only(), test_complete_closure_and_next_party_never_share_history(), test_external_receipts_enforce_grants_scope_values_and_replay(), test_receipt_and_close_retries_are_serialized() (+1 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "SessionSettlement.tsx"
Cohesion: 0.10
Nodes (26): count, dateLabel(), Group, periods, Report, ReportBreakdown(), SalesReport(), SalesReportResults() (+18 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "test_unit_branding.py"
Cohesion: 0.23
Nodes (8): image_file(), logo_media(), test_invalid_logo_keeps_existing_file_and_large_upload_has_bounded_request(), test_logo_database_failure_cleans_new_file_and_preserves_previous(), fail(), test_logo_permissions_csrf_and_unit_isolation(), test_logo_upload_replace_remove_preserve_ratio_alpha_and_context(), upload()

### Community 44 - "subprocess"
Cohesion: 0.23
Nodes (6): database_arguments(), executable(), main(), configure_local_tokens(), main(), main()

### Community 45 - "google_login.py"
Cohesion: 0.10
Nodes (26): activate_owner(), allow_request(), create_registration(), RegisterView, signup_enabled(), authorize_intent(), callback_uri(), complete_link() (+18 more)

### Community 46 - "video.py"
Cohesion: 0.12
Nodes (14): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader, validate_video(), box(), element() (+6 more)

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

### Community 51 - "form-changes.test.mjs"
Cohesion: 0.11
Nodes (9): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Form (+1 more)

### Community 52 - "django_db_models_deletion"
Cohesion: 0.07
Nodes (13): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+5 more)

### Community 53 - "StaffScreen.tsx"
Cohesion: 0.07
Nodes (58): ActionNotice, ActionPopup(), Feedback(), Icon(), paths, SecretInput(), Modal(), PendingChanges() (+50 more)

### Community 54 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 55 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.21
Nodes (6): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release

### Community 56 - "frontend/tests/contrast.test.mjs"
Cohesion: 0.67
Nodes (3): contrast(), css, luminance()

### Community 57 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.09
Nodes (19): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída (+11 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "shipping.py"
Cohesion: 0.08
Nodes (32): NoRedirects, PlatformTestView, attach_label(), cancel_label(), label_command(), print_label(), process_event(), reconcile_shipment() (+24 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformPointManagement.tsx"
Cohesion: 0.08
Nodes (38): AddressFields(), Audit, boxFields, Code, Detail, Form(), NDEF(), Operator (+30 more)

### Community 63 - "OwnerContextView"
Cohesion: 0.14
Nodes (10): AccountEmailView, CompanyOnboardingView, memberships(), owner_session(), OwnerContextView, OwnerLoginView, PasswordRecoveryView, ProvisionLogoutView (+2 more)

### Community 64 - "os"
Cohesion: 0.14
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "test_saas_billing.py"
Cohesion: 0.16
Nodes (28): create_checkout(), queue_notifications(), billing_today(), managed(), provider_row(), sandbox(), subscription(), test_access_uses_selected_company_and_requires_financial_confirmation() (+20 more)

### Community 68 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "QA técnico — 13/11/2026"
Cohesion: 0.33
Nodes (6): Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados

### Community 93 - "test_service_requests.py"
Cohesion: 0.14
Nodes (17): ServiceRequest, Kind, Meta, State, test_policy_http_conflict_preserves_winner_and_allows_explicit_rebase(), edit(), send(), call_body() (+9 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "ref_node_assert"
Cohesion: 0.10
Nodes (7): errors, output, pending, state, port, results, script

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 103 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 104 - "pages.tsx"
Cohesion: 0.07
Nodes (55): Validações e evidências, contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy (+47 more)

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

### Community 112 - "pytest"
Cohesion: 0.06
Nodes (21): connection(), MfaCredential, test_api_404_is_json_without_masking_auth_or_valid_endpoints(), test_customer_profile(), test_dry_run_rolls_back_records_and_never_writes_credentials_or_media(), test_full_seed_is_additive_idempotent_and_preserves_real_domain_invariants(), test_table_summary_queries_do_not_grow_per_table(), test_idle_and_absolute_expiry() (+13 more)

### Community 113 - "google_login.py"
Cohesion: 0.14
Nodes (15): ActivationDetailsInput, ContactInput, ActivationCompleteInput, CompleteInput, CredentialInput, decode64(), fetch_signing_keys(), GoogleProviderError (+7 more)

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "DomainConsumer"
Cohesion: 0.29
Nodes (5): audience(), connection_parameters(), DomainConsumer, listen(), renew()

### Community 118 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.12
Nodes (13): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente, Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério (+5 more)

### Community 119 - "settlement.py"
Cohesion: 0.09
Nodes (34): settle(), ExternalReceipt, Meta, Method, change_settlement(), _change_settlement(), CommandResultOutput, CommandResultQuery (+26 more)

### Community 120 - "qa_node_probe.mjs"
Cohesion: 0.20
Nodes (5): output, parent, report, root, { values }

### Community 121 - "token"
Cohesion: 0.20
Nodes (10): upload(), google(), provider(), number(), token(), rotated(), assign(), upload() (+2 more)

### Community 125 - "AccountTokenView"
Cohesion: 0.29
Nodes (5): AccountTokenView, ActivationRegisterInput, PasswordResetView, RegisterInput, validated_password()

### Community 126 - "Entrega do site TapServe V3"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original (+4 more)

### Community 128 - ".put"
Cohesion: 0.38
Nodes (3): DeliveryRecipientInput, DeliveryRecipientView, recipient_data()

### Community 130 - "test_local_environments.py"
Cohesion: 0.11
Nodes (4): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 139 - "demo.py"
Cohesion: 0.03
Nodes (109): invalidate_admissions(), DeviceAdmission, Meta, ServicePoint, Kind, Meta, audit_plate(), change_binding() (+101 more)

### Community 142 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 143 - "ui-harness.tsx"
Cohesion: 0.10
Nodes (12): ErrorBoundary, SuccessContext, ToastProvider(), restoreFocus(), reportRecoverableError(), root, context, DetachedPopover() (+4 more)

### Community 147 - "uuid"
Cohesion: 0.09
Nodes (29): Migration, Category, Meta, Product, Meta, ProductPhoto, Meta, test_catalog_foreign_keys_and_methods_cannot_cross_units() (+21 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1207 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **79 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `Company` to `payments.py`, `test_saas_billing.py`, `StrictSerializer`, `demo.py`, `test_activation_codes.py`, `commerce/platform.py`, `Auditoria jurídica e de dados — TapServe`, `pytest`, `access/services.py`, `billing/views.py`, `shipping.py`?**
  _High betweenness centrality (0.337) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `Company`?**
  _High betweenness centrality (0.328) - this node is a cross-community bridge._
- **Are the 38 inferred relationships involving `Conflict` (e.g. with `AdmissionClaimView` and `_decide_admission()`) actually correct?**
  _`Conflict` has 38 INFERRED edges - model-reasoned connections that need verification._
- **Should `Company` be split into smaller, more focused modules?**
  _Cohesion score 0.09888947646747752 - nodes in this community are weakly interconnected._