# Integrações comerciais do TapServe

## Ambientes e rotas

Use uma origem HTTPS por implantação, registrada em `PUBLIC_APP_ORIGIN`, que sirva o frontend e encaminhe `/api/v1/` ao Django. As rotas abaixo são relativas àquela origem. O repositório não define um domínio público para esta implantação. DEV usa API 8004 e Vite 5177. QA usa API 8003 e Vite 5176. O OAuth Melhor Envio e a autorização de cartão exigem HTTPS, inclusive na homologação.

Os perfis locais isolados do launcher usam HTTP em loopback. Para homologar os provedores, use uma implantação Sandbox separada com ingress HTTPS, o módulo `config.settings.base`, `TAPSERVE_ENV` local ausente e banco exclusivo de QA. Encaminhe frontend e API pela mesma origem. Confira que o Django reconhece a conexão como HTTPS e que ingress, APM e proxies excluem valores de callback OAuth, capacidades NFC e corpos de cartão dos logs.

| Quem chama | Método e rota | Finalidade |
| --- | --- | --- |
| Asaas | POST `/api/v1/billing/webhooks/asaas/` | Inbox de cobranças, checkout, assinaturas e Pix Automático. Header `asaas-access-token`. |
| Melhor Envio | GET `/api/v1/platform/commerce/melhor-envio/callback/` | Callback OAuth público, exige a sessão autenticada do operador que iniciou a autorização. |
| Melhor Envio | POST `/api/v1/commerce/webhooks/melhor-envio/` | Inbox HMAC-SHA256 em Base64 do corpo bruto, usando o Client Secret do aplicativo e o header `X-ME-Signature`. |
| Asaas Checkout | Navegação para `/assinatura/status` | Retorno de sucesso, cancelamento e expiração configurado no pedido de checkout. |
| Google | GET `/api/v1/auth/google/callback/` | Callback do login redirecionado existente. O GIS usa a origem JavaScript autorizada. |
| Cliente | `/cadastro`, `/onboarding`, `/contratar`, `/assinatura/status`, `/admin/assinatura` | Contratação, pagamentos, rastreio, comprovantes operacionais e atendimento. |
| Cliente | GET/POST `/api/v1/commerce/orders/` | Estado da contratação e criação idempotente de pedido. |
| Cliente | POST `/api/v1/commerce/units/`, `/api/v1/commerce/quotes/`, `/api/v1/commerce/representative/reserve/` | Unidades pré-contrato, cotações e reserva de código. |
| Cliente | GET/POST `/api/v1/commerce/orders/<uuid>/payment/` | Pix do pedido e atualização de pagamento. |
| Cliente | POST `/api/v1/commerce/shipments/<uuid>/`, `/api/v1/commerce/contract/card/`, `/api/v1/commerce/contract/action/` | Aceite da remessa, atendimento e autorização recorrente. |
| Operador | `/platform#commerce` e `/api/v1/platform/commerce/` | `settings/`, `operators/`, `codes/`, `orders/`, `tags/`, `shipments/<uuid>/`, `cases/`, `pending/`, `audit/` e `melhor-envio/start/`. A API aplica escopo do papel em cada operação. |
| Administrador | POST `/api/v1/platform/billing/changes/<id>/apply/` | Aprovação de alteração de plano ou blocos para a próxima cobrança ainda não gerada. |
| Consumidor | `/a/<token>` | URL NDEF opaca. Unidade inativa, tag revogada ou contrato bloqueado não produzem acesso ao cardápio. |

## Variáveis de ambiente

