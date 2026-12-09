# TapServe · Correções do Grupo 1

Base `e0e365e`, com as alterações de trabalho descritas abaixo. Os ensaios com banco usaram PostgreSQL 17.11 em cluster descartável próprio em loopback, com dados sintéticos. O banco real, a VPS e os provedores ficaram fora da execução. O relatório original da auditoria foi preservado.

## A. Diagnóstico

| Item | Confirmação na revisão inicial |
| --- | --- |
| TS-01 | A autorização interpretava `qr_enabled` de modo diferente entre contratos e modo por código. Placas operacionais tinham endereço próprio, e a rotação podia preservar cookies anteriores. [Acesso](../../backend/apps/access/services.py) · [Placas](../../backend/apps/access/platform_nfc.py) |
| TS-02 | Parte dos fluxos emitia admissão pendente. Outros liberavam diretamente. Faltava uma entidade com vigência por unidade e uma regra serializada de entrada e fechamento. [Acesso](../../backend/apps/access/views.py) · [Expediente](../../backend/apps/orders/shifts.py) |
| TS-03 | APIs de caixa, KDS e operações dependiam do mesmo acesso comercial usado para novas operações. O frontend ocultava Expediente ou redirecionava para Assinatura. [Permissões](../../backend/apps/identity/permissions.py) · [Staff](../../frontend/src/features/staff/StaffScreen.tsx) |
| TS-04 | `npm test` do site lia HTML em `dist/` antes que o workflow gerasse aquele diretório. [Workflow](../../.github/workflows/validate.yml) |
| TS-05 | Reproduzido o timeout mesmo com dois listeners registrados e POST real em Daphne retornando 201. Um teste isolado do PostgreSQL local emitiu `NOTIFY` a partir de outra conexão e observou zero mensagens no listener síncrono, no iterador assíncrono e no callback após roundtrip. A falha foi localizada abaixo da aplicação no ambiente Windows usado. A causa da entrega nativa nesse ambiente e o comportamento atrás de TLS em Linux continuam pendentes. [Teste](../../backend/tests/test_distributed_realtime.py) |
| TS-07 | O helper de laboratório restaurava banco. Faltava um pacote verificável de dump e mídia com referência externa às chaves e prova de que o aplicativo conseguia ler o conteúdo restaurado. [Runbook](../../deploy/GRUPO1_ACEITE.md) |

## B. Arquivos modificados

| Área | Arquivos e propósito |
| --- | --- |
| Acesso | `access/services.py`, `views.py`, `serializers.py`, `admission.py`, `platform_nfc.py` e `qr.py` passam a emitir o endereço compartilhado, revogar a versão e controlar a sessão. `commerce/models.py` e `commerce/platform.py` registram e tratam aliases de transição e usam o endereço do ponto no NFC vinculado. `common/middleware.py` permite a CSP específica da impressão do QR. |
| Expediente | `orders/models.py`, `shifts.py`, `services.py`, `views.py`, `serializers.py`, `interventions.py`, `production.py`, `service_requests.py`, `settlement.py` e `config/urls.py` persistem o expediente, expõem a API, controlam a produção e bloqueiam as mutações de entrada com o lock da unidade. `orders/demo.py` e `verify_environment.py` usam o acesso direto nas provas locais. |
| Continuidade | `billing/entitlements.py`, `billing/reconcile.py`, `identity/permissions.py`, `identity/views.py` e `identity/serializers.py` distinguem abertura e conclusão. Operação, produção, chamados e caixa usam o escopo apropriado. |
| Migrations | `orders/0016_service_shift.py` cria histórico, vínculo de atores e índice único do expediente ativo. `commerce/0005_legacy_nfc_alias.py` associa os aliases existentes à versão atual dos pontos vinculados. |
| Interface | `lib/api.ts`, `CustomerScreen.tsx`, `CustomerWorkspace.tsx`, `OrdersPage.tsx`, `ServiceRequests.tsx`, `ServiceShift.tsx`, `StaffScreen.tsx`, `StaffLogin.tsx`, `OwnerScreen.tsx`, `Operation.tsx`, `PointIdentifiers.tsx`, `PointManagement.tsx`, `PlatformPointManagement.tsx`, `PlatformNfc.tsx` e `StaffManagement.tsx` ajustam disponibilidade, cópia do QR e operação restrita. |
| Realtime | `orders/realtime.py` associa o socket à sua tarefa listener, verifica a conexão de escuta ociosa e encerra transporte sem listener. `common/logging.py` aceita ID interno de evento. `test_distributed_realtime.py` envia o pedido via HTTP nativo e exige a mesma invalidação WS em processos distintos. |
| CI e recuperação | `.github/workflows/validate.yml`, `.gitignore`, `deploy/recovery_bundle.py`, `deploy/README.md` e [roteiro](../../deploy/GRUPO1_ACEITE.md). |
| Regressão e instruções | `backend/tests/test_group1_operation.py`, fixtures e testes existentes de acesso, ativação, piloto digital, comércio, plataforma, seed e fluxo HTTP exercitam a nova política. `README.md` e `docs/REQUIREMENTS_TRACEABILITY.md` refletem os requisitos aprovados. |

