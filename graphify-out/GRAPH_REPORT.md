# Graph Report - homologacao-grupo-1-93dd9b6cf2294eeb8bbc5c0c382c25c0  (2026-12-09)

## Corpus Check
- 457 files · ~283,468 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .css 13, .example 8, (none) 4)

## Summary
- 4009 nodes · 14265 edges · 175 communities (126 shown, 49 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1222 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `24736e74`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Checklist por cena (29 itens)
- shipping.py
- randomUUID
- CatalogManagement.tsx
- post_with_csrf
- ErrorState
- record
- app/App.tsx
- orders/views.py
- identity/models.py
- SubscriptionStatus.tsx
- interventions.py
- test_google_login.py
- commerce/platform.py
- StaffScreen.tsx
- env
- request
- commerce/services.py
- access/services.py
- identity/views.py
- Project Operations Documentation
- test_commerce.py
- Icon
- settlement.py
- django_db
- OwnerScreen.tsx
- Build and Secret Validation
- demo.py
- site/package.json
- ESTADO_DO_PROJETO.md
- uuid
- qa_node_probe.mjs
- entitlements.py
- TapServe — Asset Sheet completo V3
- local_env.py
- 4. Sitemap e especificação de TODAS as páginas
- test_mfa.py
- os
- compilerOptions
- api.py
- Frontend Build Dependencies
- TypeScript Compiler Options
- 4. Páginas internas — roteiro completo
- GoogleLink.tsx
- PlatformCommerce.tsx
- google_login.py
- video_metadata.py
- SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE
- qa_postgres.py
- Authentication Schema Configuration
- Prompts finais
- site/src/main.tsx
- Product
- Entrega do site TapServe V3
- billing/views.py
- customer-refinement.mjs
- Conflict
- Integrações comerciais do TapServe
- ProbeClient
- shifts.py
- Anexo de tratamento de dados pessoais — minuta
- PlatformPointManagement.tsx
- mfa.py
- StrictSerializer
- TapServe Wordmark Design
- French Fries Demo Image
- documents.tsx
- browser.mjs
- 13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais
- Cheeseburger Demo Image
- Citrus Drink Demo Image
- Contactless Brand Icon
- TapServe — Arquitetura do Site Institucional e Comercial
- Refinamento final da landing page TapServe — 13/11/2026
- realtime.py
- 5. Inventário fechado de produção visual (59 entregáveis planejados)
- Política de Privacidade — minuta de trabalho
- pytest
- tsconfig.ui-tests.json
- Instrumento de assinatura TapServe — minuta separada
- subprocess
- 11. Entregas em ordem de execução
- identity/services.py
- ref_react
- pages.tsx
- 1. Identidade, layout e fotografia
- 8. Comportamento responsivo
- Termos de Uso do site institucional — minuta
- 2. Navegação pública (sitemap)
- Auditoria jurídica e de dados — TapServe
- Cancelamento e reembolso — minuta
- Execução do site TapServe V3
- Unit
- TapServe · Correções do Grupo 1
- owner-redesign.test.mjs
- Matriz de páginas e experiência
- test_foundation.py
- ActivationDetailsInput
- config/urls.py
- audience
- local-env.test.mjs
- RealtimeConnection
- BLOQUEIOS_EXTERNOS.md
- AuditEvent
- AdminBilling.tsx
- catalog/views.py
- identity/platform.py
- test_local_environments.py
- Implantação e recuperação do TapServe
- re
- time
- Separate DEV and persistent QA environments
- test_client_experience_update.py
- Socket
- test_saas_billing.py
- form-changes.test.mjs
- activation.py
- ui-regressions.mjs
- .post
- test_distributed_realtime.py
- .post
- group1-acceptance.yml
- DeviceAuthentication
- recovery_bundle.py
- ref_node_assert
- workspace_media
- production.py
- test_api_404_is_json_without_masking_auth_or_valid_endpoints
- env
- acceptance
- ServiceSession
- steps
- with
- QA técnico — 13/11/2026
- env
- google
- Command

## God Nodes (most connected - your core abstractions)
1. `request()` - 137 edges
2. `post_with_csrf()` - 137 edges
3. `Conflict` - 120 edges
4. `owner_client()` - 108 edges
5. `StrictSerializer` - 106 edges
6. `customer()` - 101 edges
7. `AuditEvent` - 98 edges
8. `record()` - 95 edges
9. `ServicePoint` - 92 edges
10. `CookieMutationAPIView` - 90 edges

## Surprising Connections (you probably didn't know these)
- `Funcionalidades e alegações comerciais` --references--> `Company`  [INFERRED]
  docs/site/LEGAL_AUDIT.md → backend/apps/organizations/models.py
- `9. Asaas — cobrança física, assinatura futura e eventos` --references--> `subscription()`  [INFERRED]
  TAPSERVE_SUPERPROMPT_CODEX_2026-11-23.md → backend/tests/test_saas_billing.py
- `Diagnóstico da operação existente` --references--> `IsOperationalStaff`  [INFERRED]
  docs/RELEASE/AUDITORIA_TECNICA.md → backend/apps/identity/permissions.py
- `Demonstração fiel e isolada` --references--> `ProductImage()`  [INFERRED]
  site/README.md → frontend/src/components/Interface.tsx
- `Variáveis de ambiente` --references--> `test_live_sandbox_pix_checkout()`  [EXTRACTED]
  docs/INTEGRACOES_TAPSERVE.md → backend/tests/test_saas_billing.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DEV QA logical environment isolation** — docs_ambientes_locais_dev, docs_ambientes_locais_qa, docs_ambientes_locais_destination_guard, docs_ambientes_locais_session_isolation [EXTRACTED 1.00]
- **Safe additive seed preservation** — docs_seeds_dev_qa_environment_seed, docs_seeds_dev_qa_idempotent_preservation, docs_seeds_dev_qa_seed_manifest, docs_seeds_dev_qa_credential_vault [EXTRACTED 1.00]
- **Tenant-scoped restaurant service** — readme_tapserve, readme_customer_access, readme_staff_roles, readme_tenant_isolation [EXTRACTED 1.00]

## Communities (175 total, 49 thin omitted)

### Community 0 - "Checklist por cena (29 itens)"
Cohesion: 0.06
Nodes (34): Checklist por cena (29 itens), D01 — Hambúrguer (P0), D02 — Batata frita (P0), D03 — Refrigerante (P0), D04 — Água (P0), D05 — Brownie (P0), D06 — Milk-shake (P0), D07 — Sanduíche de frango (P0) (+26 more)

### Community 1 - "shipping.py"
Cohesion: 0.08
Nodes (22): NoRedirects, attempt(), run(), FreightQuote, ShippingConnection, expire_codes(), access_token(), api() (+14 more)

### Community 2 - "randomUUID"
Cohesion: 0.13
Nodes (26): afterFailedSubmission(), decodeCart(), emptyCart(), orderPayload(), update(), CustomerWorkspace(), addParticipant(), load() (+18 more)

### Community 3 - "CatalogManagement.tsx"
Cohesion: 0.07
Nodes (65): normalizeSearch(), SearchCombobox(), submit(), SearchSuggestion, SuccessContext, Toast(), ToastProvider(), Photo (+57 more)

### Community 4 - "post_with_csrf"
Cohesion: 0.08
Nodes (85): ItemStatusEvent, OrderItem, Fulfillment, Meta, State, ProductionAssignment, Meta, StatusInput (+77 more)

### Community 5 - "ErrorState"
Cohesion: 0.07
Nodes (57): ErrorState(), LoadingSkeleton(), useSuccessToast(), decodeBatches(), DeliveryAction(), ItemContent(), Operation(), OperationalPoint (+49 more)

### Community 6 - "record"
Cohesion: 0.07
Nodes (46): CustomerScreen(), submit(), decodeSession(), decodeSessionValue(), Entity, decodeOperation(), decodeTables(), Action (+38 more)

### Community 7 - "app/App.tsx"
Cohesion: 0.08
Nodes (23): App(), CustomerScreen, HealthScreen(), OwnerScreen, PlatformScreen, PublicLegalPage, SessionReceipt, StaffScreen (+15 more)

### Community 8 - "orders/views.py"
Cohesion: 0.06
Nodes (38): live_devices(), PublicView, search_catalog(), CatalogListQuery, IdempotencyRecord, Meta, BatchOutput, Meta (+30 more)

### Community 9 - "identity/models.py"
Cohesion: 0.10
Nodes (24): development_origin(), plate_data(), PlateInput, create_points(), PlatformPlateList, PlatformPointAccess, PlatformPointBatch, PlatformPointDetail (+16 more)

### Community 10 - "SubscriptionStatus.tsx"
Cohesion: 0.14
Nodes (27): AdminBilling(), load(), save(), billingApi, dateLabel(), money(), Onboarding, Page (+19 more)

### Community 11 - "interventions.py"
Cohesion: 0.06
Nodes (59): configure_identifier(), device_is_current(), revoke_point_credentials(), can_continue_operation(), can_start_operation(), lock_managed_company(), require_operation(), call() (+51 more)

### Community 12 - "test_google_login.py"
Cohesion: 0.21
Nodes (20): b64(), gis_start(), gis_submit(), post(), start(), test_existing_email_is_linked_only_after_password_authentication(), test_gis_activation_creates_owner_only_after_valid_invitation(), test_gis_concurrent_completion_creates_one_owner() (+12 more)

### Community 13 - "commerce/platform.py"
Cohesion: 0.07
Nodes (43): audit_plate(), change_binding(), change_plate(), record_reading(), PlatformPlanApplyView, PlatformReplayView, CommerceEvent, Contract (+35 more)

### Community 14 - "StaffScreen.tsx"
Cohesion: 0.12
Nodes (35): AccountMenu(), AdminLayout(), AttendantLayout(), UnitSelector(), select(), MobileNavigation(), adminNavigation, attendantNavigation (+27 more)

### Community 15 - "env"
Cohesion: 0.05
Nodes (44): concurrency, cancel-in-progress, group, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT (+36 more)

### Community 16 - "request"
Cohesion: 0.13
Nodes (28): SecretInput(), reconcile(), Challenge, decodeChallenge(), MfaChallenge(), submit(), MfaSettings(), change() (+20 more)

### Community 17 - "commerce/services.py"
Cohesion: 0.08
Nodes (51): api(), AsaasRejected, AsaasUnavailable, configured(), json_body(), money(), checkout_available(), create_checkout() (+43 more)

### Community 18 - "access/services.py"
Cohesion: 0.07
Nodes (57): admission_data(), decide_admission(), _decide_admission(), DeviceAccess, Meta, DeviceAdmission, Meta, ServicePoint (+49 more)

### Community 19 - "identity/views.py"
Cohesion: 0.12
Nodes (25): Staff, Meta, CanManageStaff, ContextOutput, ListQuery, PasswordLoginInput, PinLoginInput, RoleOutput (+17 more)

### Community 20 - "Project Operations Documentation"
Cohesion: 0.16
Nodes (16): Channels 4.3.2 Daphne 4.2.3 asgiref 3.12.1, Pinned Python runtime dependencies, Argon2 25.1.0 cryptography 50.0.2, Pytest Ruff Mypy pip-audit Bandit dependencies, Real device approval and expiring customer admission, Portuguese TapServe responsive React entry shell, TapServe SVG favicon, Python 3.12 Django 5.2 REST backend (+8 more)

### Community 21 - "test_commerce.py"
Cohesion: 0.09
Nodes (36): next_month(), CommercialSettings, Meta, PhysicalOrder, Channel, Shipment, Meta, UnitActivation (+28 more)

### Community 22 - "Icon"
Cohesion: 0.07
Nodes (82): Origem e fidelidade das interfaces, FulfillmentBadge(), FulfillmentSelector(), Button(), CustomerHeader(), EmptyState(), Icon(), ParticipantChip() (+74 more)

### Community 23 - "settlement.py"
Cohesion: 0.07
Nodes (42): invalidate_admissions(), CanConcludeOperation, IsAuthenticatedStaff, IsOperationalStaff, settle(), ExternalReceipt, Meta, Method (+34 more)

### Community 24 - "django_db"
Cohesion: 0.02
Nodes (63): Migration, Migration, Migration, Migration, Migration, revoke_legacy_access(), Migration, Migration (+55 more)

### Community 25 - "OwnerScreen.tsx"
Cohesion: 0.13
Nodes (27): GoogleConfig, phoneDisplay(), phoneValue(), validPhone(), contractSteps, OwnerFrame(), SelectField(), Terms() (+19 more)

### Community 26 - "Build and Secret Validation"
Cohesion: 0.14
Nodes (9): findings(), main(), EntryAssets, inspect_bundle(), main(), reference_file(), self_check(), smoke() (+1 more)

### Community 27 - "demo.py"
Cohesion: 0.14
Nodes (21): Command, configure_platform(), PlatformOperator, advance(), ensure(), identity(), load_manifest(), make_catalog() (+13 more)

### Community 28 - "site/package.json"
Cohesion: 0.06
Nodes (40): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+32 more)

