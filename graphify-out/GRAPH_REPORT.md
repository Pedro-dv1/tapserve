# Graph Report - tapserve  (2026-12-09)

## Corpus Check
- 457 files · ~294,615 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .css 13, .example 8, (none) 4)

## Summary
- 4012 nodes · 14579 edges · 162 communities (116 shown, 46 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1531 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e0e365e1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- shipping.py
- text
- request
- post_with_csrf
- ErrorState
- record
- ui-harness.tsx
- orders/views.py
- platform_points.py
- SubscriptionStatus.tsx
- access/services.py
- test_google_login.py
- commerce/platform.py
- Icon
- env
- PlatformScreen.tsx
- Company
- secrets
- identity/views.py
- Project Operations Documentation
- test_commerce.py
- Icon
- CanConcludeOperation
- django_db
- OwnerScreen.tsx
- Build and Secret Validation
- demo.py
- site/package.json
- AUDITORIA_COMPLETA_TAPSERVE.md
- test_settlement.py
- mfa.test.mjs
- billing/views.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- post_with_csrf
- django_conf
- compilerOptions
- config/urls.py
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- google-identity.test.mjs
- PlatformCommerce.tsx
- google_login.py
- test_functional_restructure.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- ui.tsx
- ServicePoint
- Entrega do site TapServe V3
- test_activation_codes.py
- customer-refinement.mjs
- Conflict
- Integrações comerciais do TapServe
- ProbeClient
- payments.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformCommerce.tsx
- rate_limit
- change_item
- TapServe Wordmark Design
- French Fries Demo Image
- documents.tsx
- browser.mjs
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento da landing page TapServe — 13/11/2026
- uuid
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- uuid
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- base64
- 11. Entregas em ordem de execução
- session_verified
- Alto
- pages.tsx
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- provisioning.py
- GRUPO1_CORRECOES_RELATORIO.md
- owner-redesign.test.mjs
- Matriz de páginas e experiência
- test_foundation.py
- accounts.py
- config/urls.py
- realtime.py
- local-env.test.mjs
- middleware.py
- RealtimeConnection
- BLOQUEIOS_EXTERNOS.md
- Médio
- page_serializer
- catalog/views.py
- identity/platform.py
- test_local_environments.py
- Implantação e recuperação do TapServe
- re
- J. Plano de execução
- configure_platform
- test_client_experience_update.py
- Socket
- test_saas_billing.py
- form-changes.test.mjs
- Refinamento da landing page TapServe — 13/11/2026
- Relatório de testes do release
- Refinamento final da landing page TapServe — 13/11/2026
- test_committed_order_notifies_two_independent_native_asgi_processes
- I. Testes e qualidade
- Command
- DeviceAuthentication
- Auditoria técnica do MVP
- ref_node_assert
- workspace_media
- production.py
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- payload

## God Nodes (most connected - your core abstractions)
1. `request()` - 137 edges
2. `post_with_csrf()` - 137 edges
3. `Conflict` - 120 edges
4. `AuditEvent` - 118 edges
5. `owner_client()` - 108 edges
6. `StrictSerializer` - 107 edges
7. `customer()` - 102 edges
8. `record()` - 95 edges
9. `ServicePoint` - 93 edges
10. `OrderItem` - 93 edges

## Surprising Connections (you probably didn't know these)
- `Controles e lacunas examinados` --references--> `CookieMutationAPIView`  [INFERRED]
  AUDITORIA_COMPLETA_TAPSERVE.md → backend/common/api.py
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `TS-03 · A suspensão comercial pode impedir o encerramento de contas abertas` --references--> `IsOperationalStaff`  [INFERRED]
  AUDITORIA_COMPLETA_TAPSERVE.md → backend/apps/identity/permissions.py
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (162 total, 46 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "shipping.py"
Cohesion: 0.09
Nodes (37): NoRedirects, attempt(), run(), attach_label(), cancel_label(), label_command(), print_label(), process_event() (+29 more)

### Community 2 - "text"
Cohesion: 0.08
Nodes (57): afterFailedSubmission(), decodeCart(), emptyCart(), orderPayload(), CustomerWorkspace(), addParticipant(), load(), navigate() (+49 more)

### Community 3 - "request"
Cohesion: 0.06
Nodes (85): normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, Toast(), update(), submit(), CallAction() (+77 more)

### Community 4 - "post_with_csrf"
Cohesion: 0.08
Nodes (47): StaffIdentity, AuditEvent, Meta, change_item(), ItemCancelInput, ItemCommand, ItemEditInput, StaffItemCancelInput (+39 more)

### Community 5 - "ErrorState"
Cohesion: 0.07
Nodes (59): FulfillmentBadge(), EmptyState(), ErrorState(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), DeliveryAction(), ItemContent() (+51 more)

### Community 6 - "record"
Cohesion: 0.07
Nodes (49): ConfirmDialog(), CustomerScreen(), MenuCache, reconcile(), decodeTables(), load(), submit(), decode() (+41 more)

### Community 7 - "ui-harness.tsx"
Cohesion: 0.08
Nodes (21): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+13 more)

### Community 8 - "orders/views.py"
Cohesion: 0.07
Nodes (38): PublicView, IdempotencyRecord, Meta, ProductionItemOutput, Meta, work_items(), BatchOutput, Meta (+30 more)

### Community 9 - "platform_points.py"
Cohesion: 0.09
Nodes (32): audit_plate(), change_binding(), change_plate(), development_origin(), plate_data(), PlateInput, record_reading(), create_points() (+24 more)

### Community 10 - "SubscriptionStatus.tsx"
Cohesion: 0.10
Nodes (37): subscriptionStatusPath, AdminBilling(), load(), save(), authorization, checks, notices, Billing (+29 more)

### Community 11 - "access/services.py"
Cohesion: 0.08
Nodes (50): invalidate_admissions(), active_device(), change_point(), configure_identifier(), create_point(), device_is_current(), exchange(), revoke_point_credentials() (+42 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.11
Nodes (33): GoogleCredentialChallenge, GoogleIdentity, attempt(), b64(), gis_start(), gis_submit(), google(), provider() (+25 more)

### Community 13 - "commerce/platform.py"
Cohesion: 0.07
Nodes (20): capability_url(), AuditView, CasesView, code_data(), CodesView, DetailView, OAuthCallbackView, OAuthStartView (+12 more)

### Community 14 - "Icon"
Cohesion: 0.12
Nodes (35): AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector(), select(), MobileNavigation(), adminNavigation, attendantNavigation (+27 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (43): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+35 more)

### Community 16 - "PlatformScreen.tsx"
Cohesion: 0.16
Nodes (23): SecretInput(), Challenge, decodeChallenge(), MfaChallenge(), submit(), MfaSettings(), change(), replace() (+15 more)

### Community 17 - "Company"
Cohesion: 0.09
Nodes (32): api(), AsaasRejected, AsaasUnavailable, hosted_checkout(), hosted_document(), json_body(), money(), resource() (+24 more)

### Community 18 - "secrets"
Cohesion: 0.06
Nodes (49): admission_for(), DeviceAccess, Meta, DeviceAdmission, Meta, approve_request(), test_access_is_bound_idempotent_and_has_no_staff_privilege(), test_copied_static_url_needs_separate_staff_consent_for_each_browser() (+41 more)

### Community 19 - "identity/views.py"
Cohesion: 0.07
Nodes (43): CheckoutInput, Address, Card, CardInput, CaseAction, CodeInput, ContractInput, FinanceAction (+35 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.09
Nodes (31): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177 (+23 more)

### Community 21 - "test_commerce.py"
Cohesion: 0.11
Nodes (30): company_has_financial_access(), next_month(), CommercialSettings, Meta, PhysicalOrder, Channel, UnitActivation, Meta (+22 more)

### Community 22 - "Icon"
Cohesion: 0.07
Nodes (68): Origem e fidelidade das interfaces, ActionNotice, ActionPopup(), Feedback(), FulfillmentSelector(), Button(), CustomerHeader(), Icon() (+60 more)

### Community 23 - "CanConcludeOperation"
Cohesion: 0.09
Nodes (33): settle(), change_settlement(), _change_settlement(), close_session(), CommandResultOutput, CommandResultQuery, ExternalReceiptInput, ExternalReceiptOutput (+25 more)

### Community 24 - "django_db"
Cohesion: 0.02
Nodes (59): Migration, Migration, Migration, Migration, Migration, revoke_legacy_access(), Migration, Migration (+51 more)

### Community 25 - "OwnerScreen.tsx"
Cohesion: 0.12
Nodes (32): monthlyQuote(), phoneDisplay(), phoneValue(), validPhone(), Contract(), changeStep(), checkout(), methods (+24 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.14
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "demo.py"
Cohesion: 0.13
Nodes (26): create_staff(), advance(), atomic_write(), browser_request(), call(), credential_path(), credentials(), customer_device() (+18 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "AUDITORIA_COMPLETA_TAPSERVE.md"
Cohesion: 0.09
Nodes (20): A. Resumo executivo, C. Inventário de funcionalidades, Cenários de carga, Controles e lacunas examinados, E. Segurança, Essenciais para ingresso comercial, Evolução condicionada ao produto contratado, Evolução sem reescrita (+12 more)

### Community 30 - "test_settlement.py"
Cohesion: 0.26
Nodes (15): Banco de dados e histórico, ExternalReceipt, Meta, Method, SessionLifecycleEvent, Meta, command(), open_session() (+7 more)

### Community 31 - "mfa.test.mjs"
Cohesion: 0.09
Nodes (11): output, parent, report, root, { values }, port, root, server (+3 more)

### Community 32 - "billing/views.py"
Cohesion: 0.10
Nodes (28): onboarding_data(), subscription_allows_access(), usage_for(), OnboardingProgress, Mode, Plan, BillingOwnerView, CancelView (+20 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.20
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "post_with_csrf"
Cohesion: 0.11
Nodes (31): Command, totp(), Permission, Role, RateBucket, Role, Meta, post_with_csrf() (+23 more)

### Community 37 - "django_conf"
Cohesion: 0.11
Nodes (6): Migration, Migration, Migration, Migration, commercial_only(), commercial_path()

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "config/urls.py"
Cohesion: 0.06
Nodes (26): admission_data(), AdmissionClaimView, AdmissionDecision, AdmissionDecisionView, AdmissionOutput, Meta, AdmissionPollView, AdmissionQuery (+18 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "google-identity.test.mjs"
Cohesion: 0.20
Nodes (16): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+8 more)

### Community 44 - "PlatformCommerce.tsx"
Cohesion: 0.08
Nodes (32): addressFields, AddressFields(), cardFields, Commerce, Contract, financialLabels, newSelection(), normalizeAddress() (+24 more)

### Community 45 - "google_login.py"
Cohesion: 0.07
Nodes (39): allow_request(), create_registration(), RegisterView, sign_in_owner(), signup_enabled(), validated(), lock_available_code(), authorize_intent() (+31 more)

### Community 46 - "test_functional_restructure.py"
Cohesion: 0.11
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
Cohesion: 0.09
Nodes (22): D01 — D01-demo-burger, D02 — D02-demo-fries, D03 — D03-demo-soda, D04 — D04-demo-water, D05 — D05-demo-brownie, D06 — D06-demo-milkshake, D07 — D07-demo-chicken, D08 — D08-demo-salad (+14 more)

### Community 51 - "ui.tsx"
Cohesion: 0.21
Nodes (10): App(), MobileMenu(), notFoundRoute, routeFor(), routes, root, route, render() (+2 more)

### Community 53 - "ServicePoint"
Cohesion: 0.08
Nodes (40): ServicePoint, Kind, Meta, Category, Meta, Menu, Option, Meta (+32 more)

### Community 54 - "Entrega do site TapServe V3"
Cohesion: 0.25
Nodes (8): Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original, Jurídico e comercial, Motion e interação, Páginas, Testes e execução local

### Community 55 - "test_activation_codes.py"
Cohesion: 0.11
Nodes (37): send_account_email(), send_billing_email(), send_message(), AccountEmail, ActivationCode, Meta, OwnerRegistration, Meta (+29 more)

### Community 56 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 57 - "Conflict"
Cohesion: 0.10
Nodes (43): configured(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), can_continue_after_suspension(), commercial_operation_allowed(), compromised_payment() (+35 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "payments.py"
Cohesion: 0.16
Nodes (25): grace_days(), expire_canceled_periods(), recover_checkout(), CheckoutSession, Status, PixAuthorization, attach_card(), checkout_payments() (+17 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformCommerce.tsx"
Cohesion: 0.17
Nodes (21): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, readTag(), verifyTag(), Window (+13 more)

### Community 63 - "rate_limit"
Cohesion: 0.08
Nodes (29): owner_session(), Command, audit(), begin_challenge(), challenge_data(), change_credential(), finish_challenge(), MfaChallengeOutput (+21 more)

### Community 64 - "change_item"
Cohesion: 0.08
Nodes (21): CanManagePoints, CanManageMenu, CanConcludeOperation, CanManageStaff, IsActiveStaff, IsAuthenticatedStaff, IsOperationalStaff, item_record() (+13 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "documents.tsx"
Cohesion: 0.13
Nodes (15): appRoute(), customerRoute(), contact, Document, legalDocuments, LegalKind, legalSources, legalVersion (+7 more)

### Community 68 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento da landing page TapServe — 13/11/2026"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados, Assets e publicação (+4 more)

### Community 93 - "uuid"
Cohesion: 0.11
Nodes (31): DomainEvent, Meta, RealtimeLease, Meta, assert_no_refresh(), test_committed_event_and_trigger_are_visible_on_independent_connection(), test_listener_failure_is_logged_closed_and_next_connection_resubscribes(), scenario() (+23 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "uuid"
Cohesion: 0.07
Nodes (30): ProductPhoto, Meta, Audience, StaffRequestCommand, test_group1_backup_restores_database_media_and_ciphertext(), test_catalog_invalidation_is_point_scoped_and_rolled_back(), test_lab_backup_never_overwrites_existing_archive(), test_lab_restore_rejects_non_disposable_or_nonlocal_configuration() (+22 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "base64"
Cohesion: 0.16
Nodes (11): generate_certificate(), lab_executable(), loopback_port(), restart_postgres_container(), start_proxy(), database_arguments(), executable(), main() (+3 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "session_verified"
Cohesion: 0.18
Nodes (5): OwnerContextView, PlatformMfaSettingsView, session_verified(), StaffMfaSettingsView, PlatformAuthentication

### Community 103 - "Alto"
Cohesion: 0.22
Nodes (9): Alto, TS-01 · O QR pode continuar válido após ser desativado, TS-02 · Posse do link substitui a admissão em parte dos fluxos, TS-03 · A suspensão comercial pode impedir o encerramento de contas abertas, TS-04 · O CI do site consome o build antes de produzi-lo, TS-05 · Realtime nativo entre processos ainda carece de aceite do candidato, TS-06 · A topologia atual não dá cobertura WS simultânea para milhares de clientes, TS-07 · Recuperação integral e resposta a incidentes ainda dependem de aceite externo (+1 more)

### Community 104 - "pages.tsx"
Cohesion: 0.13
Nodes (34): Validações e evidências, Demo(), DesktopScreen(), journey, Journey(), NfcPlaque(), OperationFlow(), PhonePreview() (+26 more)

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

### Community 112 - "provisioning.py"
Cohesion: 0.14
Nodes (6): Migration, Command, configure_unit(), assign_responsible(), provision_first_unit(), initialize_roles()

### Community 113 - "GRUPO1_CORRECOES_RELATORIO.md"
Cohesion: 0.12
Nodes (15): Aceite pelo proxy TLS/WSS em staging, Backup e restauração, Ensaio em Linux com Nginx e WSS, GitHub Actions na branch de homologação, PostgreSQL e dois Daphne nativos, Transição de acesso e expediente, A. Diagnóstico, B. Arquivos modificados (+7 more)

### Community 114 - "owner-redesign.test.mjs"
Cohesion: 0.39
Nodes (7): focusObscured(), keyboardGeometry(), watchMobileKeyboard(), clearGeometry(), schedule(), update(), hook

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "test_foundation.py"
Cohesion: 0.12
Nodes (13): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+5 more)

### Community 118 - "accounts.py"
Cohesion: 0.09
Nodes (25): create_point_record(), AccountEmailView, AccountTokenView, activate_owner(), ActivationCompanyInput, ActivationDetailsInput, ActivationRegisterInput, CompanyInput (+17 more)

### Community 119 - "config/urls.py"
Cohesion: 0.06
Nodes (41): RevokePointDevicesView, AccessInput, DeviceOutput, Meta, IdentifierInput, PointBatchInput, PointBatchOutput, PointInput (+33 more)

### Community 120 - "realtime.py"
Cohesion: 0.11
Nodes (10): resolve_staff(), StaffSessionAuthentication, acquire(), audience(), connection_parameters(), DomainConsumer, listen(), renew() (+2 more)

### Community 124 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.18
Nodes (7): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release, O que o proprietário precisa confirmar antes do lançamento

### Community 125 - "Médio"
Cohesion: 0.12
Nodes (17): Baixo, Crítico, D. Problemas encontrados, Médio, Oportunidade, TS-09 · Totais históricos e reimpressão refletem estado atual, TS-10 · A página de impressão do QR gera imagem proibida por sua CSP, TS-11 · A plataforma cria tenants, mas não oferece ciclo de vida completo (+9 more)

### Community 127 - "catalog/views.py"
Cohesion: 0.04
Nodes (65): PublicUnitLogoView, PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, search_catalog(), CategoryOutput (+57 more)

### Community 128 - "identity/platform.py"
Cohesion: 0.06
Nodes (33): ActivationCodesView, ActivationCodeView, code_data(), digest_code(), GenerateInput, ListInput, RevokeActivationCodeView, state_filters() (+25 more)

### Community 130 - "test_local_environments.py"
Cohesion: 0.07
Nodes (8): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles(), inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 132 - "re"
Cohesion: 0.16
Nodes (10): Migration, number_existing_tables(), backup(), checksum(), main(), media_members(), restore_media(), retention_candidates() (+2 more)

### Community 133 - "J. Plano de execução"
Cohesion: 0.17
Nodes (13): 1. Bloqueadores de produção, 2. Correções críticas para o caminho de operação, 3. Correções de alta prioridade, 4. Correções de média prioridade, 5. Melhorias de baixa prioridade, 6. Evoluções futuras, B. Arquitetura atual, Camadas e dependências (+5 more)

### Community 135 - "test_client_experience_update.py"
Cohesion: 0.08
Nodes (54): cipher(), digest(), SelectedOption, Meta, customer(), test_point_admin_is_scoped_and_creation_is_idempotent(), patch(), test_check_request_uses_existing_queue_and_session_idempotently() (+46 more)

### Community 139 - "test_saas_billing.py"
Cohesion: 0.16
Nodes (38): create_checkout(), require_capacity(), queue_notifications(), BillingCustomer, BillingNotification, Meta, Payment, Subscription (+30 more)

### Community 140 - "form-changes.test.mjs"
Cohesion: 0.11
Nodes (9): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Form (+1 more)

### Community 141 - "Refinamento da landing page TapServe — 13/11/2026"
Cohesion: 0.33
Nodes (6): Alterações implementadas, Animações e microinterações, Arquivos e finalidade, Estado da entrega, Pendências reais e limites, Refinamento da landing page TapServe — 13/11/2026

### Community 142 - "Relatório de testes do release"
Cohesion: 0.40
Nodes (5): Registro de validações anteriores, Regressão integral de linha de base, Relatório de testes do release, Repetições direcionadas e ensaios, Validação da jornada de uma conta nova

### Community 143 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.25
Nodes (8): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída

### Community 144 - "test_committed_order_notifies_two_independent_native_asgi_processes"
Cohesion: 0.23
Nodes (9): wait_for_port(), test_committed_order_notifies_two_independent_native_asgi_processes(), listener_pids_on_event_database(), native_http(), replace_stopped_worker(), scenario(), start_worker(), stop_worker() (+1 more)

### Community 145 - "I. Testes e qualidade"
Cohesion: 0.50
Nodes (4): Cobertura existente, I. Testes e qualidade, Prioridade de testes necessários, Verificações feitas nesta auditoria

### Community 148 - "Auditoria técnica do MVP"
Cohesion: 0.50
Nodes (3): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente

### Community 149 - "ref_node_assert"
Cohesion: 0.05
Nodes (22): cart, line, contrast(), css, luminance(), hooks, hooks, hooks (+14 more)

### Community 155 - "production.py"
Cohesion: 0.07
Nodes (24): AssociationIds, CategoryInput, Meta, GroupInput, Meta, MenuInput, Meta, OptionInput (+16 more)

### Community 163 - "payload"
Cohesion: 0.07
Nodes (40): Command, OrderBatch, Channel, Meta, ServiceRequest, Kind, Meta, State (+32 more)

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies`, `Staff-declared external receipt and reversal` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1282 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `orders()` connect `text` to `ErrorState`, `request`, `J. Plano de execução`?**
  _High betweenness centrality (0.312) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `identity()` connect `J. Plano de execução` to `demo.py`, `post_with_csrf`?**
  _High betweenness centrality (0.241) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `Conflict` (e.g. with `AdmissionClaimView` and `_decide_admission()`) actually correct?**
  _`Conflict` has 43 INFERRED edges - model-reasoned connections that need verification._
- **Should `shipping.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08892921960072596 - nodes in this community are weakly interconnected._