## C. Implementação

- **Credencial e sessão.** QR e NFC vinculados apontam para a mesma capacidade do ponto. A rotação é sempre conjunta, revoga dispositivos anteriores e publica a revogação transacional. A versão protege o alias legado. As opções de canal controlam emissão e preparo do material. A troca preserva vínculo de ponto e ocupação, vencimento e limite de cinco dispositivos, com serialização no backend e rate limit. A aprovação individual não é necessária. As rotas e registros históricos de admissão preservam compatibilidade e rastreabilidade.
- **Expediente.** A unidade tem um registro ativo por vez. Abrir o expediente não cria ocupações. Fechar marca sessões ativas como `CLOSING`, revoga sessões sem conta e mantém as sessões da ocupação em modo restrito. A entrada de novos dispositivos e a ampliação de pedidos ficam bloqueadas. Consultas, solicitação de conta e a conclusão pela equipe permanecem disponíveis nas ações previstas. O lock da unidade ordena pedidos, troca de credencial pública, alterações de itens e fechamento. A reabertura de expediente não libera a ocupação em encerramento.
- **Suspensão.** A exceção é restrita a `SUSPENDED` com unidade ativa e condições financeiras e administrativas elegíveis. Ela mantém fluxo de pedidos antigos, recebimentos parciais, reversão autorizada com trilha e encerramento. Contratos cancelados, ativação inválida, inativação do provedor, pagamentos comprometidos recentes e desativação explícita permanecem bloqueados. O login individual, o login de titular e a área de trabalho respeitam o contexto de continuidade. Os casos em que o provedor não distingue motivo de inativação são tratados de forma conservadora.
- **Build e realtime.** CI instala dos locks, executa lint e tipos, produz a saída do site e testa o artefato da revisão antes dos smokes. Realtime preserva Daphne, trigger PostgreSQL, uma inscrição por processo e recuperação por snapshot HTTP. A sonda verifica a conexão de escuta, sem consultar eventos para simular notificação.
- **Recuperação.** O pacote usa dump consistente em banco e cópia de mídia de origem estabilizada. Verifica os dois componentes antes de promover o diretório, registra SHA de revisão, data e referência de custódia e oferece retenção por lista de candidatos. O helper de laboratório só restaura em banco vazio e explicitamente descartável.

## D. Verificações

A sequência de recuperação foi executada em **dois bancos descartáveis distintos**, com diretórios separados para mídia. `recovery_bundle.py backup`, `verify`, `lab_backup.py restore` e `recovery_bundle.py restore-media` concluíram. O smoke no banco restaurado descriptografou a capacidade da mesa com chave sintética fornecida à parte, acessou a conta e o pedido, confirmou o recebimento, leu a imagem e recebeu `206` no vídeo. Confirmou a presença de três triggers de referência, da constraint de fechamento e do índice único de expediente ativo. O ensaio usou somente a infraestrutura local.

A preparação limpa do site confirmou a ausência de `dist/`, mas o build terminou em `spawn EPERM` no resolver CommonJS do Vite no Windows. A execução normal dos testes do site com a saída local anterior aprovou 16 de 16 e tem valor limitado para o candidato.

A primeira rodada de realtime/lifecycle retornou cinco aprovações e um timeout distribuído. A rodada direcionada com POST real chegou a dois Daphne, também retornou timeout e não mascarou a falha com polling. O GET de saúde do aplicativo permanece uma prova independente do listener distribuído.