### Community 29 - "ESTADO_DO_PROJETO.md"
Cohesion: 0.12
Nodes (13): Atualização do self-service para o piloto, Auditoria técnica do MVP, Diagnóstico da operação existente, Entregas desta execução, Escopo alterado nesta etapa, Estado do TapServe para piloto, Pendências para o restaurante, Registro da avaliação anterior por critério (+5 more)

### Community 30 - "uuid"
Cohesion: 0.11
Nodes (33): test_group1_backup_restores_database_media_and_ciphertext(), activation_mode(), create(), new_company(), patch(), plate(), route(), scanner() (+25 more)

### Community 31 - "qa_node_probe.mjs"
Cohesion: 0.09
Nodes (11): output, parent, report, root, { values }, port, root, server (+3 more)

### Community 32 - "entitlements.py"
Cohesion: 0.10
Nodes (16): can_continue_after_suspension(), commercial_operation_allowed(), company_has_financial_access(), require_capacity(), subscription_allows_access(), compromised_payment(), checklist(), OnboardingCompleteView (+8 more)

### Community 33 - "TapServe — Asset Sheet completo V3"
Cohesion: 0.10
Nodes (19): 0. Prioridade real: o que VOCÊ precisa disponibilizar primeiro, 1. Regras de produção, 2. Lista detalhada — os 70 materiais, 3. Detalhamento especial da animação NFC (HOME e COMO FUNCIONA), 4. Demonstração interativa do pedido (`/demonstracao`), 5. Outros arquivos e informações que NÃO são imagens, 6. Estrutura sugerida para disponibilizar ao Codex, 7. Ordem de produção (para economizar trabalho) (+11 more)

