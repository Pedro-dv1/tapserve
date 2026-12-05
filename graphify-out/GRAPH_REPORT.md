# Graph Report - tapserve  (2026-12-05)

## Corpus Check
- 426 files · ~256,019 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .css 11, .example 8, (none) 4)

## Summary
- 3607 nodes · 13033 edges · 173 communities (110 shown, 63 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 1511 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8f3c5198`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- os
- payments.py
- CatalogManagement.tsx
- test_client_experience_update.py
- watchMobileKeyboard
- access/views.py
- test_local_environments.py
- pin_client
- token
- OwnerScreen.tsx
- post_with_csrf
- test_commerce.py
- shipping.py
- Operation.tsx
- env
- ESTADO_DO_PROJETO.md
- customer-refinement.mjs
- StaffScreen.tsx
- commerce/platform.py
- Project Operations Documentation
- StrictSerializer
- PlatformCommerce.tsx
- ref_react
- django_db
- GoogleLink.tsx
- Build and Secret Validation
- test_saas_billing.py
- site/package.json
- django_db_models_deletion
- catalog/views.py
- AuditEvent
- webhooks.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- google_login.py
- local-env.test.mjs
- compilerOptions
- StaffIdentity
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- request
- lab_backup.py
- identity/views.py
- video.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- documents.tsx
- orders/views.py
- demo/api.ts
- SubscriptionStatus.tsx
- settlement.py
- mfa.test.mjs
- test_google_login.py
- Integrações comerciais do TapServe
- identity/models.py
- form-changes.test.mjs
- Anexo de tratamento de dados pessoais — minuta
- ui-harness.tsx
- session_verified
- accounts.py
- TapServe Wordmark Design
- French Fries Demo Image
- pages.tsx
- NfcConfigurator.tsx
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento final da landing page TapServe — 13/11/2026
- config/urls.py
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- uuid
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- test_foundation.py
- 11. Entregas em ordem de execução
- ItemOutput
- Separate DEV and persistent QA environments
- demo.py
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- 0006_deviceadmission.py
- owner_client
- DomainConsumer
- Matriz de páginas e experiência
- ref_node_assert
- BLOQUEIOS_EXTERNOS.md
- ProbeClient
- fetch_signing_keys
- Contract
- StaffSessionAuthentication
- RealtimeConnection
- HasDeviceAccess
- mfa.py
- Entrega do site TapServe V3
- Socket
- billing/views.py
- RELATORIO_FINAL.md
- Implantação e recuperação do TapServe
- 0002_plans.py
- require_permission
- 0003_platformauditevent.py
- browser.mjs
- src/App.tsx
- ui-regressions.mjs
- lib/api.ts
- Unit
- catalog/migrations/0001_initial.py
- workspace_media
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- 0008_auditevent_details_auditevent_device_and_more.py
- pytest
- 0003_subscription_last_polled_at.py
- 0008_commercial_plans.py
- 0004_planchangerequest.py
- 0005_product_applied_option_groups_and_more.py
- 0007_alter_subscription_status.py
- 0002_scope_guards.py
- re
- 0005_production_guards.py
- 0014_remove_servicerequest_request_kind_valid_and_more.py
- 0005_unit_menu_layout_unit_unit_menu_layout_valid.py
- 0006_product_takeaway_allowed.py
- 0002_remove_shipment_commerce_shipment_per_order_unit_and_more.py
- 0009_staff_deleted_at.py
- 0006_servicerequest_domainevent_point_orderitem_version_and_more.py
- 0012_platformoperator_role.py
- RELATORIO_FINAL.md
- 0003_scope_guards.py
- billing/migrations/0001_initial.py
- 0010_mfa.py
- orders/migrations/0001_initial.py
- 0008_orderbatch_notes.py
- 0010_terminal_item_guard.py
- 0013_remove_servicerequest_request_kind_valid_and_more.py

## God Nodes (most connected - your core abstractions)
1. `post_with_csrf()` - 131 edges
2. `AuditEvent` - 125 edges
3. `request()` - 122 edges
4. `Conflict` - 102 edges
5. `owner_client()` - 98 edges
6. `customer()` - 94 edges
7. `record()` - 94 edges
8. `StrictSerializer` - 93 edges
9. `ServicePoint` - 89 edges
10. `OrderItem` - 87 edges

## Surprising Connections (you probably didn't know these)
- `Auditoria técnica do MVP` --references--> `IsOperationalStaff`  [INFERRED]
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

## Communities (173 total, 63 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "os"
Cohesion: 0.18
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 2 - "payments.py"
Cohesion: 0.11
Nodes (31): api(), AsaasRejected, AsaasUnavailable, hosted_document(), json_body(), money(), provider_customer(), PlanChangeRequest (+23 more)

### Community 3 - "CatalogManagement.tsx"
Cohesion: 0.08
Nodes (63): ActionNotice, ActionPopup(), ConfirmDialog(), Feedback(), LoadingSkeleton(), Modal(), PendingChanges(), Toast() (+55 more)

### Community 4 - "test_client_experience_update.py"
Cohesion: 0.06
Nodes (42): cipher(), digest(), atomic_write(), credential_path(), credentials(), seed_environment(), RealtimeLease, Meta (+34 more)

### Community 5 - "watchMobileKeyboard"
Cohesion: 0.48
Nodes (6): focusObscured(), keyboardGeometry(), watchMobileKeyboard(), clearGeometry(), schedule(), update()

### Community 6 - "access/views.py"
Cohesion: 0.08
Nodes (30): admission_data(), AccessInput, DeviceOutput, Meta, IdentifierInput, PointInput, PointUpdateInput, PointUrlOutput (+22 more)

### Community 7 - "test_local_environments.py"
Cohesion: 0.11
Nodes (5): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles(), test_seed_refuses_nonlocal_settings_before_database_or_credential_access()

### Community 8 - "pin_client"
Cohesion: 0.08
Nodes (30): connection(), RequestBoundaryMiddleware, test_public_menu_and_quote_enforce_scope_choices_and_stale_availability(), test_configured_video_upload_limit_is_enforced_even_above_eight_digits(), pin_client(), test_company_and_sibling_unit_are_scoped_in_every_staff_method(), test_disable_and_pin_reset_immediately_revoke_old_sessions(), test_login_requires_csrf_even_when_anonymous() (+22 more)

### Community 9 - "token"
Cohesion: 0.22
Nodes (10): upload(), b64(), google(), provider(), number(), token(), rotated(), upload() (+2 more)

### Community 10 - "OwnerScreen.tsx"
Cohesion: 0.13
Nodes (27): GoogleConfig, phoneDisplay(), phoneValue(), validPhone(), OwnerFrame(), SelectField(), steps, Terms() (+19 more)

### Community 11 - "post_with_csrf"
Cohesion: 0.07
Nodes (88): DeviceAccess, Meta, ItemStatusEvent, OrderBatch, Channel, Meta, OrderItem, Fulfillment (+80 more)

### Community 12 - "test_commerce.py"
Cohesion: 0.10
Nodes (31): active_device(), DeviceAuthentication, Plan, next_month(), CommercialSettings, Meta, Tag, Meta (+23 more)

### Community 13 - "shipping.py"
Cohesion: 0.09
Nodes (20): NoRedirects, ShippingConnection, settings_data(), SettingsView, access_token(), api(), authorization_url(), configured() (+12 more)

### Community 14 - "Operation.tsx"
Cohesion: 0.05
Nodes (89): useSuccessToast(), addParticipant(), load(), orders(), register(), ItemActions(), submit(), MenuCache (+81 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (42): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+34 more)

### Community 16 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.20
Nodes (7): Auditoria técnica do MVP, Entregas desta execução, Estado do TapServe para piloto, Progresso por critério, Regressão integral de linha de base, Relatório de testes do release, Repetições direcionadas e ensaios

### Community 17 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 18 - "StaffScreen.tsx"
Cohesion: 0.09
Nodes (36): AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector(), select(), MobileNavigation(), adminNavigation, attendantNavigation (+28 more)

### Community 19 - "commerce/platform.py"
Cohesion: 0.06
Nodes (70): create_point_record(), PlatformTestView, attempt(), run(), attach_label(), cancel_label(), label_command(), print_label() (+62 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "StrictSerializer"
Cohesion: 0.07
Nodes (32): NfcActionInput, CheckoutInput, Address, Card, CardInput, CaseAction, CodeInput, ContractInput (+24 more)

### Community 22 - "PlatformCommerce.tsx"
Cohesion: 0.09
Nodes (28): addressFields, AddressFields(), cardFields, Commerce, Contract, financialLabels, normalizeAddress(), PhysicalOrder (+20 more)

### Community 23 - "ref_react"
Cohesion: 0.07
Nodes (98): Origem e fidelidade das interfaces, NotFound(), FulfillmentBadge(), FulfillmentSelector(), Button(), CustomerHeader(), EmptyState(), Icon() (+90 more)

### Community 24 - "django_db"
Cohesion: 0.06
Nodes (15): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+7 more)

### Community 25 - "GoogleLink.tsx"
Cohesion: 0.14
Nodes (18): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+10 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.13
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "test_saas_billing.py"
Cohesion: 0.11
Nodes (52): create_checkout(), commercial_operation_allowed(), company_has_financial_access(), lock_managed_company(), require_capacity(), require_operation(), subscription_allows_access(), queue_notifications() (+44 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "django_db_models_deletion"
Cohesion: 0.07
Nodes (13): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+5 more)

### Community 30 - "catalog/views.py"
Cohesion: 0.04
Nodes (55): ReasonInput, OptionGroup, Meta, CatalogSchema, search_catalog(), AssociationIds, CategoryInput, Meta (+47 more)

### Community 31 - "AuditEvent"
Cohesion: 0.09
Nodes (46): admission_for(), _decide_admission(), ServicePoint, Kind, Meta, browser_nonce(), change_point(), configure_identifier() (+38 more)

### Community 32 - "webhooks.py"
Cohesion: 0.11
Nodes (29): resource(), webhook_configured(), grace_days(), cancel_provider(), expire_canceled_periods(), recover_checkout(), send_account_email(), send_billing_email() (+21 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.19
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "google_login.py"
Cohesion: 0.09
Nodes (21): callback_uri(), complete_link(), configured(), CredentialInput, digest(), finish_identity(), google_config(), GoogleCallbackView (+13 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "StaffIdentity"
Cohesion: 0.24
Nodes (5): resolve_staff(), StaffIdentity, test_five_device_limit_is_atomic_under_ten_browsers(), test_concurrent_staff_retries_create_one_identity(), create()

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "request"
Cohesion: 0.21
Nodes (18): ErrorState(), SecretInput(), PlatformBilling(), Challenge, decodeChallenge(), MfaChallenge(), MfaSettings(), change() (+10 more)

### Community 44 - "lab_backup.py"
Cohesion: 0.24
Nodes (6): database_arguments(), executable(), main(), configure_local_tokens(), main(), main()

### Community 45 - "identity/views.py"
Cohesion: 0.11
Nodes (23): requires_mfa(), ContextOutput, ListQuery, PasswordLoginInput, PinLoginInput, RoleOutput, Meta, StaffInput (+15 more)

### Community 46 - "video.py"
Cohesion: 0.11
Nodes (16): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader, validate_video(), video_response(), chunks() (+8 more)

### Community 47 - "SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE"
Cohesion: 0.10
Nodes (19): 0. Instrução decisiva: integrações completas agora; credenciais depois, 10. Melhor Envio — integração completa preparada para preencher chaves depois, 11. Entrega física, entrega presencial e exceções, 12. Cancelamento, devolução, reembolso e garantia, 13. UI/UX, design e acesso, 15. Testes completos, cenários obrigatórios e migrações, 16. Ordem de execução e definição de pronto, 17. Entrega obrigatória do Codex ao finalizar (+11 more)

### Community 48 - "qa_postgres.py"
Cohesion: 0.35
Nodes (13): check_identity(), environment(), main(), notify(), parameters(), prepare(), run(), save() (+5 more)

### Community 49 - "Authentication Schema Configuration"
Cohesion: 0.14
Nodes (5): IdentityConfig, DeviceCookieScheme, PlatformCookieScheme, StaffCookieScheme, OrganizationsConfig

### Community 50 - "Prompts finais"
Cohesion: 0.10
Nodes (20): D01 — D01-demo-burger, D02 — D02-demo-fries, D03 — D03-demo-soda, D04 — D04-demo-water, D05 — D05-demo-brownie, D06 — D06-demo-milkshake, D07 — D07-demo-chicken, D08 — D08-demo-salad (+12 more)

### Community 51 - "documents.tsx"
Cohesion: 0.14
Nodes (13): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+5 more)

### Community 52 - "orders/views.py"
Cohesion: 0.06
Nodes (45): PointOutput, Meta, live_devices(), PublicView, ProductionItemOutput, Meta, ProductionItemsView, ProductionQuery (+37 more)

### Community 53 - "demo/api.ts"
Cohesion: 0.27
Nodes (7): Call, calls, catalogue, categories, products, request(), resetDemo()

### Community 54 - "SubscriptionStatus.tsx"
Cohesion: 0.11
Nodes (34): subscriptionStatusPath, AdminBilling(), load(), save(), authorization, checks, notices, Billing (+26 more)

### Community 55 - "settlement.py"
Cohesion: 0.10
Nodes (33): IsOperationalStaff, settle(), change_settlement(), _change_settlement(), close_session(), CommandResultOutput, CommandResultQuery, ExternalReceiptInput (+25 more)

### Community 56 - "mfa.test.mjs"
Cohesion: 0.07
Nodes (13): hooks, hooks, output, parent, report, root, { values }, port (+5 more)

### Community 57 - "test_google_login.py"
Cohesion: 0.22
Nodes (22): GoogleCredentialChallenge, GoogleIdentity, OwnerRegistration, Meta, gis_start(), gis_submit(), post(), start() (+14 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 59 - "identity/models.py"
Cohesion: 0.05
Nodes (33): Command, Command, Command, configure_platform(), Migration, Permission, PlatformAuditEvent, PlatformOperator (+25 more)

### Community 60 - "form-changes.test.mjs"
Cohesion: 0.11
Nodes (9): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Form (+1 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "ui-harness.tsx"
Cohesion: 0.09
Nodes (18): ErrorBoundary, normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, ToastProvider(), restoreFocus() (+10 more)

### Community 63 - "session_verified"
Cohesion: 0.14
Nodes (6): OwnerContextView, PlatformMfaSettingsView, session_verified(), StaffMfaSettingsView, IsPlatformOperator, PlatformAuthentication

### Community 64 - "accounts.py"
Cohesion: 0.08
Nodes (25): AccountEmailView, AccountTokenView, allow_request(), CompanyInput, CompanyOnboardingView, configure_initial_points(), ContactInput, EmailInput (+17 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "pages.tsx"
Cohesion: 0.17
Nodes (31): Validações e evidências, Demo(), DesktopScreen(), journey, Journey(), NfcPlaque(), OperationFlow(), PhonePreview() (+23 more)

### Community 68 - "NfcConfigurator.tsx"
Cohesion: 0.26
Nodes (12): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, verifyTag(), Window, writeTag() (+4 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.25
Nodes (8): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída

### Community 93 - "config/urls.py"
Cohesion: 0.05
Nodes (37): AdmissionClaimView, AdmissionDecision, AdmissionDecisionView, AdmissionOutput, Meta, AdmissionPollView, AdmissionQuery, invalidate_admissions() (+29 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "uuid"
Cohesion: 0.08
Nodes (38): DomainEvent, Meta, Audience, test_catalog_invalidation_is_point_scoped_and_rolled_back(), test_policy_http_conflict_preserves_winner_and_allows_explicit_rebase(), edit(), send(), assert_no_refresh() (+30 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "ItemOutput"
Cohesion: 0.13
Nodes (11): ItemCancelInput, ItemCommand, ItemEditInput, PublicItemCancelView, PublicItemView, StaffItemEditInput, StaffItemView, StaffProductChoicesView (+3 more)

### Community 103 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 104 - "demo.py"
Cohesion: 0.07
Nodes (45): decide_admission(), point_url(), IdempotencyRecord, Meta, rate_limit(), admitted_device(), advance(), browser_request() (+37 more)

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

### Community 113 - "owner_client"
Cohesion: 0.07
Nodes (39): Category, Meta, Menu, Option, Meta, Product, Meta, ProductionSector (+31 more)

### Community 114 - "DomainConsumer"
Cohesion: 0.12
Nodes (7): acquire(), audience(), connection_parameters(), DomainConsumer, listen(), renew(), socket_meta()

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "ref_node_assert"
Cohesion: 0.11
Nodes (8): contrast(), css, luminance(), errors, output, pending, state, script

### Community 118 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.20
Nodes (5): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Ordem de execução do release, O que o proprietário precisa confirmar antes do lançamento

### Community 120 - "fetch_signing_keys"
Cohesion: 0.20
Nodes (12): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, jwks_ttl(), provider_json(), signing_key(), verify_token() (+4 more)

### Community 121 - "Contract"
Cohesion: 0.24
Nodes (10): monthlyQuote(), Contract(), changeStep(), checkout(), Summary(), PrimaryAction(), newSelection(), PhysicalCheckout() (+2 more)

### Community 125 - "mfa.py"
Cohesion: 0.08
Nodes (39): Command, audit(), begin_challenge(), challenge_data(), change_credential(), finish_challenge(), MfaChallengeOutput, MfaChangeInput (+31 more)

### Community 126 - "Entrega do site TapServe V3"
Cohesion: 0.25
Nodes (8): Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original, Jurídico e comercial, Motion e interação, Páginas, Testes e execução local

### Community 128 - "billing/views.py"
Cohesion: 0.09
Nodes (29): onboarding_data(), configured(), hosted_checkout(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), usage_for() (+21 more)

### Community 130 - "RELATORIO_FINAL.md"
Cohesion: 0.14
Nodes (11): Alterações implementadas, Animações e microinterações, Arquivos e finalidade, Estado da entrega, Pendências reais e limites, Refinamento da landing page TapServe — 13/11/2026, Assets e publicação, Demonstração fiel e isolada (+3 more)

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 133 - "require_permission"
Cohesion: 0.10
Nodes (19): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, PhotoOutput, Meta, available_products() (+11 more)

### Community 135 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 136 - "src/App.tsx"
Cohesion: 0.20
Nodes (11): App(), MobileMenu(), navLinks, notFoundRoute, routeFor(), routes, root, route (+3 more)

### Community 139 - "ui-regressions.mjs"
Cohesion: 0.18
Nodes (7): call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 140 - "lib/api.ts"
Cohesion: 0.10
Nodes (26): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, StaffScreen, Status (+18 more)

### Community 142 - "Unit"
Cohesion: 0.10
Nodes (14): UnitsView, Command, configure_unit(), CompanyOutput, Meta, PlatformCompanyView, PlatformUnitView, UnitOutput (+6 more)

### Community 148 - "pytest"
Cohesion: 0.12
Nodes (21): ExternalReceipt, Meta, Method, SessionLifecycleEvent, Meta, test_dry_run_rolls_back_records_and_never_writes_credentials_or_media(), test_full_seed_is_additive_idempotent_and_preserves_real_domain_invariants(), test_lab_backup_never_overwrites_existing_archive() (+13 more)

### Community 155 - "re"
Cohesion: 0.13
Nodes (3): Migration, number_existing_tables(), validate_traceability()

### Community 165 - "RELATORIO_FINAL.md"
Cohesion: 0.15
Nodes (9): Manifesto completo de assets V3, Direção e revisão, Prompts e produção de imagens — TapServe V3, Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução (+1 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1148 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `commerce/platform.py` to `billing/views.py`, `webhooks.py`, `payments.py`, `test_client_experience_update.py`, `demo.py`, `identity/models.py`, `test_commerce.py`, `Auditoria jurídica e de dados — TapServe`, `Unit`, `owner_client`, `pytest`, `StrictSerializer`, `test_saas_billing.py`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Staff-declared external receipt and reversal` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `commerce/platform.py`?**
  _High betweenness centrality (0.201) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `AuditEvent` (e.g. with `_decide_admission()` and `NfcAuthorizeView`) actually correct?**
  _`AuditEvent` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `payments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10852713178294573 - nodes in this community are weakly interconnected._