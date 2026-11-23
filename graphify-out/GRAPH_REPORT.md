# Graph Report - tapserve  (2026-11-20)

## Corpus Check
- 391 files · ~224,659 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: .css 11, (none) 4, .example 4)

## Summary
- 3209 nodes · 11544 edges · 149 communities (108 shown, 41 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1285 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ddcce164`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- os
- Product
- request
- config/urls.py
- payload
- config/urls.py
- ui-harness.tsx
- ItemOutput
- StrictSerializer
- NfcConfigurator.tsx
- django_db
- test_mfa.py
- Subscription
- fetch_signing_keys
- gallery.py
- SubscriptionStatus.tsx
- test_saas_billing.py
- ServicePoint
- Operation.tsx
- Project Operations Documentation
- record
- test_foundation.py
- post_with_csrf
- allow_request
- app/App.tsx
- Build and Secret Validation
- settlement.py
- site/package.json
- PlatformScreen.tsx
- catalog/views.py
- webhooks.py
- session_verified
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- operational.test.mjs
- pytest
- compilerOptions
- uuid
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- StaffScreen.tsx
- test_local_environments.py
- DomainConsumer
- video.py
- OwnerScreen.tsx
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- Refinamento da landing page TapServe — 13/11/2026
- orders/views.py
- google_login.py
- site/vite.config.js
- test_update.py
- google-identity.test.mjs
- site/vite.config.js
- demo.py
- form-changes.test.mjs
- Anexo de tratamento de dados pessoais — minuta
- OwnerContract.tsx
- ref_node_assert
- README.md
- TapServe Wordmark Design
- French Fries Demo Image
- pages.tsx
- test_google_login.py
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento final da landing page TapServe — 13/11/2026
- GoogleLink.tsx
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- re
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- time
- 11. Entregas em ordem de execução
- identity
- billing/views.py
- AuditEvent
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- api.py
- customer
- Matriz de páginas e experiência
- accounts.py
- Prompts e produção de imagens — TapServe V3
- seed_environment.py
- CustomerWorkspace.tsx
- ProbeClient
- Cadastro e contratação do TapServe
- RealtimeConnection
- bootstrap.py
- RequestOutput
- Entrega do site TapServe V3
- .has_permission
- asaas.py
- QA técnico — 13/11/2026
- customer-refinement.mjs
- owner-redesign.test.mjs
- ui-regressions.mjs
- browser.mjs
- Form
- identity/models.py
- token
- setup_platform.py
- asaas_webhook
- Socket
- StaffSessionAuthentication
- managed
- frontend/tests/contrast.test.mjs
- workspace_media
- DeviceAuthentication

## God Nodes (most connected - your core abstractions)
1. `post_with_csrf()` - 130 edges
2. `AuditEvent` - 125 edges
3. `request()` - 122 edges
4. `owner_client()` - 100 edges
5. `customer()` - 94 edges
6. `record()` - 94 edges
7. `OrderItem` - 87 edges
8. `CookieMutationAPIView` - 85 edges
9. `ServicePoint` - 83 edges
10. `payload()` - 75 edges

## Surprising Connections (you probably didn't know these)
- `Configuração do Sandbox` --references--> `identity()`  [INFERRED]
  SAAS_BILLING.md → backend/apps/orders/demo.py
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
- `Auditoria visual e funcional concluída` --references--> `decode()`  [INFERRED]
  docs/site/REFINAMENTO_FINAL_LANDING_2026-11-13.md → frontend/src/features/staff/SectorAssignments.tsx
- `5. Canais oficiais e comportamento de CTAs` --references--> `text()`  [INFERRED]
  assets_source/TAPSERVE_SUPERPROMPT_UNICO_CODEX_V3.md → frontend/src/lib/api.ts

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (149 total, 41 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "os"
Cohesion: 0.13
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 2 - "Product"
Cohesion: 0.08
Nodes (34): Category, Meta, Menu, Product, Meta, ProductionSector, Meta, ProductPhoto (+26 more)

### Community 3 - "request"
Cohesion: 0.08
Nodes (73): Toast(), update(), submit(), Photo, submit(), active, available, CatalogManagement() (+65 more)

### Community 4 - "config/urls.py"
Cohesion: 0.07
Nodes (47): AdmissionClaimView, AdmissionDecision, AdmissionDecisionView, AdmissionOutput, Meta, AdmissionPollView, AdmissionQuery, decide_admission() (+39 more)

### Community 5 - "payload"
Cohesion: 0.13
Nodes (33): _change_item(), OrderBatch, Channel, Meta, ServiceSession, Meta, State, SessionParticipant (+25 more)

### Community 6 - "config/urls.py"
Cohesion: 0.08
Nodes (30): admission_data(), AccessInput, DeviceOutput, Meta, IdentifierInput, PointInput, PointOutput, Meta (+22 more)

### Community 7 - "ui-harness.tsx"
Cohesion: 0.10
Nodes (17): ErrorBoundary, normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, ToastProvider(), reportRecoverableError() (+9 more)

### Community 8 - "ItemOutput"
Cohesion: 0.11
Nodes (12): change_item(), item_record(), ItemCancelInput, OrderingSettingsInput, OrderPolicyInput, OrderPolicyOutput, policy_data(), PublicItemCancelView (+4 more)

### Community 9 - "StrictSerializer"
Cohesion: 0.10
Nodes (20): TokenInput, CheckoutInput, OnboardingUpdateInput, UnitCreateInput, PlatformLogoutView, ContextOutput, PasswordLoginInput, PinLoginInput (+12 more)

### Community 10 - "NfcConfigurator.tsx"
Cohesion: 0.26
Nodes (12): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, verifyTag(), Window, writeTag() (+4 more)

### Community 11 - "django_db"
Cohesion: 0.02
Nodes (50): Migration, Migration, Migration, Migration, Migration, revoke_legacy_access(), Migration, Migration (+42 more)

### Community 12 - "test_mfa.py"
Cohesion: 0.15
Nodes (21): Command, challenge_data(), token_cipher(), totp(), MfaChallenge, Meta, MfaCredential, complete_mfa() (+13 more)

### Community 13 - "Subscription"
Cohesion: 0.17
Nodes (14): configured(), expire_canceled_periods(), send_account_email(), send_billing_email(), send_message(), Command, AccountEmail, BillingNotification (+6 more)

### Community 14 - "fetch_signing_keys"
Cohesion: 0.15
Nodes (16): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, jwks_ttl(), provider_json(), signing_key(), verify_token() (+8 more)

### Community 15 - "gallery.py"
Cohesion: 0.11
Nodes (16): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, PhotoOutput, Meta, delete_image() (+8 more)

### Community 16 - "SubscriptionStatus.tsx"
Cohesion: 0.11
Nodes (34): subscriptionStatusPath, AdminBilling(), load(), save(), authorization, checks, notices, Billing (+26 more)

### Community 17 - "test_saas_billing.py"
Cohesion: 0.19
Nodes (32): require_operation(), queue_notifications(), BillingCustomer, Payment, Plan, WebhookEvent, billing_today(), process_event() (+24 more)

### Community 18 - "ServicePoint"
Cohesion: 0.06
Nodes (53): admission_for(), DeviceAccess, Meta, DeviceAdmission, Meta, ServicePoint, Kind, Meta (+45 more)

### Community 19 - "Operation.tsx"
Cohesion: 0.09
Nodes (53): FulfillmentBadge(), ErrorState(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), DeliveryAction(), ItemContent(), Operation() (+45 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.09
Nodes (31): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177 (+23 more)

### Community 21 - "record"
Cohesion: 0.12
Nodes (26): CustomerWorkspace(), addParticipant(), load(), navigate(), notify(), orders(), register(), removeParticipant() (+18 more)

### Community 22 - "test_foundation.py"
Cohesion: 0.09
Nodes (14): JsonFormatter, SuppressRequestDetails, import_prod(), ProbeMutation, production_env(), test_csrf_applies_to_anonymous_cookie_mutations(), test_health_database_failure_is_not_success(), test_health_uses_postgresql_and_sends_browser_headers() (+6 more)

### Community 23 - "post_with_csrf"
Cohesion: 0.11
Nodes (31): Permission, test_cleaning_check_cutlery_filters_claim_resolution_and_history(), pin_client(), post_with_csrf(), test_company_and_sibling_unit_are_scoped_in_every_staff_method(), test_disable_and_pin_reset_immediately_revoke_old_sessions(), test_global_is_staff_does_not_create_tenant_membership(), test_idle_and_absolute_expiry() (+23 more)

### Community 24 - "allow_request"
Cohesion: 0.13
Nodes (16): allow_request(), RegisterView, signup_enabled(), authorize_intent(), callback_uri(), complete_link(), configured(), digest() (+8 more)

### Community 25 - "app/App.tsx"
Cohesion: 0.18
Nodes (18): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, StaffScreen, Status (+10 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.13
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "settlement.py"
Cohesion: 0.09
Nodes (31): invalidate_admissions(), change_point(), settle(), ExternalReceipt, Meta, Method, change_settlement(), _change_settlement() (+23 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (39): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+31 more)

### Community 29 - "PlatformScreen.tsx"
Cohesion: 0.22
Nodes (16): SecretInput(), Challenge, decodeChallenge(), MfaChallenge(), MfaSettings(), change(), replace(), decodePage() (+8 more)

### Community 30 - "catalog/views.py"
Cohesion: 0.04
Nodes (58): Option, Meta, OptionGroup, Meta, search_catalog(), AssociationIds, CategoryInput, Meta (+50 more)

### Community 31 - "webhooks.py"
Cohesion: 0.19
Nodes (17): resource(), recover_checkout(), CheckoutSession, Status, attach_card(), checkout_payments(), next_month(), persist_payment() (+9 more)

### Community 32 - "session_verified"
Cohesion: 0.14
Nodes (6): OwnerContextView, PlatformMfaSettingsView, session_verified(), StaffMfaSettingsView, IsPlatformOperator, PlatformAuthentication

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.20
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "operational.test.mjs"
Cohesion: 0.10
Nodes (22): ActionNotice, ActionPopup(), ConfirmDialog(), Feedback(), Modal(), PendingChanges(), ItemActions(), Participant (+14 more)

### Community 37 - "pytest"
Cohesion: 0.15
Nodes (16): SessionLifecycleEvent, Meta, test_images_are_reencoded_and_invalid_content_is_rejected(), test_lab_backup_never_overwrites_existing_archive(), test_lab_restore_rejects_non_disposable_or_nonlocal_configuration(), test_production_examples_preserve_transport_and_token_log_boundaries(), command(), open_session() (+8 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 39 - "uuid"
Cohesion: 0.11
Nodes (20): ServiceRequest, Kind, Meta, State, django_db_setup(), test_customer_confirmation_appears_in_staff_operation_over_http(), call(), test_order_policy_is_strong_scoped_bounded_and_audited() (+12 more)

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "StaffScreen.tsx"
Cohesion: 0.13
Nodes (33): AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector(), select(), MobileNavigation(), adminNavigation, attendantNavigation (+25 more)

### Community 44 - "test_local_environments.py"
Cohesion: 0.11
Nodes (5): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles(), test_seed_refuses_nonlocal_settings_before_database_or_credential_access()

### Community 46 - "video.py"
Cohesion: 0.12
Nodes (14): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader, validate_video(), box(), element() (+6 more)

### Community 47 - "OwnerScreen.tsx"
Cohesion: 0.21
Nodes (17): SelectField(), Terms(), destination(), form(), googleMessages, GoogleProfile, Membership, OwnerContact (+9 more)

### Community 48 - "qa_postgres.py"
Cohesion: 0.35
Nodes (13): check_identity(), environment(), main(), notify(), parameters(), prepare(), run(), save() (+5 more)

### Community 49 - "Authentication Schema Configuration"
Cohesion: 0.14
Nodes (5): IdentityConfig, DeviceCookieScheme, PlatformCookieScheme, StaffCookieScheme, OrganizationsConfig

### Community 50 - "Prompts finais"
Cohesion: 0.10
Nodes (20): D01 — D01-demo-burger, D02 — D02-demo-fries, D03 — D03-demo-soda, D04 — D04-demo-water, D05 — D05-demo-brownie, D06 — D06-demo-milkshake, D07 — D07-demo-chicken, D08 — D08-demo-salad (+12 more)

### Community 51 - "Refinamento da landing page TapServe — 13/11/2026"
Cohesion: 0.33
Nodes (6): Alterações implementadas, Animações e microinterações, Arquivos e finalidade, Estado da entrega, Pendências reais e limites, Refinamento da landing page TapServe — 13/11/2026

### Community 52 - "orders/views.py"
Cohesion: 0.07
Nodes (37): live_devices(), PublicView, ProductionItemOutput, Meta, work_items(), BatchOutput, Meta, ManualOrderInput (+29 more)

### Community 53 - "google_login.py"
Cohesion: 0.10
Nodes (11): ContactInput, CompleteInput, CredentialInput, google_config(), GoogleCallbackView, GoogleChallengeView, GoogleCredentialView, GoogleEndpoint (+3 more)

### Community 54 - "site/vite.config.js"
Cohesion: 0.12
Nodes (8): output, parent, report, root, { values }, root, server, types

### Community 55 - "test_update.py"
Cohesion: 0.07
Nodes (59): StaffIdentity, ItemCommand, ItemEditInput, StaffItemCancelInput, ItemStatusEvent, OrderItem, Fulfillment, Meta (+51 more)

### Community 56 - "google-identity.test.mjs"
Cohesion: 0.18
Nodes (3): hooks, hooks, hooks

### Community 58 - "site/vite.config.js"
Cohesion: 0.14
Nodes (4): googlePages, localReferrerPolicy, catalogue, root

### Community 59 - "demo.py"
Cohesion: 0.12
Nodes (28): admitted_device(), advance(), atomic_write(), browser_request(), credential_path(), credentials(), ensure(), identity() (+20 more)

### Community 60 - "form-changes.test.mjs"
Cohesion: 0.17
Nodes (8): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Input

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "OwnerContract.tsx"
Cohesion: 0.29
Nodes (10): monthlyQuote(), Contract(), changeStep(), checkout(), methods, Summary(), Field(), OwnerFrame() (+2 more)

### Community 63 - "ref_node_assert"
Cohesion: 0.13
Nodes (5): errors, output, pending, state, script

### Community 64 - "README.md"
Cohesion: 0.20
Nodes (6): Manifesto completo de assets V3, Assets e publicação, Demonstração fiel e isolada, Execução local, TapServe — site comercial, Verificação

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "pages.tsx"
Cohesion: 0.08
Nodes (52): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+44 more)

### Community 68 - "test_google_login.py"
Cohesion: 0.29
Nodes (19): GoogleCredentialChallenge, GoogleIdentity, OwnerRegistration, Meta, gis_start(), gis_submit(), post(), start() (+11 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.25
Nodes (8): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída

### Community 93 - "GoogleLink.tsx"
Cohesion: 0.21
Nodes (15): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+7 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "re"
Cohesion: 0.21
Nodes (3): Migration, number_existing_tables(), validate_traceability()

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "time"
Cohesion: 0.23
Nodes (3): resolve_staff(), test_committed_order_notifies_two_independent_native_asgi_processes(), scenario()

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "identity"
Cohesion: 0.29
Nodes (6): Arquivos e estado da homologação, Configuração do Sandbox, Contrato HTTP, Roteiro de aceite no Sandbox, TapServe self-service e billing, Verificações executadas

### Community 103 - "billing/views.py"
Cohesion: 0.08
Nodes (38): CompanyInput, onboarding_data(), validated(), checkout_available(), pix_offer_enabled(), plan_price(), reserve_attempt(), company_has_financial_access() (+30 more)

### Community 104 - "AuditEvent"
Cohesion: 0.08
Nodes (30): _decide_admission(), create_point(), reclaim_idle_devices(), AuditEvent, Meta, require_permission(), rate_limit(), set_policy() (+22 more)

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

### Community 113 - "api.py"
Cohesion: 0.10
Nodes (8): CatalogSchema, CsrfSerializer, CsrfView, HealthSerializer, HealthView, not_found(), page_serializer(), server_error()

### Community 114 - "customer"
Cohesion: 0.06
Nodes (46): connected_devices(), DomainEvent, Meta, RealtimeLease, Meta, Audience, connection_parameters(), listen() (+38 more)

### Community 115 - "Matriz de páginas e experiência"
Cohesion: 0.50
Nodes (3): Conferência da fase 1, Matriz de páginas e experiência, Motion planejado

### Community 116 - "accounts.py"
Cohesion: 0.07
Nodes (41): AccountEmailView, AccountTokenView, CompanyOnboardingView, configure_initial_points(), EmailInput, LoginInput, memberships(), owner_session() (+33 more)

### Community 120 - "CustomerWorkspace.tsx"
Cohesion: 0.06
Nodes (96): Origem e fidelidade das interfaces, Validações e evidências, FulfillmentSelector(), Button(), CustomerHeader(), EmptyState(), Icon(), ParticipantChip() (+88 more)

### Community 122 - "Cadastro e contratação do TapServe"
Cohesion: 0.25
Nodes (7): Arquivos principais, Ativar Continuar com Google, Cadastro e contratação do TapServe, Referências, Teclado virtual e contratação, Validação, Validação do Google Identity Services

### Community 124 - "bootstrap.py"
Cohesion: 0.33
Nodes (3): configure_local_tokens(), main(), main()

### Community 125 - "RequestOutput"
Cohesion: 0.13
Nodes (14): call(), change_request(), create_request(), PublicRequestCancelView, PublicRequestReceiptView, PublicRequestsView, RequestCommand, RequestInput (+6 more)

### Community 126 - "Entrega do site TapServe V3"
Cohesion: 0.25
Nodes (8): Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original, Jurídico e comercial, Motion e interação, Páginas, Testes e execução local

### Community 127 - ".has_permission"
Cohesion: 0.18
Nodes (4): CanManagePoints, CanManageMenu, CanCreateManualOrder, CanViewOperation

### Community 128 - "asaas.py"
Cohesion: 0.15
Nodes (14): api(), AsaasRejected, AsaasUnavailable, hosted_checkout(), hosted_document(), json_body(), money(), NoRedirects (+6 more)

### Community 130 - "QA técnico — 13/11/2026"
Cohesion: 0.18
Nodes (7): O que o proprietário precisa confirmar antes do lançamento, Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados

### Community 131 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 132 - "owner-redesign.test.mjs"
Cohesion: 0.20
Nodes (14): phoneDisplay(), phoneValue(), validPhone(), planRequired, required, taxInvalid, termsRequired, focusObscured() (+6 more)

### Community 133 - "ui-regressions.mjs"
Cohesion: 0.18
Nodes (7): call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 134 - "browser.mjs"
Cohesion: 0.25
Nodes (8): auditInteractions(), auditPages(), evidence, headers, output, rpc(), run(), auditMediaAndLoader()

### Community 136 - "identity/models.py"
Cohesion: 0.07
Nodes (33): PlatformReplayView, PlatformTestView, Command, Command, configure_unit(), PlatformAuditEvent, PlatformOperator, Role (+25 more)

### Community 139 - "token"
Cohesion: 0.22
Nodes (10): b64(), google(), provider(), number(), token(), rotated(), api(), upload() (+2 more)

### Community 144 - "managed"
Cohesion: 0.50
Nodes (3): managed(), sandbox(), deliver()

### Community 146 - "frontend/tests/contrast.test.mjs"
Cohesion: 0.67
Nodes (3): contrast(), css, luminance()

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies`, `Staff-declared external receipt and reversal` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1026 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Arquivos e estado da homologação` connect `identity` to `ServicePoint`, `demo.py`, `record`?**
  _High betweenness centrality (0.295) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `orders()` connect `record` to `request`, `Operation.tsx`, `identity`?**
  _High betweenness centrality (0.294) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `AuditEvent` (e.g. with `_decide_admission()` and `NfcAuthorizeView`) actually correct?**
  _`AuditEvent` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `os` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._