### Community 34 - "local_env.py"
Cohesion: 0.18
Nodes (13): check_database(), clean_environment(), create_test_database(), initialize(), load(), main(), parameters(), read_env() (+5 more)

### Community 35 - "4. Sitemap e especificação de TODAS as páginas"
Cohesion: 0.07
Nodes (28): 0. Hierarquia das fontes, escopo e restrições, 1. Objetivo e conceito criativo, 2. Plano de execução contínua (faça tudo em sequência), 3. Padrão de assets e uso da plaquinha fornecida, 4.0 Navegação e componentes globais, 4.10 `/duvidas`, 4.11 `/sobre`, 4.12 `/privacidade` (+20 more)

### Community 36 - "test_mfa.py"
Cohesion: 0.13
Nodes (22): totp(), credential_path(), seed_environment(), validate_destination(), Command, order(), complete_mfa(), expect() (+14 more)

### Community 37 - "os"
Cohesion: 0.14
Nodes (4): inspect_token_and_pipe(), handle_security(), sddl(), probe()

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+13 more)

### Community 39 - "api.py"
Cohesion: 0.10
Nodes (8): CatalogSchema, CsrfSerializer, CsrfView, HealthSerializer, HealthView, not_found(), page_serializer(), server_error()

### Community 40 - "Frontend Build Dependencies"
Cohesion: 0.06
Nodes (38): dependencies, react@19.3.0, react-dom@19.3.0, devDependencies, eslint@10.11.0, playwright@1.62.1, @types/react@19.3.0, @types/react-dom@19.3.0 (+30 more)