| Variável exata | Finalidade e origem | Ambiente, obrigatoriedade e efeito se ausente | Como testar |
| --- | --- | --- | --- |
| `TAPSERVE_PHYSICAL_CHECKOUT_ENABLED` | Ativa o novo checkout. Exemplo seguro `false`. | DEV/QA/prod, opcional. Desabilitada mantém o acesso aos fluxos existentes e o painel operacional. | Ativar em QA e conferir os três planos em `/contratar`. |
| `TAPSERVE_DIGITAL_PILOT_ENABLED` | Adiciona contratação para a primeira unidade por QR Code e Pix mensal, com os planos comerciais existentes. | Padrão `false`. Restringir a ambiente isolado com Asaas Sandbox. O perfil de produção recusa `true`. | Registrar conta nova, confirmar e-mail, contratar, configurar cardápio e QR, publicar e esperar a criação da recorrência pelo worker. |
| `SAAS_SELF_SERVICE_ENABLED`, `SAAS_TERMS_VERSION`, `SAAS_PRIVACY_VERSION` | Habilitação de cadastro e versões aprovadas dos documentos. | Todos, necessárias para abrir cadastro público. | Criar conta em QA e conferir o aceite registrado. |
| `ASAAS_ENVIRONMENT` | `sandbox` na homologação, `production` na produção. | Todos. Padrão `sandbox`. Separe bancos e contas. | Conferir no dashboard do Asaas o ambiente do primeiro pedido de teste. |
| `ASAAS_API_URL` | Origem pública oficial do provedor, `https://api-sandbox.asaas.com/v3` ou `https://api.asaas.com/v3`. | Opcional se omitida. URL de outro ambiente desabilita o conector. | Conferir que a integração fica indisponível com configuração incompatível. |
| `ASAAS_API_KEY` | **Segredo**. Chave em Integrações > Chaves de API do ambiente escolhido no Asaas. | Obrigatória para cobrar/reconciliar. Sem ela, compra online e recorrência remota indisponíveis. | Consultar o Sandbox pelo painel e conferir o primeiro pedido. |
| `ASAAS_WEBHOOK_TOKEN` | **Segredo independente** gerado pelo TapServe e repetido no campo de autenticação do webhook do Asaas. | Obrigatório para habilitar checkout. O endpoint rejeita requisições que não apresentam o token. | Reenviar evento Sandbox com o console. Testar token incorreto e duplicata. |
| `ASAAS_CARD_TOKENIZATION_ENABLED` | Habilita autorização recorrente de cartão via API oficial. | Opcional. Padrão `false`. Necessita aprovação Asaas em produção, HTTPS e revisão PCI antes de habilitar. | Sandbox, fluxo com autorização separada, sem pagamento durante a tokenização. |
| `ASAAS_PIX_OFFER_ENABLED` | Oferece Pix Automático via assinatura elegível. | Opcional. Padrão `false`. Ausente oferece Pix manual. | Testar oferta no primeiro vencimento e transição `CREATED` → `ACTIVE` via banco. |
| `ASAAS_INTERNAL_TEST_CARD_CENTS`, `ASAAS_INTERNAL_TEST_PIX_CENTS` | Valores do plano de homologação interna preexistente. | Sandbox, opcionais. Padrão 100 centavos. | Conta explicitamente habilitada para plano interno. |
| `TAPSERVE_ASAAS_SANDBOX_LIVE`, `ASAAS_SANDBOX_TEST_TAX_ID` | Chave de habilitação e identificação fiscal de teste para o pytest opt-in de Sandbox. Forneça documento reservado à homologação na conta de testes. | Apenas testes, opcionais. Sem o opt-in, o pytest ignora a chamada externa. | Em banco descartável, configure o Sandbox e rode `tests/test_saas_billing.py::test_live_sandbox_pix_checkout`. |
| `BILLING_GRACE_DAYS` | Tolerância configurável do billing legado. | Opcional. Novo contrato usa sete dias corridos. | Relógio controlado, operação em D+7 e suspensão em D+8 após conciliação. |
| `MELHOR_ENVIO_ENVIRONMENT` | `sandbox` ou `production`, conta e aplicativo próprios em cada ambiente. | Opcional por padrão `sandbox`. Incompatibilidade desativa a compra. | Confirmar que a autorização abre a origem correta. |
| `MELHOR_ENVIO_CLIENT_ID` | ID público do app em Integrações > Área Dev. | Obrigatório para cotar, enviar e reconciliar. | Autorizar a conta expedidora no Sandbox. |
| `MELHOR_ENVIO_CLIENT_SECRET` | **Segredo** do app, usado na troca OAuth e na assinatura HMAC. | Obrigatório no backend e no worker. | Cotar com OAuth e verificar assinatura do evento de uma etiqueta do app. |
| `MELHOR_ENVIO_REDIRECT_URI` | Exatamente a origem HTTPS mais `/api/v1/platform/commerce/melhor-envio/callback/`. | Obrigatória e idêntica ao cadastro do app. | Autorizar pelo `/platform` e voltar para a sessão de origem. |
| `MELHOR_ENVIO_CONTACT_EMAIL` | E-mail de suporte TapServe no User-Agent exigido pelo provedor. | Obrigatório para chamadas ao Melhor Envio. | Conferir cotação pelo backend. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | Banco e credenciais do DBA. A senha é segredo. | Obrigatório em cada ambiente. | Executar migrações para a base correspondente e conferir isolamento. |
| `POSTGRES_SSL_ROOT_CERT` | Certificado CA do PostgreSQL. | Obrigatório em produção. | Conectar usando o host e TLS `verify-full`. |
| `DJANGO_SECRET_KEY`, `TAPSERVE_TOKEN_KEYS` | **Segredos independentes**. Gere chave Django aleatória e chave Fernet com o bootstrap. A lista Fernet aceita até três chaves em rotação. | Obrigatórios em produção. Fernet cifra dados fiscais, tokens NFC, autorizações e credenciais OAuth. | Testar sessões e ler tokens cifrados após rotação em QA. |
| `DJANGO_SETTINGS_MODULE`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `PUBLIC_APP_ORIGIN` | Configuração e origem da implantação. | Em produção use `config.settings.prod`, debug falso, domínios explícitos e HTTPS. | Checkout retorna para a origem pública e cookies/CSRF permanecem same-origin. |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL` | Credenciais do SMTP transacional. A senha é segredo. | Necessárias para e-mails de cadastro, recuperação e cobrança. | Enviar e receber confirmação de cadastro e aviso de cobrança em QA. |
| `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET` | Credenciais de app Web em Google Cloud > APIs e serviços > Credenciais. Secret apenas no backend. | Opcionais. Secret necessário no fluxo redirecionado. | Testar cadastro e login com Google em QA. |
| `TRUSTED_PROXY_NETWORKS` | CIDRs dos proxies autorizados a informar o IP real do cliente. | Operacional, conforme a topologia da implantação. | Verificar se o proxy sobrescreve o cabeçalho usado para identificar o IP do cliente. |
| `TAPSERVE_MEDIA_ROOT` | Caminho absoluto para o volume de mídia privado e persistente compartilhado pelos workers. | Use na implantação inicial com armazenamento local. | Enviar e servir mídia pelos endpoints autorizados e testar o backup do volume. |
| `TAPSERVE_MEDIA_BUCKET`, `TAPSERVE_MEDIA_REGION` | Bucket privado e região do backend de objetos existente. | Usados quando `TAPSERVE_MEDIA_ROOT` está vazio. | Enviar e servir mídia com acesso controlado. |
| `PRODUCT_IMAGE_MAX_BYTES`, `PRODUCT_VIDEO_MAX_BYTES`, `FFPROBE_BINARY` | Limites de upload e binário opcional de inspeção. | Opcionais. | Testar tamanho, tipo e reprodução em QA. |
| `BOOTSTRAP_IP_LIMIT`, `BOOTSTRAP_BROWSER_LIMIT`, `HEALTH_IP_LIMIT` | Limites de infraestrutura existentes. | Opcionais. | Confirmar respostas de limite em QA. |
| `VITE_BACKEND_URL`, `VITE_TAPSERVE_ENV`, `VITE_FRONTEND_PORT` | Servidor de desenvolvimento local. O launcher configura DEV e QA. | Apenas Vite. | Iniciar o perfil isolado e conferir o proxy. |

A fila usa PostgreSQL e o comando `python manage.py run_billing`. Não há broker ou token adicional. Instale o timer já existente em `ops/billing/` ou execute o comando com um agendador da implantação, sob as mesmas variáveis do Django. O worker usa lock consultivo, retentativas e polling. Configure alerta para eventos com erro, sincronizações em revisão e entregas contestadas.

## Configuração no Asaas

1. Abra a conta Sandbox. Em **Integrações → Chaves de API**, gere a chave e coloque-a no ambiente do backend. Use uma chave própria em produção após validar a conta.
2. Em **Integrações → Webhooks**, crie o webhook com URL `<PUBLIC_APP_ORIGIN>/api/v1/billing/webhooks/asaas/`, versão v3 e o token de autenticação exclusivo. Habilite eventos de cobrança, checkout e assinatura. Inclua confirmação, recebimento, exclusão, atraso, estorno total e parcial, chargeback e captura recusada, além de criação, cancelamento e expiração de checkout.
3. Para Pix Automático, peça elegibilidade da conta PJ, habilite os eventos de elegibilidade, autorização e instrução. A oferta em assinatura é a Jornada 4. O QR da primeira mensalidade permite autorizar no banco quando a conta é elegível. A compra das plaquinhas segue separada.
4. Para cartão recorrente, solicite habilitação de tokenização ao Asaas e valide a revisão PCI. A captura própria chama a API oficial por HTTPS, sem persistir PAN/CVV. Ative o flag após testar a autorização sem cobrança e o primeiro vencimento futuro.
5. Confirme recebimento e reconciliação por webhook e consulta. A URL de retorno do browser é enviada pelo TapServe em cada checkout.

[Checkout e retorno](https://docs.asaas.com/docs/link-do-checkout-e-redirecionamento-do-cliente) · [Webhooks](https://docs.asaas.com/docs/receba-eventos-do-asaas-no-seu-endpoint-de-webhook) · [Tokenização](https://docs.asaas.com/reference/tokenizacao-de-cartao-de-credito) · [Oferta Pix](https://docs.asaas.com/docs/oferta-autom%C3%A1tica-de-pix-autom%C3%A1tico-em-assinaturas-via-api) · [Estornos](https://docs.asaas.com/reference/estornar-cobranca)

## Configuração no Melhor Envio

1. Use conta de expedição Sandbox. Em **Integrações → Área Dev. → Cadastrar Aplicativo**, informe nome, demais dados exigidos e o callback HTTPS exatamente como em `MELHOR_ENVIO_REDIRECT_URI`.
2. Copie Client ID e Secret para o ambiente do backend. Abra **/platform → Operação comercial → Configuração comercial → Autorizar Melhor Envio** como administrador. Confirme a concessão na conta que pagará as etiquetas.
3. Na **Área Dev.**, abra o mesmo app e escolha **Novo Webhook**. Cadastre `<PUBLIC_APP_ORIGIN>/api/v1/commerce/webhooks/melhor-envio/`. O segredo para a assinatura é o Secret desse app.
4. Em **Integrações → Catálogo → Aplicativos Autorizados → TapServe → Transportadoras e Serviços**, habilite os serviços e a agência aplicável. Abasteça a carteira antes de comprar etiquetas. Confirme serviço, peso, dimensões, CEPs, documento fiscal e validade da impressão.
5. Emita a etiqueta pelo próprio app do ambiente e confirme que o worker consulta o ID. Os webhooks abrangem etiquetas emitidas por esse app. Em produção, crie um app separado. Para publicação no catálogo, siga o processo de verificação de parceiros do Melhor Envio.

[Autorização e escopos](https://docs.melhorenvio.com.br/reference/fluxo-de-autoriza%C3%A7%C3%A3o) · [Cotação](https://docs.melhorenvio.com.br/reference/calculo-de-fretes-por-produtos) · [Fluxo de etiquetas](https://docs.melhorenvio.com.br/docs/fluxo-completo-de-integracao) · [Webhooks](https://docs.melhorenvio.com.br/docs/webhooks) · [Ambientes e habilitações](https://docs.melhorenvio.com.br/reference/faq)

## Configuração operacional em /platform

- **Configuração comercial**. Defina o preço unitário em reais. O valor inicial está vazio. Preencha remetente, documento, CEP, contatos, dimensões em cm, tara e peso unitário em gramas, capacidade da caixa, agência quando exigida e IDs dos serviços. Registre fornecedor, política fiscal e validade da reserva. A apresentação inicial do código vale 15 minutos. O bloco tem 20 mesas e R$ 59,90 mensais.
- **Operadores**. Vincule usuários Django ativos ou crie uma conta com senha inicial pelos papéis Representante, Financeiro ou Estoque. Operadores ativos entram em `/platform` com usuário e senha. Um administrador existente habilita ou desativa operadores e configura integrações. Defina quem confere comprovantes, aprova bonificação, compra etiquetas e trata casos.
- **Produção e logística**. Importe lote e códigos físicos distintos. Grave e teste a URL NDEF, vincule a mesa, numere e embale. Para emissão online, informe a NF-e aplicável. Confira a carteira do Melhor Envio e a conta emissora. Antes do despacho, use a impressão privada com sessão no Melhor Envio.
- **Devoluções**. Registre análise, rastreio reverso fornecido pelo operador, conferência das tags recebidas e estorno. O estado de restituição é atualizado pelo Asaas. Revise política, documentação fiscal e tratamento de dados com contador e jurídico. [Código de Defesa do Consumidor](https://www2.camara.leg.br/legin/fed/lei/1990/lei-8078-11-setembro-1990-365086-normaatualizada-pl.html)
- **NFC**. Homologue gravação e leitura com tags NDEF reais em Android. No iPhone ou sem Web NFC, grave em ferramenta compatível e use o código de inventário para vincular durante a visita. [Compatibilidade Web NFC](https://developer.mozilla.org/en-US/docs/Web/API/Web_NFC_API)

## Migração, reconciliação e homologação

No fluxo digital, o aceite grava o contrato e libera a configuração da primeira unidade. A publicação valida capacidade, cardápio e pontos com QR. Ela grava uma ativação e agenda a criação da recorrência no worker. O primeiro vencimento segue um mês de calendário após essa ativação. O público fica bloqueado até o Asaas vincular uma recorrência válida. O cancelamento anterior à publicação encerra o contrato local sem criar a cobrança. A primeira implantação deste fluxo em Sandbox depende de aprovação da oferta digital pelo proprietário. [Criação de assinatura no Asaas](https://docs.asaas.com/reference/criar-nova-assinatura)

As migrações `commerce.0003` e `organizations.0006` acrescentam o perfil digital ao contrato, permitem uma ativação digital sem remessa e inicializam as unidades existentes com novos pedidos liberados. Preserve as tabelas em rollback após gravar ativações digitais. O esquema anterior exige uma remessa em toda ativação.

Faça snapshot PostgreSQL antes da migração de produção e verifique restauração em base separada. Execute `python manage.py migrate --plan`, `python manage.py migrate` e `python manage.py check`. Os três novos planos têm códigos próprios. Não altere os vínculos antigos durante a atualização. Para migrar uma empresa legada, negocie o contrato com o titular e confira no Asaas a recorrência e o período pago antes de decidir estratégias de troca. A data da primeira cobrança nova é o dia da primeira ativação em São Paulo, avançado em um mês de calendário, limitado ao último dia do mês de destino.

Para QA local, use `python scripts/local_env.py migrate --env qa` e `python scripts/dev.py --env qa`. A suíte usa o banco descartável identificado no manifesto. Execute `python scripts/local_env.py test --lab <manifesto>`. No frontend, execute `npm.cmd run typecheck`, `npm.cmd run lint`, `npm.cmd test`, `npm.cmd run test:ui` e `npm.cmd run build`.

Mantenha a implantação comercial fechada até homologar com contas separadas: pagamento físico Pix e cartão, tokenização recorrente, Pix Automático e cancelamento de autorização, vencimento futuro, estorno, OAuth e renovação, tarifa, etiqueta, rastreio, entregas parciais, disparo dos webhooks e tag física. Verifique acessibilidade mobile, rotinas de backup e a política fiscal/jurídica aplicável. Entregas simuladas do Melhor Envio são próprias do Sandbox e a configuração de produção exige os provedores de produção.

### Limites operacionais a validar

- Um pedido pode ter endereços distintos e vários volumes por unidade. O checkout divide volumes pela capacidade configurada, até 25 por unidade, mantém um rastreio por volume e espera os volumes indispensáveis antes da ativação. A emissão atual exige chave de NF-e. A emissão fiscal e a eventual integração com DC-e requerem definição contábil.
- Alterações de plano e blocos exigem aprovação no faturamento de plataforma. A alteração usa o próximo vencimento ainda não gerado e preserva valores das cobranças anteriores. Se o provedor responder com dados conflitantes, a solicitação fica em conciliação. Assinaturas com oferta de Pix e autorização em aberto ou ativa requerem regularizar a autorização antes da alteração de valor. [Atualização de assinatura](https://docs.asaas.com/reference/atualizar-assinatura-existente)
- A contestação de entrega bloqueia a operação da unidade afetada. O operador mantém motivo e referência do comprovante. Decisões financeiras de pausa, segunda expedição, ajustes de endereço após emissão, logística reversa e ressarcimento fora do Asaas seguem atendimento manual. O sistema registra o rastreio de retorno e revoga as tags recebidas. A automatização dessas decisões permanece pendente.
- Respostas ambíguas de provedores mantêm pedido, etiqueta ou assinatura em revisão. Um operador deve conferir a operação no provedor antes de liberar qualquer repetição. O Asaas e o Melhor Envio não compartilham um identificador comum de evento. A fila de cada um associa o evento autenticado ao respectivo recurso e consulta o estado atual.

### Verificação executada

| Comando ou conjunto | Resultado |
| --- | --- |
| `pytest -p no:cacheprovider --tb=short -q tests/test_commerce.py tests/test_saas_billing.py` | 32 passaram, 1 ignorado. Migrações aplicadas em schema novo de PostgreSQL descartável. |
| Regressão inicial com Google, identidade, acesso, pedidos, realtime e billing | 91 passaram, 1 ignorado, 3 falharam. Duas falhas das fixtures comerciais foram corrigidas e reexecutadas no conjunto acima. O timeout de fanout WebSocket ocorreu também no `HEAD` original, consultado em diretório separado. |
| `python manage.py check`, `python manage.py makemigrations --check --dry-run`, Ruff e `git diff --check` | Sem erros de sistema, desalinhamento de migração, erros de lint ou problemas de whitespace nos arquivos de código. |
| `npm.cmd run typecheck`, `npm.cmd run lint`, `npm.cmd test` | TypeScript e ESLint passaram. 73 testes JavaScript passaram. |
| `npm.cmd run test:ui` e `npm.cmd run build` | A execução local bloqueou os subprocessos do Chrome e do Vite com `spawn EPERM`. O conector Playwright exigiu uma aprovação indisponível nesta sessão. |
| Asaas Sandbox externo | A sondagem HTTPS somente leitura encontrou `ConnectionRefusedError`. O teste opt-in também requer configuração fiscal de teste. Nenhuma cobrança externa foi criada. |
| Melhor Envio externo e NFC físico | Sem app OAuth configurado ou tag física disponível. A suíte verificou os contratos com respostas controladas e PostgreSQL, incluindo renovação cifrada, HMAC e entrega parcial. |

## Inventário de arquivos desta entrega

| Alteração | Arquivo |
| --- | --- |
| Alterado | `.env.example` |
| Alterado | `.gitignore` |
| Alterado | `backend/.env.example` |
| Alterado | `backend/apps/access/models.py` |
| Alterado | `backend/apps/access/services.py` |
| Alterado | `backend/apps/billing/asaas.py` |
| Alterado | `backend/apps/billing/checkout.py` |
| Alterado | `backend/apps/billing/entitlements.py` |
| Alterado | `backend/apps/billing/jobs.py` |
| Alterado | `backend/apps/billing/management/commands/run_billing.py` |
| Alterado | `backend/apps/billing/models.py` |
| Alterado | `backend/apps/billing/reconcile.py` |
| Alterado | `backend/apps/billing/urls.py` |
| Alterado | `backend/apps/billing/views.py` |
| Alterado | `backend/apps/billing/webhooks.py` |
| Alterado | `backend/apps/identity/models.py` |
| Alterado | `backend/apps/identity/permissions.py` |
| Alterado | `backend/apps/identity/platform.py` |
| Alterado | `backend/apps/identity/serializers.py` |
| Alterado | `backend/apps/identity/views.py` |
| Alterado | `backend/apps/orders/interventions.py` |
| Alterado | `backend/apps/orders/production.py` |
| Alterado | `backend/apps/orders/realtime.py` |
| Alterado | `backend/apps/orders/service_requests.py` |
| Alterado | `backend/apps/orders/services.py` |
| Alterado | `backend/apps/orders/settlement.py` |
| Alterado | `backend/apps/orders/views.py` |
| Alterado | `backend/config/settings/base.py` |
| Alterado | `backend/config/settings/prod.py` |
| Alterado | `backend/config/urls.py` |
| Alterado | `frontend/src/features/billing/AdminBilling.tsx` |
| Alterado | `frontend/src/features/billing/OwnerContract.tsx` |
| Alterado | `frontend/src/features/billing/PlatformBilling.tsx` |
| Alterado | `frontend/src/features/billing/SubscriptionStatus.tsx` |
| Alterado | `frontend/src/features/billing/api.ts` |
| Alterado | `frontend/src/features/billing/saas.css` |
| Alterado | `frontend/src/features/staff/PlatformScreen.tsx` |
| Alterado | `frontend/src/features/staff/StaffScreen.tsx` |
| Alterado | `frontend/src/features/staff/navigation.ts` |
| Alterado | `frontend/src/lib/api.ts` |
| Alterado | `graphify-out/GRAPH_REPORT.md` |
| Alterado | `graphify-out/graph.html` |
| Alterado | `graphify-out/graph.json` |
| Alterado | `graphify-out/manifest.json` |
| Criado | `backend/apps/access/migrations/0007_deviceaccess_tag.py` |
| Criado | `backend/apps/billing/migrations/0007_alter_subscription_status.py` |
| Criado | `backend/apps/billing/migrations/0008_commercial_plans.py` |
| Criado | `backend/apps/billing/migrations/0009_planchangerequest_effective_due_and_more.py` |
| Criado | `backend/apps/commerce/__init__.py` |
| Criado | `backend/apps/commerce/jobs.py` |
| Criado | `backend/apps/commerce/logistics.py` |
| Criado | `backend/apps/commerce/migrations/0001_initial.py` |
| Criado | `backend/apps/commerce/migrations/0002_remove_shipment_commerce_shipment_per_order_unit_and_more.py` |
| Criado | `backend/apps/commerce/migrations/__init__.py` |
| Criado | `backend/apps/commerce/models.py` |
| Criado | `backend/apps/commerce/owner.py` |
| Criado | `backend/apps/commerce/payments.py` |
| Criado | `backend/apps/commerce/platform.py` |
| Criado | `backend/apps/commerce/serializers.py` |
| Criado | `backend/apps/commerce/services.py` |
| Criado | `backend/apps/commerce/shipping.py` |
| Criado | `backend/apps/commerce/urls.py` |
| Criado | `backend/apps/identity/migrations/0012_platformoperator_role.py` |
| Criado | `backend/tests/test_commerce.py` |
| Criado | `docs/INTEGRACOES_TAPSERVE.md` |
| Criado | `frontend/src/features/billing/PhysicalOrders.tsx` |
| Criado | `frontend/src/features/billing/PlatformCommerce.tsx` |
