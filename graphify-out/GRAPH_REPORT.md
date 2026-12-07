# Graph Report - tapserve  (2026-12-07)

## Corpus Check
- 446 files · ~273,295 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .css 13, .example 8, (none) 4)

## Summary
- 3845 nodes · 14195 edges · 167 communities (109 shown, 58 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1619 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e903dc06`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- IsAuthenticatedStaff
- post_with_csrf
- request
- test_client_experience_update.py
- lib/api.ts
- AuditEvent
- ui-harness.tsx
- orders/views.py
- rate_limit
- shipping.py
- pytest
- test_google_login.py
- Conflict
- record
- env
- ESTADO_DO_PROJETO.md
- payments.py
- identity/services.py
- Company
- Project Operations Documentation
- test_commerce.py
- record
- os
- django_db
- realtime.py
- Build and Secret Validation
- test_saas_billing.py
- site/package.json
- test_identity.py
- OwnerScreen.tsx
- preview.mjs
- ServicePoint
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- identity/platform.py
- test_mfa.py
- compilerOptions
- record
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- PlatformCommerce.tsx
- base64
- google_login.py
- test_functional_restructure.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- DeviceAccess
- uuid
- StaffScreen.tsx
- AdminBilling.tsx
- catalog/views.py
- GoogleLink.tsx
- Integrações comerciais do TapServe
- ProbeClient
- test_activation_codes.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformCommerce.tsx
- StrictSerializer
- interventions.py
- TapServe Wordmark Design
- French Fries Demo Image
- accounts.py
- test_settlement.py
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento final da landing page TapServe — 13/11/2026
- test_unit_branding.py
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- ref_node_fs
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
- pytest
- AuditEvent
- ui-regressions.mjs
- Matriz de páginas e experiência
- test_foundation.py
- BLOQUEIOS_EXTERNOS.md
- config/urls.py
- Form
- qa_node_probe.mjs
- RealtimeConnection
- Command
- local-env.test.mjs
- Entrega do site TapServe V3
- catalog/views.py
- billing/views.py
- test_local_environments.py
- Implantação e recuperação do TapServe
- registration_mode.py
- owner-redesign.test.mjs
- QA técnico — 13/11/2026
- browser.mjs
- Socket
- video_metadata.py
- preloader.test.mjs
- Input
- customer-refinement.mjs
- form-changes.test.mjs
- verify_environment.py
- django_db_models_deletion
- token
- 0008_auditevent_details_auditevent_device_and_more.py
- 0006_deviceadmission.py
- DeviceAuthentication
- 0003_servicepoint_menu.py
- billing/migrations/0001_initial.py
- 0010_mfa.py
- orders/migrations/0001_initial.py
- 0002_deviceaccess_session.py
- 0007_deviceaccess_tag.py
- 0008_operational_nfc.py
- 0005_googleidentity.py
- 0007_product_allergen_info_product_featured_and_more.py
- 0003_contract_digital_pilot_alter_unitactivation_shipment_and_more.py
- 0003_platformauditevent.py
- 0005_idempotencyrecord.py
- 0004_itemstatusevent_domainevent_productionassignment_and_more.py
- 0006_servicerequest_domainevent_point_orderitem_version_and_more.py
- 0015_external_receipts_and_session_lifecycle.py
- organizations/migrations/0001_initial.py

## God Nodes (most connected - your core abstractions)
1. `request()` - 135 edges
2. `post_with_csrf()` - 131 edges
3. `AuditEvent` - 130 edges
4. `Conflict` - 117 edges
5. `StrictSerializer` - 105 edges
6. `owner_client()` - 103 edges
7. `ServicePoint` - 100 edges
8. `OrderItem` - 96 edges
9. `customer()` - 94 edges
10. `record()` - 94 edges

## Surprising Connections (you probably didn't know these)
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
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

## Communities (167 total, 58 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 2 - "post_with_csrf"
Cohesion: 0.08
Nodes (82): Role, ItemStatusEvent, OrderBatch, Channel, Meta, OrderItem, Fulfillment, Meta (+74 more)

### Community 3 - "request"
Cohesion: 0.07
Nodes (76): ConfirmDialog(), Toast(), CallAction(), submit(), decodeCall(), confirmed(), submit(), verify() (+68 more)

### Community 4 - "test_client_experience_update.py"
Cohesion: 0.08
Nodes (45): connected_devices(), digest(), live_devices(), reclaim_idle_devices(), RealtimeLease, Meta, SessionPoint, Meta (+37 more)

### Community 5 - "lib/api.ts"
Cohesion: 0.08
Nodes (34): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+26 more)

### Community 6 - "AuditEvent"
Cohesion: 0.08
Nodes (30): admission_for(), audit_plate(), change_binding(), change_plate(), development_origin(), plate_data(), PlateInput, record_reading() (+22 more)

### Community 7 - "ui-harness.tsx"
Cohesion: 0.07
Nodes (18): ErrorBoundary, normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, ToastProvider(), reportRecoverableError() (+10 more)

### Community 8 - "orders/views.py"
Cohesion: 0.07
Nodes (43): PointOutput, Meta, PublicView, ProductionItemOutput, Meta, work_items(), BatchOutput, Meta (+35 more)

### Community 9 - "rate_limit"
Cohesion: 0.11
Nodes (21): Command, audit(), begin_challenge(), challenge_data(), change_credential(), finish_challenge(), MfaChallengeOutput, MfaChangeInput (+13 more)

### Community 10 - "shipping.py"
Cohesion: 0.09
Nodes (19): cipher(), NoRedirects, ShippingConnection, access_token(), api(), authorization_url(), configured(), connected() (+11 more)

### Community 11 - "pytest"
Cohesion: 0.04
Nodes (46): CatalogSchema, IsOperationalStaff, ExternalReceipt, Meta, Method, assigned_sectors(), ItemStatusView, ProductionItemsView (+38 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.21
Nodes (24): GoogleCredentialChallenge, GoogleIdentity, OwnerRegistration, Meta, b64(), gis_start(), gis_submit(), post() (+16 more)

### Community 13 - "Conflict"
Cohesion: 0.06
Nodes (50): validated(), PlatformPlanApplyView, PlatformReplayView, PlatformTestView, attach_label(), cancel_label(), label_command(), print_label() (+42 more)

### Community 14 - "record"
Cohesion: 0.07
Nodes (62): Origem e fidelidade das interfaces, NotFound(), ActionNotice, ActionPopup(), Feedback(), Button(), CustomerHeader(), EmptyState() (+54 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (42): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+34 more)

### Community 16 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.12
Nodes (13): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente, Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério (+5 more)

### Community 17 - "payments.py"
Cohesion: 0.12
Nodes (35): api(), AsaasRejected, AsaasUnavailable, json_body(), money(), resource(), provider_customer(), recover_checkout() (+27 more)

### Community 18 - "identity/services.py"
Cohesion: 0.08
Nodes (35): resolve_staff(), StaffSessionAuthentication, requires_mfa(), Staff, Meta, CanManageStaff, ContextOutput, ListQuery (+27 more)

### Community 19 - "Company"
Cohesion: 0.10
Nodes (42): create_point_record(), configured(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), usage_for(), Plan (+34 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "test_commerce.py"
Cohesion: 0.09
Nodes (43): active_device(), exchange(), usable_tag(), commercial_operation_allowed(), company_has_financial_access(), lock_managed_company(), operation_restricted(), require_capacity() (+35 more)

### Community 22 - "record"
Cohesion: 0.06
Nodes (84): FulfillmentSelector(), QuantitySelector(), afterFailedSubmission(), decodeCart(), emptyCart(), orderPayload(), CustomerWorkspace(), addParticipant() (+76 more)

### Community 23 - "os"
Cohesion: 0.09
Nodes (3): Command, configure_platform(), Command

### Community 24 - "django_db"
Cohesion: 0.03
Nodes (36): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+28 more)

### Community 25 - "realtime.py"
Cohesion: 0.13
Nodes (7): acquire(), audience(), connection_parameters(), DomainConsumer, listen(), renew(), socket_meta()

### Community 26 - "Build and Secret Validation"
Cohesion: 0.09
Nodes (12): Migration, number_existing_tables(), findings(), main(), validate_traceability(), EntryAssets, inspect_bundle(), main() (+4 more)

### Community 27 - "test_saas_billing.py"
Cohesion: 0.08
Nodes (62): hosted_document(), webhook_configured(), create_checkout(), grace_days(), cancel_provider(), expire_canceled_periods(), queue_notifications(), send_account_email() (+54 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "test_identity.py"
Cohesion: 0.10
Nodes (17): connection(), test_committed_order_notifies_two_independent_native_asgi_processes(), test_company_and_sibling_unit_are_scoped_in_every_staff_method(), test_database_blocks_cross_unit_roles_and_audit_mutation(), test_disable_and_pin_reset_immediately_revoke_old_sessions(), test_global_is_staff_does_not_create_tenant_membership(), test_idle_and_absolute_expiry(), test_login_requires_csrf_even_when_anonymous() (+9 more)

### Community 30 - "OwnerScreen.tsx"
Cohesion: 0.12
Nodes (35): monthlyQuote(), phoneDisplay(), phoneValue(), validPhone(), Contract(), changeStep(), checkout(), methods (+27 more)

### Community 31 - "preview.mjs"
Cohesion: 0.17
Nodes (6): port, root, server, types, catalogue, root

### Community 32 - "ServicePoint"
Cohesion: 0.08
Nodes (44): _decide_admission(), ServicePoint, Kind, Meta, change_point(), configure_identifier(), create_point(), revoke_device() (+36 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.20
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "identity/platform.py"
Cohesion: 0.07
Nodes (19): OwnerContextView, PlatformMfaSettingsView, session_verified(), PlatformOperator, CompanyInput, CompanyOutput, Meta, IsPlatformOperator (+11 more)

### Community 37 - "test_mfa.py"
Cohesion: 0.31
Nodes (12): totp(), enrollment_code(), password_login(), test_failed_mfa_attempts_persist_rate_limit_and_csrf_stays_required(), test_mfa_challenges_expire_and_password_changes_invalidate_them(), test_mfa_replacement_revokes_other_sessions_only_after_new_factor_confirmed(), test_offline_recovery_reauthenticates_and_revokes_existing_sessions(), test_one_recovery_code_cannot_authenticate_two_concurrent_challenges() (+4 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "record"
Cohesion: 0.07
Nodes (60): FulfillmentBadge(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), DeliveryAction(), ItemContent(), Operation(), load() (+52 more)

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
Cohesion: 0.08
Nodes (32): addressFields, AddressFields(), cardFields, Commerce, Contract, financialLabels, newSelection(), normalizeAddress() (+24 more)

### Community 44 - "base64"
Cohesion: 0.14
Nodes (10): database_arguments(), executable(), main(), configure_local_tokens(), main(), main(), inspect_token_and_pipe(), handle_security() (+2 more)

### Community 45 - "google_login.py"
Cohesion: 0.07
Nodes (34): authorize_intent(), callback_uri(), complete_link(), configured(), CredentialInput, decode64(), digest(), fetch_signing_keys() (+26 more)

### Community 46 - "test_functional_restructure.py"
Cohesion: 0.14
Nodes (10): validate_video(), box(), element(), mp4_metadata(), webm_metadata(), test_video_content_validation_rejects_spoofs_oversize_and_missing_probe(), test_video_upload_retry_replace_remove_range_and_failed_write_cleanup(), test_video_accepts_large_bounded_content_and_rejects_mismatched_extension() (+2 more)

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

### Community 51 - "DeviceAccess"
Cohesion: 0.15
Nodes (22): DeviceAccess, Meta, approve_request(), test_access_is_bound_idempotent_and_has_no_staff_privilege(), test_copied_static_url_needs_separate_staff_consent_for_each_browser(), test_five_device_limit_is_atomic_under_ten_browsers(), test_point_admin_is_scoped_and_creation_is_idempotent(), access() (+14 more)

### Community 52 - "uuid"
Cohesion: 0.08
Nodes (27): ProductPhoto, Meta, Command, Permission, RateBucket, Role, Meta, RequestBoundaryMiddleware (+19 more)

### Community 53 - "StaffScreen.tsx"
Cohesion: 0.07
Nodes (58): ErrorState(), SecretInput(), AccountMenu(), AdminLayout(), AttendantLayout(), Challenge, decodeChallenge(), MfaChallenge() (+50 more)

### Community 54 - "AdminBilling.tsx"
Cohesion: 0.11
Nodes (35): subscriptionStatusPath, AdminBilling(), load(), save(), authorization, checks, notices, Billing (+27 more)

### Community 55 - "catalog/views.py"
Cohesion: 0.07
Nodes (24): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, PhotoOutput, Meta, money() (+16 more)

### Community 56 - "GoogleLink.tsx"
Cohesion: 0.15
Nodes (17): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+9 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "test_activation_codes.py"
Cohesion: 0.10
Nodes (39): ActivationCodesView, ActivationCodeView, code_data(), digest_code(), GenerateInput, ListInput, RevokeActivationCodeView, state_filters() (+31 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformCommerce.tsx"
Cohesion: 0.10
Nodes (33): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, readTag(), verifyTag(), Window (+25 more)

### Community 63 - "StrictSerializer"
Cohesion: 0.09
Nodes (26): CheckoutInput, OnboardingUpdateInput, UnitCreateInput, Address, Card, CardInput, CaseAction, CodeInput (+18 more)

### Community 64 - "interventions.py"
Cohesion: 0.10
Nodes (22): change_item(), item_record(), ItemCancelInput, ItemCommand, ItemEditInput, OrderingSettingsInput, OrderPolicyInput, OrderPolicyOutput (+14 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "accounts.py"
Cohesion: 0.08
Nodes (31): AccountEmailView, AccountTokenView, activate_owner(), ActivationCompanyInput, ActivationDetailsInput, ActivationRegisterInput, allow_request(), CompanyInput (+23 more)

### Community 68 - "test_settlement.py"
Cohesion: 0.32
Nodes (12): StaffIdentity, SessionLifecycleEvent, Meta, command(), open_session(), receipt(), test_closing_session_disconnects_existing_customer_websocket(), test_closure_requires_final_items_and_receipt_corrections_are_append_only() (+4 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.09
Nodes (19): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída (+11 more)

### Community 93 - "test_unit_branding.py"
Cohesion: 0.23
Nodes (8): image_file(), logo_media(), test_invalid_logo_keeps_existing_file_and_large_upload_has_bounded_request(), test_logo_database_failure_cleans_new_file_and_preserves_previous(), fail(), test_logo_permissions_csrf_and_unit_isolation(), test_logo_upload_replace_remove_preserve_ratio_alpha_and_context(), upload()

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "ref_node_fs"
Cohesion: 0.17
Nodes (7): contrast(), css, luminance(), pending, state, port, results

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "demo.py"
Cohesion: 0.13
Nodes (31): delete_image(), save_image(), configure_unit(), IdempotencyRecord, Meta, advance(), atomic_write(), browser_request() (+23 more)

### Community 103 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 104 - "pages.tsx"
Cohesion: 0.07
Nodes (54): Validações e evidências, contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy (+46 more)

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
Nodes (33): Migration, Category, Meta, Menu, Product, Meta, catalog_data(), django_db_setup() (+25 more)

### Community 113 - "AuditEvent"
Cohesion: 0.08
Nodes (26): Command, AuditEvent, Meta, DomainEvent, Meta, ServiceSession, Meta, State (+18 more)

### Community 114 - "ui-regressions.mjs"
Cohesion: 0.18
Nodes (7): call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 118 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.21
Nodes (6): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release

### Community 119 - "config/urls.py"
Cohesion: 0.05
Nodes (61): admission_data(), AdmissionClaimView, AdmissionDecision, AdmissionDecisionView, AdmissionOutput, Meta, AdmissionPollView, AdmissionQuery (+53 more)

### Community 122 - "qa_node_probe.mjs"
Cohesion: 0.20
Nodes (5): output, parent, report, root, { values }

### Community 126 - "Entrega do site TapServe V3"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original (+4 more)

### Community 127 - "catalog/views.py"
Cohesion: 0.04
Nodes (63): Option, Meta, OptionGroup, Meta, ProductionSector, Meta, search_catalog(), AssociationIds (+55 more)

### Community 128 - "billing/views.py"
Cohesion: 0.11
Nodes (26): onboarding_data(), hosted_checkout(), PlanChangeRequest, Meta, BillingOwnerView, CancelView, checklist(), checkout_data() (+18 more)

### Community 130 - "test_local_environments.py"
Cohesion: 0.10
Nodes (4): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 132 - "registration_mode.py"
Cohesion: 0.23
Nodes (4): asaas_webhook(), commercial_only(), guarded(), commercial_path()

### Community 133 - "owner-redesign.test.mjs"
Cohesion: 0.48
Nodes (6): focusObscured(), keyboardGeometry(), watchMobileKeyboard(), clearGeometry(), schedule(), update()

### Community 134 - "QA técnico — 13/11/2026"
Cohesion: 0.33
Nodes (6): Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados

### Community 135 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 139 - "video_metadata.py"
Cohesion: 0.27
Nodes (5): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader

### Community 142 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 143 - "form-changes.test.mjs"
Cohesion: 0.24
Nodes (7): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan()

### Community 144 - "verify_environment.py"
Cohesion: 0.27
Nodes (6): Command, client(), order(), complete_mfa(), expect(), post()

### Community 145 - "django_db_models_deletion"
Cohesion: 0.18
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 146 - "token"
Cohesion: 0.22
Nodes (9): upload(), google(), provider(), number(), token(), rotated(), upload(), remove() (+1 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1202 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `Company` to `billing/views.py`, `identity/platform.py`, `AuditEvent`, `demo.py`, `Conflict`, `Auditoria jurídica e de dados — TapServe`, `pytest`, `payments.py`, `test_commerce.py`, `test_saas_billing.py`, `test_activation_codes.py`?**
  _High betweenness centrality (0.302) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `Company`?**
  _High betweenness centrality (0.298) - this node is a cross-community bridge._
- **Are the 85 inferred relationships involving `AuditEvent` (e.g. with `_decide_admission()` and `NfcAuthorizeView`) actually correct?**
  _`AuditEvent` has 85 INFERRED edges - model-reasoned connections that need verification._
- **Should `post_with_csrf` be split into smaller, more focused modules?**
  _Cohesion score 0.08331580054702294 - nodes in this community are weakly interconnected._