### Community 41 - "TypeScript Compiler Options"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, exactOptionalPropertyTypes, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 42 - "4. Páginas internas — roteiro completo"
Cohesion: 0.11
Nodes (18): 4. Páginas internas — roteiro completo, P01 — Como funciona (`/como-funciona`), P02 — Funcionalidades (`/funcionalidades`), P03 — NFC e QR Code (`/nfc-e-qr-code`), P04 — Para quem é (`/para-quem`) [P1], P05 — Planos (`/planos`), P06 — Demonstração (`/demonstracao`), P07 — Contato (`/contato`) (+10 more)

### Community 43 - "GoogleLink.tsx"
Cohesion: 0.20
Nodes (16): GoogleButton(), fail(), initialize(), render(), Props, destinations, GoogleChallenge, GoogleSdk (+8 more)

### Community 44 - "PlatformCommerce.tsx"
Cohesion: 0.08
Nodes (34): PrimaryAction(), addressFields, AddressFields(), cardFields, Commerce, Contract, financialLabels, newSelection() (+26 more)

### Community 45 - "google_login.py"
Cohesion: 0.10
Nodes (25): allow_request(), authorize_intent(), callback_uri(), complete_link(), configured(), CredentialInput, digest(), finish_identity() (+17 more)

### Community 46 - "video_metadata.py"
Cohesion: 0.27
Nodes (5): inspect_mp4(), visit(), inspect_video(), inspect_webm(), MediaReader

### Community 47 - "SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE"
Cohesion: 0.10
Nodes (19): 0. Instrução decisiva: integrações completas agora; credenciais depois, 10. Melhor Envio — integração completa preparada para preencher chaves depois, 11. Entrega física, entrega presencial e exceções, 12. Cancelamento, devolução, reembolso e garantia, 13. UI/UX, design e acesso, 15. Testes completos, cenários obrigatórios e migrações, 16. Ordem de execução e definição de pronto, 17. Entrega obrigatória do Codex ao finalizar (+11 more)

### Community 48 - "qa_postgres.py"
Cohesion: 0.38
Nodes (13): check_identity(), environment(), main(), notify(), parameters(), prepare(), run(), save() (+5 more)

### Community 49 - "Authentication Schema Configuration"
Cohesion: 0.14
Nodes (5): IdentityConfig, DeviceCookieScheme, PlatformCookieScheme, StaffCookieScheme, OrganizationsConfig