| Comando | Resultado |
| --- | --- |
| `pytest -q -p no:cacheprovider tests/test_group1_operation.py tests/test_digital_pilot.py tests/test_commerce.py::test_activation_mode_keeps_existing_nfc_without_commercial_clearance tests/test_commerce.py::test_activation_billing_anchor_and_capability_revocation tests/test_realtime_lifecycle.py` | **14 aprovados**. Inclui acesso nos dois modos, limite concorrente, fechamento, retomada do piloto, suspensão e recuperação de listener. |
| Bateria direcionada anterior com `test_distributed_realtime.py`, testes de plataforma, ativação e admissão | **28 aprovados, 2 reprovados**. Corrigi a expectativa residual de HTTP 202 no piloto digital, que passou na rodada de 14. O timeout de NOTIFY permanece. |
| Frontend, `tsc --noEmit`, ESLint e `node --test` | Tipos e lint aprovados. **75 testes aprovados**. |
| Site, `node --test` | **16 aprovados** usando o `dist` local anterior. O checkout sem `dist` parou no build Windows. |
| `ruff check --no-cache .`, `manage.py check`, `makemigrations --check --dry-run` | Aprovados no backend. Nenhuma migração adicional sugerida. O utilitário de recuperação também passou no Ruff com a configuração backend. |
| `python -B scripts/extract_architecture.py` | Validou **35 requisitos** e suas referências. |
| Bateria adicional de acesso e suspensão | **12 aprovados, 1 reprovado**. A falha ainda exigia que a desativação das opções de preparação invalidasse o link. O teste atualizado confirmou que essas opções preservam a credencial e passou em execução isolada de `test_lan_access.py`. |
| `mypy apps common config` | Aprovado em **106 arquivos**. |
| `recovery_bundle.py verify` em uma cópia do pacote com um componente corrompido | Rejeitou a cópia alterada. A verificação do pacote original permaneceu aprovada. |
| `pytest -q -p no:cacheprovider --junitxml=../.local/group1-regression.xml` | A regressão completa, iniciada sobre uma revisão intermediária, registrou falhas e foi interrompida antes de gerar o resumo. A regressão integral da revisão final permanece pendente. |

## E. Pendências externas

- Executar o workflow atualizado em checkout limpo de Linux e guardar a evidência associada ao SHA. A instalação local existente foi usada para as verificações de código.
- Executar a regressão integral do backend a partir da revisão final, em banco dedicado de teste.
- Validar dois processos Daphne em Linux pelo Nginx TLS/WSS, perda de PostgreSQL/listener, reinício de worker, revogação e ausência de reenvios duplicados. WSL retornou acesso negado neste ambiente. O [roteiro de aceite](../../deploy/GRUPO1_ACEITE.md) registra a sequência.
- Ensaiar o QR impresso e regravação NDEF em hardware. Confirmar custódia e acesso às chaves de produção, destino externo, retenção e metas de recuperação com o responsável. O restore sintético não homologa a instalação real.

## F. Riscos e compatibilidade

- Aplicar as duas migrações no procedimento aprovado antes de promover o código. Unidades ativas existentes ganham expediente inicial de transição. Novas unidades precisam abri-lo no painel. Dados de ocupação, pedidos, recebimentos e histórico permanecem.
- Placas legadas já vinculadas validam o mesmo ponto até uma rotação ou mudança de vínculo. Após rotacionar, disponibilizar o QR para impressão e regravar as etiquetas. Etiquetas previamente travadas exigem substituição por placa gravável convencional. Abrir o QR novo e o endereço da placa deve resultar no mesmo ponto.
- A identidade do responsável e os registros de caixa continuam vinculados à unidade. A política financeira escolhe bloquear em caso de inativação ambígua do provedor. A abertura ou fechamento afeta apenas a unidade selecionada.
- Reversão de código depois de gravar expedientes exige avaliar compatibilidade de schema e semântica de fechamento. Preservar dados, mídia, chaves e a referência do candidato anterior no processo formal de rollback.

## G. Situação final

