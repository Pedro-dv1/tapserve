# Graph Report - tapserve  (2026-12-11)

## Corpus Check
- 453 files · ~292,182 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .css 14, .example 8, (none) 4)

## Summary
- 4010 nodes · 14103 edges · 169 communities (123 shown, 46 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1340 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d78910bf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- billing/views.py
- LoadingSkeleton
- request
- test_client_experience_update.py
- SessionSettlement.tsx
- identity/platform.py
- ui-harness.tsx
- identity/views.py
- DeviceAccess
- config/urls.py
- Icon
- test_google_login.py
- commerce/platform.py
- record
- env
- Conflict
- platform_points.py
- catalog/views.py
- setup_unit.py
- Project Operations Documentation
- test_activation_codes.py
- app/App.tsx
- api.py
- django_db
- identity/models.py
- Build and Secret Validation
- payments.py
- site/package.json
- post_with_csrf
- ErrorState
- mfa.test.mjs
- production.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- ActivationDetailsInput
- test_settlement.py
- compilerOptions
- test_distributed_realtime.py
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- test_commerce.py
- subprocess
- google_login.py
- test_functional_restructure.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- catalog/services.py
- interventions.py
- Médio
- TapServe · Correções do Grupo 1
- AUDITORIA_COMPLETA_TAPSERVE.md
- Estado do TapServe para piloto
- Refinamento final da landing page TapServe — 13/11/2026
- Integrações comerciais do TapServe
- ProbeClient
- shipping.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformCommerce.tsx
- rate_limit
- accounts.py
- TapServe Wordmark Design
- French Fries Demo Image
- reader
- test_interface_update.py
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento da landing page TapServe — 13/11/2026
- uuid
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- src/App.tsx
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- 11. Entregas em ordem de execução
- fetch_signing_keys
- change_request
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
- verify_environment.py
- Matriz de páginas e experiência
- DomainConsumer
- H. Arquitetura, desempenho e experiência
- documents.tsx
- demo.py
- re
- RealtimeConnection
- write_product
- Médio
- frontend/src/main.tsx
- browser.mjs
- billing/views.py
- pytest
- Implantação e recuperação do TapServe
- ReasonInput
- identity
- ui-regressions.mjs
- local-env.test.mjs
- Socket
- access/services.py
- Alto
- test_dev_launcher.py
- Relatório de testes do release
- form-changes.test.mjs
- Refinamento final da landing page TapServe — 13/11/2026
- GroupInput
- 0008_auditevent_details_auditevent_device_and_more.py
- Relatório de testes do release
- I. Testes e qualidade
- token
- Auditoria técnica do MVP
- group1-acceptance.yml
- env
- acceptance
- test_foundation.py
- steps
- with
- env
- test_update.py
- Command

## God Nodes (most connected - your core abstractions)
1. `request()` - 131 edges
2. `post_with_csrf()` - 127 edges
3. `Conflict` - 120 edges
4. `StrictSerializer` - 105 edges
5. `ServicePoint` - 104 edges
6. `owner_client()` - 104 edges
7. `customer()` - 102 edges
8. `OrderItem` - 95 edges
9. `ServiceSession` - 89 edges
10. `record()` - 89 edges

## Surprising Connections (you probably didn't know these)
- `Controles e lacunas examinados` --references--> `CookieMutationAPIView`  [INFERRED]
  AUDITORIA_COMPLETA_TAPSERVE.md → backend/common/api.py
- `TS-03 · A suspensão comercial pode impedir o encerramento de contas abertas` --references--> `IsOperationalStaff`  [INFERRED]
  AUDITORIA_COMPLETA_TAPSERVE.md → backend/apps/identity/permissions.py
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (169 total, 46 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "billing/views.py"
Cohesion: 0.08
Nodes (45): onboarding_data(), configured(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), commercial_operation_allowed(), grace_days() (+37 more)

### Community 2 - "LoadingSkeleton"
Cohesion: 0.06
Nodes (66): EmptyState(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), ServiceRequests(), CatalogManagement(), DeliveryAction(), ItemContent() (+58 more)

### Community 3 - "request"
Cohesion: 0.05
Nodes (96): normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, Toast(), ToastProvider(), update() (+88 more)

### Community 4 - "test_client_experience_update.py"
Cohesion: 0.05
Nodes (45): connected_devices(), live_devices(), DomainEvent, Meta, RealtimeLease, Meta, acquire(), connection_parameters() (+37 more)

### Community 5 - "SessionSettlement.tsx"
Cohesion: 0.11
Nodes (25): count, dateLabel(), Group, periods, Report, ReportBreakdown(), SalesReport(), SalesReportResults() (+17 more)

### Community 6 - "identity/platform.py"
Cohesion: 0.09
Nodes (22): PlatformPlanApplyView, PlatformPlanChangeView, PlatformReplayView, DetailView, PlatformAuditEvent, PlatformOperator, CompanyInput, CompanyOutput (+14 more)

### Community 7 - "ui-harness.tsx"
Cohesion: 0.06
Nodes (40): PointOutput, Meta, PublicView, ProductionItemOutput, Meta, work_items(), BatchOutput, Meta (+32 more)

### Community 8 - "identity/views.py"
Cohesion: 0.07
Nodes (35): CanManagePoints, OwnerContextView, can_continue_after_suspension(), CanManageMenu, CanManageStaff, IsActiveStaff, IsAuthenticatedStaff, ContextOutput (+27 more)

### Community 9 - "DeviceAccess"
Cohesion: 0.08
Nodes (44): DeviceAccess, Meta, cipher(), digest(), atomic_write(), credentials(), point_data(), approve_request() (+36 more)

### Community 10 - "config/urls.py"
Cohesion: 0.05
Nodes (54): AdmissionDecisionView, NfcAuthorizeView, StaffAdmissionsView, CreateInput, AccessInput, DeviceOutput, Meta, IdentifierInput (+46 more)

### Community 11 - "Icon"
Cohesion: 0.06
Nodes (61): subscriptionStatusPath, ActionNotice, ActionPopup(), ConfirmDialog(), Feedback(), Button(), Icon(), paths (+53 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.21
Nodes (20): jwks_ttl(), b64(), gis_start(), gis_submit(), post(), start(), test_existing_email_is_linked_only_after_password_authentication(), test_gis_activation_creates_owner_only_after_valid_invitation() (+12 more)

### Community 13 - "commerce/platform.py"
Cohesion: 0.07
Nodes (50): audit_plate(), change_binding(), change_plate(), record_reading(), capability_url(), validated_password(), attempt(), run() (+42 more)

### Community 14 - "record"
Cohesion: 0.04
Nodes (118): Origem e fidelidade das interfaces, FulfillmentBadge(), FulfillmentSelector(), CustomerHeader(), ParticipantChip(), PopularityBadge(), QuantitySelector(), StickyActionBar() (+110 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (43): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+35 more)

### Community 16 - "Conflict"
Cohesion: 0.09
Nodes (36): validated(), UnitsView, CommerceEvent, CardView, CommerceOwner, contract_for(), ContractActionView, order_data() (+28 more)

### Community 17 - "platform_points.py"
Cohesion: 0.11
Nodes (22): development_origin(), plate_data(), PlateInput, create_points(), PlatformPlateList, PlatformPointAccess, PlatformPointBatch, PlatformPointDetail (+14 more)

### Community 18 - "catalog/views.py"
Cohesion: 0.07
Nodes (33): search_catalog(), CategoryOutput, Meta, GroupOutput, Meta, OptionOutput, Meta, PhotoOutput (+25 more)

### Community 19 - "setup_unit.py"
Cohesion: 0.09
Nodes (4): Command, configure_platform(), Command, configure_unit()

### Community 20 - "Project Operations Documentation"
Cohesion: 0.09
Nodes (31): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177 (+23 more)

### Community 21 - "test_activation_codes.py"
Cohesion: 0.14
Nodes (28): digest_code(), code_mode(), generate(), operator(), registration(), test_code_is_rolled_back_after_provisioning_and_routes_stay_closed(), test_concurrent_redemption_creates_exactly_one_company(), redeem() (+20 more)

### Community 22 - "app/App.tsx"
Cohesion: 0.08
Nodes (37): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+29 more)

### Community 23 - "api.py"
Cohesion: 0.07
Nodes (17): ServiceShift, Meta, PeriodInput, report_dates(), SalesReportView, customer_ordering_open(), ServiceShiftView, shift_open() (+9 more)

### Community 24 - "django_db"
Cohesion: 0.02
Nodes (62): Migration, Migration, Migration, Migration, Migration, revoke_legacy_access(), Migration, Migration (+54 more)

### Community 25 - "identity/models.py"
Cohesion: 0.06
Nodes (34): Command, Command, MfaChallenge, Meta, MfaCredential, RateBucket, Role, Meta (+26 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.13
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "payments.py"
Cohesion: 0.10
Nodes (39): api(), AsaasRejected, AsaasUnavailable, hosted_checkout(), hosted_document(), json_body(), money(), resource() (+31 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "post_with_csrf"
Cohesion: 0.08
Nodes (67): OrderBatch, Channel, Meta, OrderItem, Fulfillment, Meta, State, ServiceSession (+59 more)

### Community 30 - "ErrorState"
Cohesion: 0.04
Nodes (102): ErrorState(), AdminBilling(), load(), save(), Billing, billingApi, Checkout, dateLabel() (+94 more)

### Community 31 - "mfa.test.mjs"
Cohesion: 0.09
Nodes (11): output, parent, report, root, { values }, port, root, server (+3 more)

### Community 32 - "production.py"
Cohesion: 0.19
Nodes (7): SectorOutput, Meta, assigned_sectors(), ProductionQuery, SectorAssignmentOutput, SectorOptionsView, test_production_list_parameters_are_bounded_and_strict()

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.20
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "ActivationDetailsInput"
Cohesion: 0.22
Nodes (8): ActivationDetailsInput, ActivationRegisterInput, ContactInput, EmailInput, LoginInput, RegisterInput, ActivationCompleteInput, CompleteInput

### Community 37 - "test_settlement.py"
Cohesion: 0.18
Nodes (19): Banco de dados e histórico, Permission, ExternalReceipt, Meta, Method, SessionLifecycleEvent, Meta, SessionPoint (+11 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "test_distributed_realtime.py"
Cohesion: 0.12
Nodes (11): wait_for_port(), test_committed_order_notifies_two_independent_native_asgi_processes(), listener_pids_on_event_database(), native_http(), replace_stopped_worker(), scenario(), start_worker(), stop_worker() (+3 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "test_commerce.py"
Cohesion: 0.14
Nodes (26): company_has_financial_access(), next_month(), CommercialSettings, Meta, UnitActivation, Meta, commercial(), payload() (+18 more)

### Community 44 - "subprocess"
Cohesion: 0.16
Nodes (11): generate_certificate(), lab_executable(), loopback_port(), restart_postgres_container(), start_proxy(), database_arguments(), executable(), main() (+3 more)

### Community 45 - "google_login.py"
Cohesion: 0.10
Nodes (25): signup_enabled(), authorize_intent(), callback_uri(), complete_link(), configured(), CredentialInput, digest(), finish_identity() (+17 more)

### Community 46 - "test_functional_restructure.py"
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

### Community 51 - "catalog/services.py"
Cohesion: 0.14
Nodes (12): PublicProductPhotoView, ProductPhoto, Meta, available_products(), delete_image(), money(), normalize_image(), quote() (+4 more)

### Community 52 - "interventions.py"
Cohesion: 0.08
Nodes (22): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, publish_catalog_change(), require_permission(), change_item(), item_record() (+14 more)

### Community 53 - "Médio"
Cohesion: 0.12
Nodes (17): Baixo, Crítico, D. Problemas encontrados, Médio, Oportunidade, TS-09 · Totais históricos e reimpressão refletem estado atual, TS-10 · A página de impressão do QR gera imagem proibida por sua CSP, TS-11 · A plataforma cria tenants, mas não oferece ciclo de vida completo (+9 more)

### Community 54 - "TapServe · Correções do Grupo 1"
Cohesion: 0.12
Nodes (15): Aceite pelo proxy TLS/WSS em staging, Backup e restauração, Ensaio em Linux com Nginx e WSS, GitHub Actions na branch de homologação, PostgreSQL e dois Daphne nativos, Transição de acesso e expediente, A. Diagnóstico, B. Arquivos modificados (+7 more)

### Community 55 - "AUDITORIA_COMPLETA_TAPSERVE.md"
Cohesion: 0.09
Nodes (18): A. Resumo executivo, C. Inventário de funcionalidades, Controles e lacunas examinados, E. Segurança, Essenciais para ingresso comercial, Evolução condicionada ao produto contratado, F. Infraestrutura e produção, G. Funcionalidades a completar (+10 more)

### Community 56 - "Estado do TapServe para piloto"
Cohesion: 0.40
Nodes (5): Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério

### Community 57 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Alterações implementadas, Animações e microinterações, Arquivos e finalidade, Estado da entrega, Pendências reais e limites, Refinamento da landing page TapServe — 13/11/2026, Assets e publicação (+4 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "shipping.py"
Cohesion: 0.08
Nodes (22): NoRedirects, ShippingConnection, OAuthCallbackView, OAuthStartView, settings_data(), SettingsView, access_token(), authorization_url() (+14 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformCommerce.tsx"
Cohesion: 0.09
Nodes (39): AddressFields(), PhysicalOrder, Audit, boxFields, Code, Detail, Form(), NDEF() (+31 more)

### Community 63 - "rate_limit"
Cohesion: 0.09
Nodes (28): AdmissionOutput, Meta, AdmissionQuery, TokenInput, CheckoutInput, OnboardingUpdateInput, UnitCreateInput, Address (+20 more)

### Community 64 - "accounts.py"
Cohesion: 0.06
Nodes (34): create_point_record(), AccountEmailView, AccountTokenView, activate_owner(), ActivationCompanyInput, allow_request(), CompanyInput, CompanyOnboardingView (+26 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 68 - "test_interface_update.py"
Cohesion: 0.16
Nodes (15): ItemEditInput, SelectedOption, Meta, SessionParticipant, Meta, Audience, test_catalog_invalidation_is_point_scoped_and_rolled_back(), test_edit_participant_preserves_prices_options_and_history() (+7 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento da landing page TapServe — 13/11/2026"
Cohesion: 0.10
Nodes (17): Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução (+9 more)

### Community 93 - "uuid"
Cohesion: 0.10
Nodes (22): test_policy_http_conflict_preserves_winner_and_allows_explicit_rebase(), edit(), send(), noisy_image(), test_gallery_accepts_large_valid_multipart_without_relaxing_other_routes(), test_gallery_upload_over_real_http_preserves_boundaries(), multipart(), call_body() (+14 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "src/App.tsx"
Cohesion: 0.15
Nodes (14): App(), MobileMenu(), navLinks, configured, loginUrl, notFoundRoute, routeFor(), routes (+6 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "fetch_signing_keys"
Cohesion: 0.18
Nodes (13): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, provider_json(), signing_key(), verify_token(), unreachable() (+5 more)

### Community 103 - "change_request"
Cohesion: 0.14
Nodes (15): ServiceRequest, Kind, Meta, State, PublicRequestCancelView, PublicRequestReceiptView, PublicRequestsView, RequestCommand (+7 more)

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
Cohesion: 0.25
Nodes (8): Auditoria jurídica e de dados — TapServe, Bloqueio de lançamento e revisão, Capturas reais e acesso seguro, Escopo e método, Fontes oficiais consultadas em 13/11/2026, Funcionalidades e alegações comerciais, Inventário do site e decisão sobre cookies, Matriz de tratamento

### Community 110 - "Cancelamento e reembolso — minuta"
Cohesion: 0.22
Nodes (8): 1. Escopo e responsável, 2. Como iniciar uma solicitação, 3. Efeito, renovação e cobrança, 4. Arrependimento, reembolso e cobranças discutidas, 5. Implantação e material físico, 6. Dados após o encerramento, 7. Aprovação e consistência, Cancelamento e reembolso — minuta

### Community 111 - "Execução do site TapServe V3"
Cohesion: 0.22
Nodes (8): 14/11/2026 — Preloader do site, Conferências e ajustes finais, Decisões e conflitos registrados antes da implementação, Direção de arte, Execução do site TapServe V3, Fases em sequência, Fontes e escopo, Segurança da implementação

### Community 112 - "Product"
Cohesion: 0.09
Nodes (33): Category, Meta, Menu, Option, Meta, OptionGroup, Meta, Product (+25 more)

### Community 113 - "os"
Cohesion: 0.14
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 114 - "verify_environment.py"
Cohesion: 0.23
Nodes (8): credential_path(), seed_environment(), validate_destination(), Command, client(), order(), expect(), post()

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "DomainConsumer"
Cohesion: 0.38
Nodes (3): audience(), DomainConsumer, renew()

### Community 118 - "H. Arquitetura, desempenho e experiência"
Cohesion: 0.50
Nodes (4): Cenários de carga, Evolução sem reescrita, Experiência por papel, H. Arquitetura, desempenho e experiência

### Community 119 - "documents.tsx"
Cohesion: 0.16
Nodes (12): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+4 more)

### Community 120 - "demo.py"
Cohesion: 0.06
Nodes (52): IdempotencyRecord, Meta, rate_limit(), advance(), browser_request(), call(), customer_device(), ensure() (+44 more)

### Community 121 - "re"
Cohesion: 0.16
Nodes (10): Migration, number_existing_tables(), backup(), checksum(), main(), media_members(), restore_media(), retention_candidates() (+2 more)

### Community 124 - "write_product"
Cohesion: 0.17
Nodes (8): ImageInput, ProductOutput, Meta, write_product(), CatalogDetailView, CatalogView, ProductImageView, validate_upload_count()

### Community 126 - "frontend/src/main.tsx"
Cohesion: 0.19
Nodes (4): ErrorBoundary, restoreFocus(), reportRecoverableError(), root

### Community 127 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 128 - "billing/views.py"
Cohesion: 0.08
Nodes (60): create_checkout(), expire_canceled_periods(), queue_notifications(), recover_checkout(), send_account_email(), send_billing_email(), send_message(), Command (+52 more)

### Community 130 - "pytest"
Cohesion: 0.07
Nodes (12): test_api_404_is_json_without_masking_auth_or_valid_endpoints(), test_dry_run_rolls_back_records_and_never_writes_credentials_or_media(), test_full_seed_is_additive_idempotent_and_preserves_real_domain_invariants(), profiles(), test_lab_backup_never_overwrites_existing_archive(), test_lab_restore_rejects_non_disposable_or_nonlocal_configuration(), test_platform_is_explicit_and_does_not_bypass_staff_scope(), test_setup_commands_are_idempotent_and_never_output_credentials() (+4 more)

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 132 - "ReasonInput"
Cohesion: 0.24
Nodes (3): ReasonInput, CatalogSchema, page_serializer()

### Community 133 - "identity"
Cohesion: 0.17
Nodes (13): 1. Bloqueadores de produção, 2. Correções críticas para o caminho de operação, 3. Correções de alta prioridade, 4. Correções de média prioridade, 5. Melhorias de baixa prioridade, 6. Evoluções futuras, B. Arquitetura atual, Camadas e dependências (+5 more)

### Community 134 - "ui-regressions.mjs"
Cohesion: 0.18
Nodes (7): call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 139 - "access/services.py"
Cohesion: 0.09
Nodes (47): admission_data(), admission_for(), AdmissionClaimView, AdmissionDecision, AdmissionPollView, decide_admission(), _decide_admission(), invalidate_admissions() (+39 more)

### Community 140 - "Alto"
Cohesion: 0.22
Nodes (9): Alto, TS-01 · O QR pode continuar válido após ser desativado, TS-02 · Posse do link substitui a admissão em parte dos fluxos, TS-03 · A suspensão comercial pode impedir o encerramento de contas abertas, TS-04 · O CI do site consome o build antes de produzi-lo, TS-05 · Realtime nativo entre processos ainda carece de aceite do candidato, TS-06 · A topologia atual não dá cobertura WS simultânea para milhares de clientes, TS-07 · Recuperação integral e resposta a incidentes ainda dependem de aceite externo (+1 more)

### Community 141 - "test_dev_launcher.py"
Cohesion: 0.25
Nodes (3): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses()

### Community 142 - "Relatório de testes do release"
Cohesion: 0.06
Nodes (22): contrast(), css, luminance(), batches, calls, id, itemId, itemWrites (+14 more)

### Community 143 - "form-changes.test.mjs"
Cohesion: 0.11
Nodes (9): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Form (+1 more)

### Community 144 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.25
Nodes (8): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída

### Community 147 - "Relatório de testes do release"
Cohesion: 0.40
Nodes (5): Registro de validações anteriores, Regressão integral de linha de base, Relatório de testes do release, Repetições direcionadas e ensaios, Validação da jornada de uma conta nova

### Community 148 - "I. Testes e qualidade"
Cohesion: 0.50
Nodes (4): Cobertura existente, I. Testes e qualidade, Prioridade de testes necessários, Verificações feitas nesta auditoria

### Community 149 - "token"
Cohesion: 0.20
Nodes (10): attempt(), upload(), google(), provider(), number(), token(), rotated(), upload() (+2 more)

### Community 150 - "Auditoria técnica do MVP"
Cohesion: 0.50
Nodes (3): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente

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

### Community 172 - "test_update.py"
Cohesion: 0.08
Nodes (44): resolve_staff(), StaffIdentity, StaffSessionAuthentication, AuditEvent, Meta, Role, Staff, Meta (+36 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies`, `Staff-declared external receipt and reversal` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1308 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `orders()` connect `record` to `LoadingSkeleton`, `request`, `identity`?**
  _High betweenness centrality (0.263) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `identity()` connect `identity` to `demo.py`, `test_update.py`?**
  _High betweenness centrality (0.204) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Conflict` (e.g. with `AdmissionClaimView` and `_decide_admission()`) actually correct?**
  _`Conflict` has 45 INFERRED edges - model-reasoned connections that need verification._
- **Should `billing/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08482523444160273 - nodes in this community are weakly interconnected._