### Community 50 - "Prompts finais"
Cohesion: 0.10
Nodes (20): D01 — D01-demo-burger, D02 — D02-demo-fries, D03 — D03-demo-soda, D04 — D04-demo-water, D05 — D05-demo-brownie, D06 — D06-demo-milkshake, D07 — D07-demo-chicken, D08 — D08-demo-salad (+12 more)

### Community 51 - "site/src/main.tsx"
Cohesion: 0.18
Nodes (8): notFoundRoute, routes, root, route, render(), port, results, root

### Community 53 - "Product"
Cohesion: 0.09
Nodes (24): Category, Meta, Menu, Product, Meta, ProductionSector, Meta, summary() (+16 more)

### Community 54 - "Entrega do site TapServe V3"
Cohesion: 0.12
Nodes (12): Manifesto completo de assets V3, Direção e revisão, Prompts e produção de imagens — TapServe V3, O que o proprietário precisa confirmar antes do lançamento, Antes do lançamento, Demo e canais, Entrega do site TapServe V3, Imagens e arte original (+4 more)

### Community 55 - "billing/views.py"
Cohesion: 0.07
Nodes (46): AccountEmailView, AccountTokenView, ActivationCompanyInput, CompanyInput, CompanyOnboardingView, configure_initial_points(), memberships(), onboarding_data() (+38 more)

### Community 56 - "customer-refinement.mjs"
Cohesion: 0.13
Nodes (14): batches, calls, id, itemId, itemWrites, orderItem, output, person (+6 more)

### Community 57 - "Conflict"
Cohesion: 0.08
Nodes (33): validated(), validated_password(), BillingOwnerView, CancelView, PlanChangeView, PlatformPlanChangeView, PlatformTestView, UnitsView (+25 more)

### Community 58 - "Integrações comerciais do TapServe"
Cohesion: 0.20
Nodes (10): Ambientes e rotas, Configuração no Asaas, Configuração no Melhor Envio, Configuração operacional em /platform, Integrações comerciais do TapServe, Inventário de arquivos desta entrega, Limites operacionais a validar, Migração, reconciliação e homologação (+2 more)

### Community 60 - "shifts.py"
Cohesion: 0.14
Nodes (9): ServiceShift, Meta, PeriodInput, report_dates(), customer_ordering_open(), ServiceShiftView, shift_open(), shift_state() (+1 more)

### Community 61 - "Anexo de tratamento de dados pessoais — minuta"
Cohesion: 0.17
Nodes (11): 10. Responsabilidades, revisão e aceite, 1. Partes e papéis por finalidade, 2. Objeto, categorias e instruções, 3. Deveres do estabelecimento e do fornecedor, 4. Dados sensíveis e menores, 5. Segurança e evidências, 6. Suboperadores e transferências internacionais, 7. Direitos dos titulares e solicitações de autoridades (+3 more)

### Community 62 - "PlatformPointManagement.tsx"
Cohesion: 0.09
Nodes (36): lockTag(), nfcCapabilities(), nfcError(), NfcReader, Reading, readTag(), verifyTag(), Window (+28 more)

### Community 63 - "mfa.py"
Cohesion: 0.11
Nodes (16): Command, audit(), begin_challenge(), challenge_data(), change_credential(), finish_challenge(), MfaChallengeOutput, MfaChangeInput (+8 more)

### Community 64 - "StrictSerializer"
Cohesion: 0.07
Nodes (30): AdmissionDecision, AdmissionOutput, Meta, AdmissionQuery, NfcActionInput, TokenInput, CheckoutInput, OnboardingUpdateInput (+22 more)

### Community 65 - "TapServe Wordmark Design"
Cohesion: 0.50
Nodes (4): Bold black TapServe lettering, Contactless card symbol, TapServe brand, TapServe wordmark

### Community 66 - "French Fries Demo Image"
Cohesion: 0.67
Nodes (3): French fries, Ketchup accompaniment, French fries photograph

### Community 67 - "documents.tsx"
Cohesion: 0.16
Nodes (12): contact, Document, legalDocuments, LegalKind, legalSources, legalVersion, privacy, Section (+4 more)

### Community 68 - "browser.mjs"
Cohesion: 0.21
Nodes (10): auditInteractions(), auditPages(), evidence, headers, local, output, port, rpc() (+2 more)

### Community 69 - "13. Conformidade jurídica e proteção de dados — instruções obrigatórias para criação das páginas legais"
Cohesion: 0.15
Nodes (13): 13.10 Regras estritas para Codex/IA elaborar textos jurídicos, 13.11 Checklist de bloqueio de publicação das páginas legais, 13.12 Referências oficiais para consulta e verificação na data da redação, 13.1 Normas e fontes que precisam ser conferidas na redação, 13.2 Levantamento obrigatório ANTES de redigir qualquer política ou termo, 13.3 Política de Privacidade (`/privacidade`) — tópicos mínimos, 13.4 Relação TapServe × estabelecimentos: papéis, contratos e instruções, 13.5 Termos de Uso do site (`/termos`) versus contrato de assinatura (+5 more)