| Item | Situação | Evidência e pendência |
| --- | --- | --- |
| TS-01 | **CORRIGIDO E TESTADO** | URL compartilhada, rotação, invalidação dos dois acessos e emissão do QR aprovaram localmente. Falta conferir o material físico no ambiente de implantação. |
| TS-02 | **CORRIGIDO E TESTADO** | Acesso direto e expediente testados por API com isolamento, limite concorrente, preservação das contas em encerramento e proibição de novas entradas. |
| TS-03 | **CORRIGIDO E TESTADO** | Sessões antigas mantêm operação e caixa sob suspensão financeira elegível. Acesso novo, reabertura e blocos de segurança permanecem restritos. |
| TS-04 | **CORRIGIDO, MAS COM VALIDAÇÃO EXTERNA PENDENTE** | A ordem do workflow produz o artefato antes dos testes. O ensaio local em cópia limpa parou no Vite por restrição de subprocesso. |
| TS-05 | **PARCIALMENTE CORRIGIDO** | Tratamento de perda do listener e teste distribuído melhorados. A entrega nativa continua falhando no laboratório Windows e precisa passar em Linux com proxy TLS/WSS. |
| TS-07 | **CORRIGIDO, MAS COM VALIDAÇÃO EXTERNA PENDENTE** | Dump e mídia restaurados e validados pela aplicação no laboratório. Homologação do ambiente real, cofre e metas operacionais pendentes. |

## H. Reinvestigação do TS-05 em 2026-12-09

**PARCIALMENTE CORRIGIDO.** O PostgreSQL 17.11 do laboratório Windows enfileirou a mensagem, mas registrou `could not signal backend with PID 10224: Operation not permitted`. Em SQL direto, o remetente `4920` e o receptor `10224` estavam no mesmo banco descartável e tinham sessões distintas. Antes do sinal emitido pelo próprio receptor, a contagem de mensagens era zero. Depois desse sinal de controle, `notifies()` retornou tanto a mensagem de `4920` como a mensagem de controle de `10224`. O sinal foi usado apenas para o diagnóstico, fora do teste integrado. Esse resultado identifica a falha de despertar o backend em escuta no laboratório. A implementação Win32 do PostgreSQL usa um pipe nomeado para esse sinal. A confirmação local não estabelece a causa de episódios anteriores em Linux. [Despacho do PostgreSQL 17](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/backend/commands/async.c) · [Sinalização Win32](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/port/kill.c)

O trigger publicava pelo schema real de `orders_domainevent`. O listener calculava o canal a partir do primeiro schema em `search_path`. Essa diferença foi reproduzida com `pg_catalog` antes do schema da tabela. O listener agora usa o schema da relação localizada com `to_regclass`. O teste abriu um WebSocket e confirmou a inscrição na sessão PostgreSQL. O ambiente Windows do timeout já usava o mesmo schema nos dois lados, condição confirmada à parte.

As mudanças desta etapa estão em `orders/realtime.py`, `orders/production.py`, `common/logging.py`, `config/settings/base.py` e nos testes `test_distributed_realtime.py`, `test_realtime_lifecycle.py` e `test_service_requests.py`. O logger de realtime registra PIDs de Python e PostgreSQL e, com `TAPSERVE_REALTIME_DEBUG=1`, IDs de eventos confirmados, recebidos, encaminhados e enviados. A limpeza encerra a tarefa de escuta mesmo quando a conexão Django falha no descarte da concessão do socket. Concessões vencidas são removidas na próxima aquisição. Aplicam-se ASVS V4.4 e V8.3 na revalidação e filtragem por consumidor e ASVS V16 na exclusão de credenciais e de dados privados dos registros.

Na rodada nativa final, Daphne A executou na porta `51030` com PID `8644` e sessão PostgreSQL `18772`. Daphne B executou na porta `51031` com PID `18832` e sessão PostgreSQL `2556`. A reiniciou na mesma porta com PID `18984` e sessão `14424`. A abriu uma nova conexão WebSocket e enviou `SNAPSHOT_REQUIRED`. B manteve a conexão dos dois consumidores durante a troca de A. O GET por B recuperou o primeiro pedido e o POST repetido conservou um único evento. Os eventos `1`, `2` e `3` foram confirmados no fluxo real, respectivamente em A, em B com A parado e em B após a volta de A. O teste registrou zero frames desses eventos e nenhuma ocorrência de `notification_received`. Isso localiza a falha observada antes do fanout local e dos filtros de autorização.

