# Graph Report - tapserve-homologacao-grupo1  (2026-12-11)

## Corpus Check
- 452 files · ~281,466 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .css 14, .example 8, (none) 5)

## Summary
- 3955 nodes · 13895 edges · 189 communities (117 shown, 72 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1186 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `68d5a58b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- billing/views.py
- LoadingSkeleton
- request
- realtime.py
- SessionSettlement.tsx
- identity/platform.py
- orders/serializers.py
- orders/views.py
- DeviceAccess
- config/urls.py
- operational.test.mjs
- test_google_login.py
- commerce/platform.py
- ManualOrder.tsx
- env
- Company
- ServicePoint
- catalog/views.py
- demo.py
- Project Operations Documentation
- test_activation_codes.py
- app/App.tsx
- CsrfView
- django_db
- pytest
- Build and Secret Validation
- payments.py
- site/package.json
- post_with_csrf
- OwnerScreen.tsx
- qa_node_probe.mjs
- record
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- ActivationDetailsInput
- test_settlement.py
- compilerOptions
- ServiceSession
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- test_saas_billing.py
- subprocess
- google_login.py
- video.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- PlatformCommerce.tsx
- require_permission
- AdminBilling.tsx
- TapServe · Correções do Grupo 1
- BLOQUEIOS_EXTERNOS.md
- ESTADO_DO_PROJETO.md
- Refinamento da landing page TapServe — 13/11/2026
- Integrações comerciais do TapServe
- ProbeClient
- Conflict
- Anexo de tratamento de dados pessoais — minuta
- PlatformPointManagement.tsx
- StrictSerializer
- accounts.py
- TapServe Wordmark Design
- French Fries Demo Image
- GoogleLink.tsx
- Separate DEV and persistent QA environments
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- RELATORIO_FINAL.md
- uuid
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- src/App.tsx
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- OwnerContextView
- 11. Entregas em ordem de execução
- time
- service_requests.py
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
- django_db_models_deletion
- Matriz de páginas e experiência
- DomainConsumer
- google-identity.test.mjs
- documents.tsx
- settlement.py
- re
- RealtimeConnection
- RequestBoundaryMiddleware
- DeviceAuthentication
- ui-harness.tsx
- browser.mjs
- django_utils
- test_local_environments.py
- Implantação e recuperação do TapServe
- catalog/schema.py
- Entrega do site TapServe V3
- ui-regressions.mjs
- local-env.test.mjs
- Socket
- access/services.py
- Form
- 0006_deviceadmission.py
- ref_node_assert
- Icon
- Refinamento final da landing page TapServe — 13/11/2026
- StaffSessionAuthentication
- 0008_auditevent_details_auditevent_device_and_more.py
- Input
- 0003_servicepoint_menu.py
- token
- HasDeviceAccess
- group1-acceptance.yml
- billing/migrations/0001_initial.py
- Command
- env
- 0010_mfa.py
- acceptance
- orders/migrations/0001_initial.py
- 0016_service_shift.py
- workspace_media
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- test_foundation.py
- 0002_deviceaccess_session.py
- steps
- with
- 0007_deviceaccess_tag.py
- 0008_operational_nfc.py
- env
- 0004_planchangerequest.py
- 0005_googleidentity.py
- OrderItem
- 0007_product_allergen_info_product_featured_and_more.py
- 0003_contract_digital_pilot_alter_unitactivation_shipment_and_more.py
- Command
- 0003_platformauditevent.py
- 0005_idempotencyrecord.py
- 0004_itemstatusevent_domainevent_productionassignment_and_more.py
- 0006_servicerequest_domainevent_point_orderitem_version_and_more.py
- organizations/migrations/0001_initial.py

## God Nodes (most connected - your core abstractions)
1. `request()` - 131 edges
2. `post_with_csrf()` - 127 edges
3. `Conflict` - 121 edges
4. `StrictSerializer` - 104 edges
5. `owner_client()` - 104 edges
6. `ServicePoint` - 103 edges
7. `customer()` - 101 edges
8. `record()` - 89 edges
9. `CookieMutationAPIView` - 87 edges
10. `DeviceAccess` - 85 edges

## Surprising Connections (you probably didn't know these)
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
- `Expectativa antiga de admissão` --references--> `test_production_sector_scope_partial_completion_and_delivery_ownership()`  [INFERRED]
  docs/RELEASE/GRUPO1_CORRECOES_RELATORIO.md → backend/tests/test_production.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (189 total, 72 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "billing/views.py"
Cohesion: 0.07
Nodes (35): onboarding_data(), validated(), Plan, PlanChangeRequest, Meta, WebhookEvent, BillingOwnerView, CancelView (+27 more)

### Community 2 - "LoadingSkeleton"
Cohesion: 0.06
Nodes (63): FulfillmentBadge(), EmptyState(), ErrorState(), LoadingSkeleton(), useSuccessToast(), DeliveryAction(), ItemContent(), Operation() (+55 more)

### Community 3 - "request"
Cohesion: 0.08
Nodes (76): ConfirmDialog(), Toast(), submit(), CallAction(), submit(), decodeCall(), confirmed(), submit() (+68 more)

### Community 4 - "realtime.py"
Cohesion: 0.06
Nodes (46): DomainEvent, Meta, RealtimeLease, Meta, Audience, connection_parameters(), listen(), close_session() (+38 more)

### Community 5 - "SessionSettlement.tsx"
Cohesion: 0.10
Nodes (26): count, dateLabel(), Group, periods, Report, ReportBreakdown(), SalesReportResults(), SessionReceipt() (+18 more)

### Community 6 - "identity/platform.py"
Cohesion: 0.08
Nodes (15): CompanyInput, CompanyOutput, Meta, IsPlatformOperator, PlatformAuthentication, PlatformCompanyView, PlatformIdentityOutput, PlatformLoginInput (+7 more)

### Community 7 - "orders/serializers.py"
Cohesion: 0.06
Nodes (28): assigned_sectors(), ProductionItemOutput, Meta, ProductionQuery, BatchOutput, Meta, ItemOutput, Meta (+20 more)

### Community 8 - "orders/views.py"
Cohesion: 0.04
Nodes (50): admission_for(), AdmissionOutput, Meta, NfcAuthorizeView, live_devices(), CanManagePoints, SectorOutput, Meta (+42 more)

### Community 9 - "DeviceAccess"
Cohesion: 0.06
Nodes (46): DeviceAccess, Meta, DeviceAdmission, Meta, connection(), Command, IdempotencyRecord, Meta (+38 more)

### Community 10 - "config/urls.py"
Cohesion: 0.05
Nodes (55): AdmissionClaimView, AdmissionDecisionView, AdmissionPollView, RevokePointDevicesView, StaffAdmissionsView, AccessInput, DeviceOutput, Meta (+47 more)

### Community 11 - "operational.test.mjs"
Cohesion: 0.07
Nodes (44): SecretInput(), AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector(), select(), MobileNavigation(), adminNavigation (+36 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.22
Nodes (20): gis_start(), gis_submit(), post(), start(), test_existing_email_is_linked_only_after_password_authentication(), test_gis_activation_creates_owner_only_after_valid_invitation(), test_gis_concurrent_completion_creates_one_owner(), accept() (+12 more)

### Community 13 - "commerce/platform.py"
Cohesion: 0.05
Nodes (75): company_has_financial_access(), CommerceEvent, CommercialSettings, Meta, Contract, PhysicalOrder, Channel, RepresentativeCode (+67 more)

### Community 14 - "ManualOrder.tsx"
Cohesion: 0.07
Nodes (56): FulfillmentSelector(), PopularityBadge(), PriceAction(), ProductImage(), QuantitySelector(), ProductVideo(), afterFailedSubmission(), Cart (+48 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (44): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+36 more)

### Community 16 - "Company"
Cohesion: 0.11
Nodes (36): configured(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), can_continue_after_suspension(), commercial_operation_allowed(), usage_for() (+28 more)

### Community 17 - "ServicePoint"
Cohesion: 0.10
Nodes (28): ServicePoint, Kind, Meta, audit_plate(), change_binding(), change_plate(), development_origin(), plate_data() (+20 more)

### Community 18 - "catalog/views.py"
Cohesion: 0.05
Nodes (53): PublicView, PublicProductPhotoView, search_catalog(), AssociationIds, CategoryInput, Meta, CategoryOutput, Meta (+45 more)

### Community 19 - "demo.py"
Cohesion: 0.08
Nodes (30): cipher(), Command, configure_platform(), Command, configure_unit(), advance(), atomic_write(), call() (+22 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "test_activation_codes.py"
Cohesion: 0.13
Nodes (30): digest_code(), client(), code_mode(), generate(), operator(), registration(), test_code_is_rolled_back_after_provisioning_and_routes_stay_closed(), fail_after_creation() (+22 more)

### Community 22 - "app/App.tsx"
Cohesion: 0.16
Nodes (19): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+11 more)

### Community 24 - "django_db"
Cohesion: 0.02
Nodes (37): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+29 more)

### Community 25 - "pytest"
Cohesion: 0.05
Nodes (42): connected_devices(), digest(), ProductPhoto, Meta, Permission, test_point_admin_is_scoped_and_creation_is_idempotent(), test_http_activity_keeps_a_slot_but_pending_socket_is_not_connected(), test_socket_acknowledgement_records_presence_and_disconnect_clears_it() (+34 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.13
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "payments.py"
Cohesion: 0.10
Nodes (31): api(), AsaasRejected, AsaasUnavailable, hosted_checkout(), hosted_document(), json_body(), money(), resource() (+23 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "post_with_csrf"
Cohesion: 0.09
Nodes (58): RequestInput, customer(), test_expiry_revocation_and_point_status_are_checked_each_request(), test_images_are_reencoded_and_invalid_content_is_rejected(), test_public_menu_and_quote_enforce_scope_choices_and_stale_availability(), test_check_request_uses_existing_queue_and_session_idempotently(), test_closed_session_authorizations_do_not_fill_the_next_service(), test_identifier_and_presence_permissions_are_scoped() (+50 more)

### Community 30 - "OwnerScreen.tsx"
Cohesion: 0.11
Nodes (37): Checkout, GoogleConfig, Plan, monthlyQuote(), phoneDisplay(), phoneValue(), validPhone(), Contract() (+29 more)

### Community 31 - "qa_node_probe.mjs"
Cohesion: 0.09
Nodes (11): output, parent, report, root, { values }, port, root, server (+3 more)

### Community 32 - "record"
Cohesion: 0.08
Nodes (50): CustomerScreen(), CustomerWorkspace(), addParticipant(), load(), navigate(), notify(), orders(), register() (+42 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.18
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "ActivationDetailsInput"
Cohesion: 0.22
Nodes (8): ActivationDetailsInput, ActivationRegisterInput, ContactInput, EmailInput, LoginInput, RegisterInput, ActivationCompleteInput, CompleteInput

### Community 37 - "test_settlement.py"
Cohesion: 0.22
Nodes (15): ExternalReceipt, Meta, Method, ExternalReceiptInput, test_group1_backup_restores_database_media_and_ciphertext(), command(), open_session(), receipt() (+7 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "ServiceSession"
Cohesion: 0.09
Nodes (26): OrderBatch, Channel, Meta, ServiceSession, Meta, State, SessionParticipant, Meta (+18 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "test_saas_billing.py"
Cohesion: 0.13
Nodes (33): create_checkout(), require_capacity(), subscription_allows_access(), queue_notifications(), billing_today(), persist_payment(), reconcile_subscription(), managed() (+25 more)

### Community 44 - "subprocess"
Cohesion: 0.17
Nodes (11): generate_certificate(), lab_executable(), loopback_port(), restart_postgres_container(), start_proxy(), database_arguments(), executable(), main() (+3 more)

### Community 45 - "google_login.py"
Cohesion: 0.09
Nodes (27): allow_request(), create_registration(), signup_enabled(), authorize_intent(), callback_uri(), complete_link(), configured(), CredentialInput (+19 more)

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

### Community 51 - "PlatformCommerce.tsx"
Cohesion: 0.08
Nodes (34): PrimaryAction(), addressFields, AddressFields(), cardFields, Commerce, Contract, financialLabels, newSelection() (+26 more)

### Community 52 - "require_permission"
Cohesion: 0.08
Nodes (27): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, ImageInput, PhotoOutput, Meta, delete_image() (+19 more)

### Community 53 - "AdminBilling.tsx"
Cohesion: 0.13
Nodes (30): AdminBilling(), load(), save(), authorization, checks, notices, Billing, billingApi (+22 more)

### Community 54 - "TapServe · Correções do Grupo 1"
Cohesion: 0.10
Nodes (18): Aceite pelo proxy TLS/WSS em staging, Backup e restauração, Ensaio em Linux com Nginx e WSS, GitHub Actions na branch de homologação, PostgreSQL e dois Daphne nativos, Transição de acesso e expediente, A. Diagnóstico, Auditoria npm e divergência (+10 more)

### Community 55 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.21
Nodes (6): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release

### Community 56 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.12
Nodes (13): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente, Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério (+5 more)

### Community 57 - "Refinamento da landing page TapServe — 13/11/2026"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Alterações implementadas, Animações e microinterações, Arquivos e finalidade, Estado da entrega, Pendências reais e limites, Refinamento da landing page TapServe — 13/11/2026, Assets e publicação (+4 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "Conflict"
Cohesion: 0.10
Nodes (27): NoRedirects, run(), attach_label(), cancel_label(), label_command(), print_label(), process_event(), reconcile_shipment() (+19 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformPointManagement.tsx"
Cohesion: 0.12
Nodes (29): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, readTag(), verifyTag(), Window (+21 more)

### Community 63 - "StrictSerializer"
Cohesion: 0.07
Nodes (28): AdmissionDecision, AdmissionQuery, decide_admission(), NfcActionInput, Address, Card, CardInput, CaseAction (+20 more)

### Community 64 - "accounts.py"
Cohesion: 0.07
Nodes (29): create_point_record(), AccountEmailView, AccountTokenView, activate_owner(), ActivationCompanyInput, CompanyInput, configure_initial_points(), OwnerLoginView (+21 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "GoogleLink.tsx"
Cohesion: 0.20
Nodes (16): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+8 more)

### Community 68 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "RELATORIO_FINAL.md"
Cohesion: 0.15
Nodes (9): Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução (+1 more)

### Community 93 - "uuid"
Cohesion: 0.13
Nodes (20): ServiceRequest, Kind, Meta, State, test_policy_http_conflict_preserves_winner_and_allows_explicit_rebase(), edit(), send(), call_body() (+12 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "src/App.tsx"
Cohesion: 0.16
Nodes (13): App(), MobileMenu(), navLinks, configured, loginUrl, notFoundRoute, routeFor(), routes (+5 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "OwnerContextView"
Cohesion: 0.24
Nodes (5): CompanyOnboardingView, memberships(), owner_session(), OwnerContextView, sign_in_owner()

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "time"
Cohesion: 0.20
Nodes (12): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, jwks_ttl(), provider_json(), signing_key(), verify_token() (+4 more)

### Community 103 - "service_requests.py"
Cohesion: 0.14
Nodes (14): change_request(), create_request(), PublicRequestCancelView, PublicRequestReceiptView, PublicRequestsView, RequestCommand, RequestOutput, Meta (+6 more)

### Community 104 - "pages.tsx"
Cohesion: 0.18
Nodes (31): Validações e evidências, Demo(), DesktopScreen(), journey, Journey(), NfcPlaque(), OperationFlow(), PhonePreview() (+23 more)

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
Cohesion: 0.08
Nodes (33): Migration, Category, Meta, Menu, Option, Meta, OptionGroup, Meta (+25 more)

### Community 113 - "os"
Cohesion: 0.13
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 114 - "django_db_models_deletion"
Cohesion: 0.18
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "DomainConsumer"
Cohesion: 0.29
Nodes (5): acquire(), audience(), DomainConsumer, renew(), socket_meta()

### Community 118 - "google-identity.test.mjs"
Cohesion: 0.22
Nodes (3): destination(), hooks, hooks

### Community 119 - "documents.tsx"
Cohesion: 0.14
Nodes (13): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+5 more)

### Community 120 - "settlement.py"
Cohesion: 0.09
Nodes (33): CanConcludeOperation, SessionLifecycleEvent, Meta, change_settlement(), _change_settlement(), CommandResultOutput, CommandResultQuery, ExternalReceiptOutput (+25 more)

### Community 121 - "re"
Cohesion: 0.16
Nodes (10): Migration, number_existing_tables(), backup(), checksum(), main(), media_members(), restore_media(), retention_candidates() (+2 more)

### Community 126 - "ui-harness.tsx"
Cohesion: 0.08
Nodes (19): ErrorBoundary, normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, ToastProvider(), restoreFocus() (+11 more)

### Community 127 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 128 - "django_utils"
Cohesion: 0.08
Nodes (44): RegisterView, grace_days(), expire_canceled_periods(), recover_checkout(), send_account_email(), send_billing_email(), send_message(), Command (+36 more)

### Community 130 - "test_local_environments.py"
Cohesion: 0.11
Nodes (4): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 133 - "Entrega do site TapServe V3"
Cohesion: 0.25
Nodes (8): Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original, Jurídico e comercial, Motion e interação, Páginas, Testes e execução local

### Community 134 - "ui-regressions.mjs"
Cohesion: 0.18
Nodes (7): call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 139 - "access/services.py"
Cohesion: 0.06
Nodes (64): admission_data(), _decide_admission(), invalidate_admissions(), create_points(), active_device(), batch_point_rows(), browser_nonce(), capability_url() (+56 more)

### Community 142 - "ref_node_assert"
Cohesion: 0.06
Nodes (22): contrast(), css, luminance(), batches, calls, id, itemId, itemWrites (+14 more)

### Community 143 - "Icon"
Cohesion: 0.07
Nodes (54): Origem e fidelidade das interfaces, NotFound(), ActionNotice, ActionPopup(), Feedback(), Button(), CustomerHeader(), Icon() (+46 more)

### Community 144 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.25
Nodes (8): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída

### Community 149 - "token"
Cohesion: 0.20
Nodes (11): attempt(), upload(), b64(), google(), provider(), number(), token(), rotated() (+3 more)

### Community 151 - "group1-acceptance.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, jobs, name, on, push, permissions (+2 more)

### Community 154 - "env"
Cohesion: 0.28
Nodes (9): env, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_USER, PYTHONDONTWRITEBYTECODE, TAPSERVE_LOAD_ENV (+1 more)

### Community 156 - "acceptance"
Cohesion: 0.22
Nodes (9): if, runs-on, services, timeout-minutes, acceptance, image, options, ports (+1 more)

### Community 162 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 164 - "steps"
Cohesion: 0.25
Nodes (8): steps, id, if, name, run, shell, uses, working-directory

### Community 165 - "with"
Cohesion: 0.29
Nodes (7): with, if-no-files-found, name, path, persist-credentials, python-version, retention-days

### Community 168 - "env"
Cohesion: 0.33
Nodes (6): LAB_POSTGRES_PORT, TAPSERVE_CI_POSTGRES_CONTAINER, TAPSERVE_GROUP1_RESTORE, TAPSERVE_RESTORE_REVISION, TAPSERVE_RESTORE_WORKDIR, env

### Community 172 - "OrderItem"
Cohesion: 0.09
Nodes (49): resolve_staff(), StaffIdentity, AuditEvent, Meta, Role, Staff, Meta, ItemCommand (+41 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies`, `Staff-declared external receipt and reversal` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1271 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **72 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `Company` to `django_utils`, `billing/views.py`, `identity/platform.py`, `DeviceAccess`, `test_saas_billing.py`, `access/services.py`, `commerce/platform.py`, `Auditoria jurídica e de dados — TapServe`, `Product`, `ServicePoint`, `demo.py`, `test_activation_codes.py`, `payments.py`, `Conflict`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `Company`?**
  _High betweenness centrality (0.301) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Conflict` (e.g. with `AdmissionClaimView` and `_decide_admission()`) actually correct?**
  _`Conflict` has 46 INFERRED edges - model-reasoned connections that need verification._
- **Should `billing/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07407407407407407 - nodes in this community are weakly interconnected._