### Community 91 - "TapServe — Arquitetura do Site Institucional e Comercial"
Cohesion: 0.18
Nodes (10): 0. Decisão central de produto e posicionamento, 10. Conteúdo e limites do que podemos afirmar, 12. Insumos necessários para produzir os materiais reais, 3. HOME (`/`) — roteiro de 13 seções, 6. Matriz de imagem por página, 7. Regras de animação e interação, 9. Arquitetura técnica sugerida, Cinco momentos especiais (+2 more)

### Community 92 - "Refinamento final da landing page TapServe — 13/11/2026"
Cohesion: 0.09
Nodes (19): Alterações implementadas, Auditoria visual e funcional concluída, Causas e correções das imagens, Limites e publicação, Principais arquivos modificados, Refinamento final da landing page TapServe — 13/11/2026, Status, Verificação já concluída (+11 more)

### Community 93 - "realtime.py"
Cohesion: 0.09
Nodes (31): DomainEvent, Meta, Audience, connection_parameters(), listen(), test_catalog_invalidation_is_point_scoped_and_rolled_back(), assert_no_refresh(), test_listener_failure_is_logged_closed_and_next_connection_resubscribes() (+23 more)

### Community 94 - "5. Inventário fechado de produção visual (59 entregáveis planejados)"
Cohesion: 0.29
Nodes (7): 5.1 Identidade — 6 arquivos, 5.2 Fotografia e produto físico — 18 originais, 5.3 Capturas reais de interface — 20 telas, 5.4 Composições publicitárias — 6 arquivos, 5.5 Animações/vídeos — 4 entregáveis (poster + vídeo comprimido), 5.6 Compartilhamento social — 5 arquivos, 5. Inventário fechado de produção visual (59 entregáveis planejados)

### Community 95 - "Política de Privacidade — minuta de trabalho"
Cohesion: 0.18
Nodes (10): 1. Quem trata os dados e o que este documento abrange, 2. Navegação e demonstração do site, 3. Contatos iniciados pelo visitante, 4. Dados na plataforma operacional, 5. Compartilhamento e transferências, 6. Conservação e eliminação, 7. Direitos e como encaminhar uma solicitação, 8. Segurança e incidentes (+2 more)

### Community 97 - "pytest"
Cohesion: 0.05
Nodes (40): admission_for(), connection(), Permission, Role, RateBucket, test_images_are_reencoded_and_invalid_content_is_rejected(), test_company_and_sibling_unit_are_scoped_in_every_staff_method(), test_database_blocks_cross_unit_roles_and_audit_mutation() (+32 more)

### Community 98 - "tsconfig.ui-tests.json"
Cohesion: 0.50
Nodes (3): extends, include, ./tsconfig.json

### Community 99 - "Instrumento de assinatura TapServe — minuta separada"
Cohesion: 0.20
Nodes (9): 1. Partes, representação e documentos, 2. Objeto e limites verificáveis, 3. Plano, capacidade e preço, 4. Ciclo, cobrança e alterações, 5. Implantação, responsabilidades e suporte, 6. Acesso, segurança e dados, 7. Suspensão, encerramento e saída, 8. Propriedade intelectual, responsabilidade e revisão (+1 more)

### Community 100 - "subprocess"
Cohesion: 0.17
Nodes (11): generate_certificate(), lab_executable(), loopback_port(), restart_postgres_container(), start_proxy(), database_arguments(), executable(), main() (+3 more)

### Community 101 - "11. Entregas em ordem de execução"
Cohesion: 0.40
Nodes (5): 11. Entregas em ordem de execução, Fase A — Base verdadeira, Fase B — Arte e layout, Fase C — Desenvolvimento comercial, Fase D — Qualidade e publicação

### Community 102 - "identity/services.py"
Cohesion: 0.09
Nodes (19): owner_session(), OwnerContextView, resolve_staff(), StaffIdentity, StaffSessionAuthentication, requires_mfa(), session_verified(), Role (+11 more)

### Community 103 - "ref_react"
Cohesion: 0.14
Nodes (22): ActionNotice, ActionPopup(), ConfirmDialog(), Feedback(), Modal(), PendingChanges(), Call, CallAction() (+14 more)

### Community 104 - "pages.tsx"
Cohesion: 0.12
Nodes (37): Validações e evidências, App(), Demo(), DesktopScreen(), journey, Journey(), NfcPlaque(), OperationFlow() (+29 more)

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