| Comando ou ensaio | Resultado no laboratório Windows |
| --- | --- |
| `python -m pytest -q --tb=short -p no:cacheprovider tests/test_distributed_realtime.py` | **0 aprovados, 1 reprovado** na rodada final. Handshakes, parada, reinício, nova inscrição e snapshot HTTP observados. O requisito de entrega nativa antes, durante e depois da troca de A expirou. |
| `python -m pytest -q --tb=short -p no:cacheprovider tests/test_distributed_realtime.py tests/test_realtime_lifecycle.py` | **6 aprovados, 2 reprovados** na primeira rodada instrumentada. Falharam a entrega SQL e a entrega nativa nos dois Daphne. Passaram a visibilidade transacional do evento, a seleção do schema correto, a recuperação da conexão de escuta, a contingência HTTP e controles de autenticação e revogação. |
| `pytest` direcionado a `test_local_dispatch_revalidates_client_scope_and_revocation`, `test_free_point_notifications_do_not_leak_to_other_free_point_or_rollback` e aos testes de idempotência de pedidos, chamados e recebimentos no roteiro | **4 aprovados, 1 reprovado**. A revalidação local do consumidor e as três operações idempotentes passaram. No teste concorrente, três POSTs retornaram 201 e os eventos ficaram associados aos pontos certos no banco. A etapa de entrega nativa dos frames expirou. |
| `node --test --test-isolation=none tests/*.test.mjs` em `frontend/` | **75 aprovados**, incluindo reconexão, revalidação e deduplicação do cliente realtime. |
| `ruff check --no-cache .`, `mypy apps common config`, `manage.py check`, `git diff --check` | Aprovados. O Mypy verificou 106 arquivos. |

O WSL retornou `E_ACCESSDENIED`, o Git Bash recebeu Win32 erro 5 ao criar seu pipe de sinais e o ambiente não ofereceu runtime de contêiner Linux. A entrega distribuída com Linux, a indisponibilidade de todo o servidor PostgreSQL e o aceite via Nginx com TLS/WSS permanecem pendentes. O [roteiro do Grupo 1](../../deploy/GRUPO1_ACEITE.md#ensaio-em-linux-com-nginx-e-wss) provisiona o banco isolado, executa a bateria e descreve as evidências exigidas no proxy. Esta etapa não aplicou migrações de produção, commits, pushes ou deploys.

### Nova verificação do banco e do canal

O teste nativo agora valida o canal calculado pelo trigger e confere, em `pg_stat_activity` no banco do evento, os PIDs de escuta antes e depois da troca de A. A conexão de B precisa permanecer, a antiga de A precisa sair e a nova precisa aparecer. A análise comprova o commit e registra a primeira fase ausente para cada evento. `notification_channel` contém somente o nome derivado do schema, sem credenciais ou dados de clientes.

Um cluster descartável novo, PostgreSQL 17.11 em loopback, voltou a reproduzir a falha SQL. O remetente `4244` enfileirou mensagem para o receptor `11548`. O servidor registrou `could not signal backend with PID 11548: Operation not permitted`. Após o sinal de controle local do receptor, as duas mensagens apareceram. O cluster descartável anterior também falhou ao acordar o processo de checkpoint durante sua própria recuperação e ficou fora da bateria definitiva. WSL e a inspeção local do Hyper-V retornaram acesso negado. O usuário confirmou que não dispõe de Linux isolado no momento.

O ensaio final em Windows chegou às asserções de entrega depois de confirmar o mesmo banco, a inscrição esperada nos dois processos e os commits independentes dos eventos `12`, `13` e `14`. A porta de A foi `58675`, PID Daphne `17220`, PID PostgreSQL `16288`. B usou a porta `58676`, PID Daphne `6776`, PID PostgreSQL `14928`. A voltou como PID Daphne `16480`, PID PostgreSQL `18492`. B manteve sua conexão, e a antiga conexão de A deixou de existir. Os três listeners usaram o canal `tapserve_events_223a521504427237615bada94761bfac`. As três etapas registraram zero recepções e zero frames de invalidação. O HTTP recuperou o pedido e o replay permaneceu idempotente. O WebSocket reconectado recebeu o snapshot inicial.

| Comando ou ensaio | Nova verificação |
| --- | --- |
| `python -m pytest -q --tb=short -p no:cacheprovider` com os arquivos e casos da bateria Linux acima | **11 aprovados, 4 reprovados** no cluster novo. Falharam o SQL pós-commit, a entrega entre Daphne, o fluxo de autorização que encerra com uma espera por frame nativo e a entrega dos chamados concorrentes. Os testes separados de revogação, troca de listener, HTTP e idempotência passaram. A primeira tentativa no cluster antigo teve 15 erros de preparação enquanto o PostgreSQL falhava na recuperação. |
| `pytest -q tests/test_operations_artifacts.py::test_production_examples_preserve_transport_and_token_log_boundaries` | **1 aprovado**. Verificação estática dos exemplos de produção. |
| `node --test --test-isolation=none tests/*.test.mjs` em `frontend/` | **75 aprovados**. |
| `ruff check --no-cache` nos três arquivos Python alterados, `mypy apps common config`, `manage.py check`, `git diff --check` | Aprovados. |

**Estado mantido: PARCIALMENTE CORRIGIDO.** O bloqueio do Windows foi reproduzido em dois clusters independentes. O aceite nativo em Linux, a parada e volta de um cluster em ambiente funcional e o ensaio Nginx/TLS/WSS seguem pendentes.

## I. Candidato para homologação no GitHub Actions

A revisão de base é `e0e365e`. O checkout original permaneceu com as alterações locais preservadas. O candidato foi separado na branch `homologacao/grupo-1` em uma cópia Git local pela restrição de escrita em `.git` no checkout principal. O primeiro candidato foi `24736e747681af1b9e8e9d451c6fffb218eaa7a5`. O resultado Linux posterior está na seção J.

O único workflow versionado na base era `validate.yml`, com push em `main`, pull request e operações de teste. O candidato habilita o mesmo pipeline no push da branch temporária, exige `site/dist` ausente antes do build e adiciona `group1-acceptance.yml` só para a branch autorizada. A análise local confirmou permissões `contents: read`, ausência de ambiente de deploy e checkout sem persistência de token. A consulta remota por `gh api` e `git ls-remote` foi bloqueada pelo proxy do ambiente. A ausência de automações externas ou de workflows adicionais no servidor ainda precisa de verificação antes da publicação.

| Arquivos desta etapa | Prova preparada |
| --- | --- |
| `.github/workflows/validate.yml` | Regressão integral, migrações, builds em checkout limpo, smokes e auditoria de dependências na branch temporária. |
| `.github/workflows/group1-acceptance.yml`, `.gitignore`, `backend/tests/realtime_proxy.py`, `backend/tests/test_distributed_realtime.py`, `backend/config/settings/test.py` | Bateria nativa e variante com dois Daphne, PostgreSQL 17, Nginx e TLS verificado nas duas conexões. Verifica pedido, evento perdido durante parada de A recuperado por HTTP, atualização de status, parada do banco e liberação das sessões de escuta. |
| `backend/tests/acceptance_restore.py` | Dump e mídia sintéticos restaurados em banco novo. Validação pelo Django de pedido, demonstrativo, imagem, capacidade cifrada e triggers. |
| `deploy/GRUPO1_ACEITE.md` | Fluxo da branch e limites de equivalência entre runner e staging. |

| Verificação local | Resultado |
| --- | --- |
| `pytest -q -p no:cacheprovider --tb=short tests/acceptance_restore.py tests/test_group1_operation.py` | **7 aprovados** em PostgreSQL 17.11 descartável no Windows. Inclui a restauração automatizada e regressões de acesso compartilhado, expediente e suspensão. |
| `node --test --test-isolation=none tests/*.test.mjs` e execução direta do TSC e ESLint em `frontend/` | **75 aprovados**. Tipos e lint aprovados. |
| `ruff check --no-cache .`, `mypy apps common config`, `manage.py check`, `git diff --check` | Aprovados. Mypy em 106 arquivos. |
| Inspeção e parse dos dois YAML, `scripts/check_secrets.py` | Aprovados localmente. A busca por padrões retornou zero achados. |

**Situação dos itens.** TS-01, TS-02 e TS-03 mantêm as aprovações direcionadas. TS-04 aguarda o build em checkout limpo e a regressão integral no runner. TS-05 permanece **PARCIALMENTE CORRIGIDO**, com o resultado Windows da seção H. TS-07 aprovou o ensaio sintético automatizado local. A recuperação da operação real, a política de retenção e as chaves de staging seguem pendentes. Não houve push, merge, deploy nem uso da VPS ou do banco de produção.

**Prontidão para produção.** A publicação continua bloqueada pelo aceite distribuído em Linux, pela regressão integral em runner limpo e pelo aceite operacional externo. Conectividade do Nginx público, TLS real, balanceamento e custódia de chaves ainda exigem evidências de staging. O trabalho local não gerou transações reais nem contratou infraestrutura. Os workflows só consumirão minutos do GitHub Actions e retenção de artefatos quando rodarem. O impacto na franquia da conta depende das configurações do repositório, ainda inacessíveis. Os impactos operacionais das migrações e da rotação de credenciais permanecem na seção F.

## J. Primeira regressão Linux e candidato PostgreSQL 18

No [run 48365519463](https://github.com/Pedro-dv1/tapserve/actions/runs/48365519463), job `regression`, commit `24736e747681af1b9e8e9d451c6fffb218eaa7a5`, a evidência fornecida registra 353 testes aprovados, 1 reprovado e 3 ignorados por configuração opt-in. Ruff, Mypy, Django check e verificação de migrações passaram. `test_distributed_realtime.py`, `test_realtime.py` e `test_realtime_lifecycle.py` passaram em Linux com PostgreSQL 17. A evidência cobre o transporte nativo entre Daphne. Ainda faltam os resultados do job dedicado Nginx/TLS/WSS, do reinício do PostgreSQL e da restauração em Linux. O proxy recusou acesso à API do GitHub neste workspace, portanto o run foi identificado pela evidência fornecida pelo usuário.

### Expectativa antiga de admissão

`test_production_sector_scope_partial_completion_and_delivery_ownership` esperava dois eventos `ADMISSION_*` da passagem antiga por aprovação manual. O helper `customer()` aceita a resposta histórica 202 e completa a aprovação, o que deixava esse teste pouco explícito. Em `access/views.py` e `access/services.py`, a troca válida agora retorna 200, cria `DeviceAccess` e registra `DEVICE_AUTHORIZED`. O teste passa a chamar essa entrada diretamente, exigir a auditoria vinculada ao dispositivo e exigir ausência de admissão manual e de seus eventos. Também verifica um evento de criação de pedido, as cinco mudanças de status no escopo correto e o ator de cada uma nos registros de auditoria. As verificações anteriores de setor, transições, idempotência, entrega, autenticação e histórico imutável foram preservadas. O código de produção e a trilha histórica permanecem intactos.

### Auditoria npm e divergência

As duas instalações do run, com Node.js `24.22.3`, relataram cada uma 12 alertas (1 baixa, 9 moderadas, 1 alta e 1 crítica). O log não identifica pacotes nem advisories. A auditoria local usou Node.js `24.19.0`, npm `11.17.0`, registry configurado `https://registry.npmjs.org/` e `offline=true`. Nessa versão o Arborist encerra a busca antes de consultar o registry quando está offline. O JSON vazio local não reproduz o relatório online. O lockfile do frontend tem SHA-256 `e4c0f849c5a9620899ae20c96d2a7a516ce9634eedc9e173467f0d58360876c7`. O do site tem SHA-256 `7cb9e3c5945640b526c1fa25fd52816293942e4fecf6fd67b38400d7a8719de1`. Os manifests e lockfiles permanecem iguais aos do commit testado. [Código do Arborist no npm 11.17.0](https://github.com/npm/cli/blob/v11.17.0/workspaces/arborist/lib/audit-report.js)

A revisão independente dos lockfiles confirma os advisories abaixo. Sem o JSON do run, as classificações do registry naquele momento, os alertas transitivos e a composição exata dos 12 ainda não podem ser conciliados.

| Pacote presente nos dois projetos | Evidência e exposição | Correção candidata |
| --- | --- | --- |
| `vite@7.3.6`, desenvolvimento e build | [Crítica, GHSA-p4f5-76q4-ffq7](https://github.com/vitejs/vite/security/advisories/GHSA-p4f5-76q4-ffq7). O frontend sem perfil local liga o servidor Vite a `0.0.0.0`, portanto clientes da rede podem alcançar essa superfície quando o dev server fica aberto. O site, os perfis locais do frontend e o smoke do CI usam loopback. O deploy serve arquivos estáticos pelo Nginx. | Testar `vite@7.3.8` nos dois projetos, preservando a versão principal e conferindo build, pré-renderização e smokes. |
| `vite@7.3.6`, avisos adicionais | [Moderada, GHSA-rq7h-c2jc-7f22](https://github.com/vitejs/vite/security/advisories/GHSA-rq7h-c2jc-7f22), em dev servers não Windows sob condições de caminho. [Baixa, GHSA-9jrq-w75r-8gcw](https://github.com/vitejs/vite/security/advisories/GHSA-9jrq-w75r-8gcw), em middleware Vite personalizado com URL do navegador. As configurações inspecionadas usam o dev server padrão. | `7.3.7` inclui essas correções. Usar `7.3.8` na mesma validação cobre também o aviso crítico. |
| `cross-spawn@7.0.6`, transitiva de `eslint` | [Crítica no GitHub Advisory Database, GHSA-ghv9-86vm-4v8m](https://github.com/advisories/GHSA-ghv9-86vm-4v8m). Exige argumentos não confiáveis em chamadas a scripts de lote no Windows. O caminho identificado é a ferramenta de lint. A condição do aviso não se aplica ao runner Linux. | `7.1.0` cabe no intervalo `^7.0.6` travado pelo ESLint atual. Validar resolução e lint, inclusive no Windows. |
| `minimatch@10.2.6`, transitiva de `eslint`, `@eslint/config-array` e `@typescript-eslint/typescript-estree` | [Moderada, GHSA-g3hv-75wg-m249](https://github.com/isaacs/minimatch/security/advisories/GHSA-g3hv-75wg-m249) e [moderada, GHSA-c859-jr93-m5j4](https://github.com/advisories/GHSA-c859-jr93-m5j4). A exposição identificada é a seleção de arquivos pelo lint e pela análise TypeScript. Os globs do projeto são definidos no código da ferramenta, sem entrada HTTP de clientes. | Avaliar [ESLint 10.15.0](https://github.com/eslint/eslint/releases/tag/v10.15.0) e [typescript-eslint 8.73.0](https://github.com/typescript-eslint/typescript-eslint/releases/tag/v8.73.0), que adotam minimatch 11. Conferir todas as resoluções e escolher `11.0.12` ou correção posterior compatível para também cobrir o [aviso da linha 11](https://github.com/isaacs/minimatch/security/advisories/GHSA-49wm-jrhm-7jr8). |

Os lockfiles classificam `react`, `react-dom` e `scheduler` como dependências de runtime. O site usa renderização React durante o pré-render local. Os pacotes `react-server-dom-*` do [aviso crítico de RSC](https://github.com/react/react/security/advisories/GHSA-xqc2-xf4c-x3h3) estão ausentes. O escopo de produção será conferido de novo pelos relatórios `--omit=dev`. A única severidade alta do resumo do run ainda está sem identificação confiável. Nenhuma versão foi atualizada nesta etapa.

### Próxima evidência

Os dois workflows e o cliente de restauração usam `postgres:18`, com verificação de `server_version_num` antes dos testes. A versão principal segue a informação da operação, sem acesso à VPS. A instalação local tem apenas PostgreSQL 17. O workflow principal também passa a arquivar versões de Node e npm, registry sanitizado e SHA-256 dos lockfiles. São quatro JSONs online, completos e com `--omit=dev` para frontend e site. Os comandos são independentes de falhas na suíte e a etapa preserva o código de falha da auditoria. O upload executa mesmo quando uma auditoria ou teste falha.

| Verificação nesta revisão | Resultado |
| --- | --- |
| `pytest -q -p no:cacheprovider --tb=short tests/test_production.py tests/test_group1_operation.py` | **10 aprovados** no PostgreSQL 17.11 descartável no Windows, incluindo a regressão que falhou no Linux. |
| `ruff check --no-cache tests/test_production.py`, `mypy apps common config`, `manage.py check` e `manage.py makemigrations --check --dry-run` | Aprovados. Mypy conferiu 106 arquivos. Nenhuma migração nova. |
| Parse dos dois workflows, inspeção do upload sob falha e `git diff` contra os manifests e lockfiles do primeiro run | Aprovados. O conteúdo dos quatro arquivos npm permanece idêntico. |

**Prontidão.** O Linux com PostgreSQL 17 comprovou a entrega distribuída nativa. Solicitam-se a repetição com 18 e os relatórios de Nginx/TLS/WSS, recuperação, build limpo e auditoria npm online antes do aceite final. O proxy continua impedindo acesso remoto deste workspace. A branch local e o bundle incremental preservam o histórico, sem merge, deploy ou alteração de produção.