### Community 112 - "Unit"
Cohesion: 0.08
Nodes (13): Migration, Command, Command, configure_unit(), assign_responsible(), provision_first_unit(), initialize_roles(), Unit (+5 more)

### Community 113 - "TapServe · Correções do Grupo 1"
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

### Community 118 - "ActivationDetailsInput"
Cohesion: 0.17
Nodes (9): ActivationDetailsInput, ActivationRegisterInput, ContactInput, EmailInput, LoginInput, RegisterInput, ActivationCompleteInput, CompleteInput (+1 more)

### Community 119 - "config/urls.py"
Cohesion: 0.05
Nodes (61): AdmissionClaimView, AdmissionDecisionView, AdmissionPollView, NfcAuthorizeView, RevokePointDevicesView, StaffAdmissionsView, CreateInput, AccessInput (+53 more)

### Community 120 - "audience"
Cohesion: 0.29
Nodes (5): acquire(), audience(), DomainConsumer, renew(), socket_meta()

### Community 124 - "BLOQUEIOS_EXTERNOS.md"
Cohesion: 0.21
Nodes (6): Dependências de ambiente e do proprietário, Aceite do piloto assistido, Configuração por ambiente, Da versão local ao primeiro restaurante, Ordem da avaliação anterior, Ordem de execução do release

### Community 125 - "AuditEvent"
Cohesion: 0.19
Nodes (11): AuditEvent, Meta, image_file(), logo_media(), test_invalid_logo_keeps_existing_file_and_large_upload_has_bounded_request(), test_logo_database_failure_cleans_new_file_and_preserves_previous(), fail(), test_logo_permissions_csrf_and_unit_isolation() (+3 more)

### Community 126 - "AdminBilling.tsx"
Cohesion: 0.17
Nodes (14): subscriptionStatusPath, authorization, checks, notices, Billing, Checkout, Plan, PlanList (+6 more)

### Community 127 - "catalog/views.py"
Cohesion: 0.04
Nodes (81): PhotoMetadataInput, PhotoUploadInput, ProductPhotosView, ProductPhotoView, PublicProductPhotoView, Option, Meta, OptionGroup (+73 more)

### Community 128 - "identity/platform.py"
Cohesion: 0.10
Nodes (15): CompanyInput, CompanyOutput, Meta, IsPlatformOperator, PlatformAuthentication, PlatformCompanyView, PlatformIdentityOutput, PlatformLoginInput (+7 more)

### Community 130 - "test_local_environments.py"
Cohesion: 0.11
Nodes (4): launcher(), test_lan_launcher_preserves_both_origins_and_uses_first_for_qr(), test_lan_launcher_rejects_non_private_or_unspecified_advertised_addresses(), profiles()

### Community 131 - "Implantação e recuperação do TapServe"
Cohesion: 0.20
Nodes (10): Arquivos e decisões, Backup, restauração e rollback, Implantação e recuperação do TapServe, Logs, monitoramento e limites, Manutenção e retenção DATA-002, Publicação de release e migrações, Storage e segredos, TLS, proxy e origem do cliente (+2 more)

### Community 132 - "re"
Cohesion: 0.21
Nodes (3): Migration, number_existing_tables(), validate_traceability()

### Community 133 - "time"
Cohesion: 0.20
Nodes (12): decode64(), fetch_signing_keys(), GoogleProviderError, InvalidGoogleIdentity, jwks_ttl(), provider_json(), signing_key(), verify_token() (+4 more)

### Community 134 - "Separate DEV and persistent QA environments"
Cohesion: 0.22
Nodes (15): AI-generated burger fries lemonade menu photos, Validated WEBP product image API, Explicit environment and database destination validation, DEV tapserve_dev role tapserve_dev_user ports 8004 5177, Manifest-validated disposable PostgreSQL test laboratory, Separate DEV and persistent QA environments, QA tapserve_qa role tapserve_qa_user ports 8003 5176, Environment-specific cookies secrets and same-origin proxy (+7 more)

### Community 135 - "test_client_experience_update.py"
Cohesion: 0.07
Nodes (26): connected_devices(), validate_video(), RequestBoundaryMiddleware, box(), element(), mp4_metadata(), webm_metadata(), test_closed_session_authorizations_do_not_fill_the_next_service() (+18 more)

### Community 139 - "test_saas_billing.py"
Cohesion: 0.10
Nodes (58): resource(), webhook_configured(), cancel_provider(), expire_canceled_periods(), queue_notifications(), recover_checkout(), BillingCustomer, Payment (+50 more)

### Community 140 - "form-changes.test.mjs"
Cohesion: 0.11
Nodes (9): callMessages, orderMessages, formSnapshot(), savePendingForms(), usePendingChanges(), saveAndLeave(), scan(), Form (+1 more)

### Community 141 - "activation.py"
Cohesion: 0.23
Nodes (8): ActivationCodesView, ActivationCodeView, code_data(), GenerateInput, ListInput, RevokeActivationCodeView, state_filters(), lock_platform_admin()

### Community 142 - "ui-regressions.mjs"
Cohesion: 0.17
Nodes (8): key(), call, cancellations, concurrentPolicy, errors, launchers, policy, writes

### Community 143 - ".post"
Cohesion: 0.27
Nodes (6): activate_owner(), create_registration(), sign_in_owner(), signup_enabled(), lock_available_code(), recent()

### Community 144 - "test_distributed_realtime.py"
Cohesion: 0.15
Nodes (9): wait_for_port(), test_committed_order_notifies_two_independent_native_asgi_processes(), listener_pids_on_event_database(), native_http(), replace_stopped_worker(), scenario(), start_worker(), stop_worker() (+1 more)

### Community 145 - ".post"
Cohesion: 0.22
Nodes (8): hosted_checkout(), checkout_data(), CheckoutsView, payment_data(), PaymentsView, plan_data(), row_data(), subscription_data()

### Community 146 - "group1-acceptance.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, jobs, name, on, push, permissions (+2 more)

### Community 148 - "recovery_bundle.py"
Cohesion: 0.47
Nodes (7): backup(), checksum(), main(), media_members(), restore_media(), retention_candidates(), verify()

### Community 149 - "ref_node_assert"
Cohesion: 0.07
Nodes (13): appRoute(), customerRoute(), contrast(), css, luminance(), hooks, hooks, hooks (+5 more)

### Community 155 - "production.py"
Cohesion: 0.11
Nodes (12): SectorOutput, Meta, assigned_sectors(), ProductionItemOutput, Meta, ProductionQuery, SectorAssignmentOutput, work_items() (+4 more)

### Community 158 - "env"
Cohesion: 0.28
Nodes (9): env, DJANGO_SETTINGS_MODULE, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_USER, PYTHONDONTWRITEBYTECODE, TAPSERVE_LOAD_ENV (+1 more)

### Community 159 - "acceptance"
Cohesion: 0.22
Nodes (9): if, runs-on, services, timeout-minutes, acceptance, image, options, ports (+1 more)

### Community 163 - "ServiceSession"
Cohesion: 0.08
Nodes (21): Command, OrderBatch, Channel, Meta, ServiceSession, Meta, State, SessionParticipant (+13 more)

### Community 164 - "steps"
Cohesion: 0.25
Nodes (8): steps, id, if, name, run, shell, uses, working-directory

### Community 165 - "with"
Cohesion: 0.29
Nodes (7): with, if-no-files-found, name, path, persist-credentials, python-version, retention-days

### Community 166 - "QA técnico — 13/11/2026"
Cohesion: 0.33
Nodes (6): Acessibilidade e performance, Navegador e inspeção visual: PENDENTES, O que os testes da demo provaram, QA técnico — 13/11/2026, Reprodução, Resultados observados

### Community 167 - "env"
Cohesion: 0.33
Nodes (6): LAB_POSTGRES_PORT, TAPSERVE_CI_POSTGRES_CONTAINER, TAPSERVE_GROUP1_RESTORE, TAPSERVE_RESTORE_REVISION, TAPSERVE_RESTORE_WORKDIR, env

### Community 168 - "google"
Cohesion: 0.40
Nodes (4): google(), provider(), number(), rotated()

## Knowledge Gaps
- **19 isolated node(s):** `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2`, `Pytest Ruff Mypy pip-audit Bandit dependencies`, `Staff-declared external receipt and reversal` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1282 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Company` connect `Conflict` to `entitlements.py`, `identity/platform.py`, `identity/models.py`, `test_saas_billing.py`, `commerce/platform.py`, `Auditoria jurídica e de dados — TapServe`, `Unit`, `commerce/services.py`, `access/services.py`, `Product`, `test_commerce.py`, `billing/views.py`, `demo.py`, `uuid`?**
  _High betweenness centrality (0.295) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `post_with_csrf()` (e.g. with `scenario()` and `scenario()`) actually correct?**
  _`post_with_csrf()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `./tsconfig.json`, `Validated WEBP product image API`, `Argon2 25.1.0 cryptography 50.0.2` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Checklist por cena (29 itens)` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Funcionalidades e alegações comerciais` connect `Auditoria jurídica e de dados — TapServe` to `Conflict`?**
  _High betweenness centrality (0.292) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `Conflict` (e.g. with `AdmissionClaimView` and `_decide_admission()`) actually correct?**
  _`Conflict` has 43 INFERRED edges - model-reasoned connections that need verification._
- **Should `shipping.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07897793263646923 - nodes in this community are weakly interconnected._