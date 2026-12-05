# Relatório de testes do release

Execução local em Windows, Python 3.12.10, Node 24.19.0, npm 11.17.0, PostgreSQL 17. Os comandos que usaram banco foram direcionados a um laboratório identificado de loopback. O pytest abriu schema exclusivo em banco descartável.

| Comandos | Evidência local |
| --- | --- |
| `npm.cmd test`, `npm.cmd run lint`, `npm.cmd run typecheck` em `frontend` | 73 testes passaram. ESLint e TypeScript passaram. |
| `npm.cmd test`, `npm.cmd run lint`, `npm.cmd run typecheck` em `site` | 15 testes passaram. ESLint e TypeScript passaram. |
| `npm.cmd run build` em `frontend` e `site` | Vite falhou em `optimizeSafeRealPathSync` ao executar `net use`, com `spawn EPERM`. Um build de diagnóstico via API Vite usando `resolve.preserveSymlinks` avançou até o plugin HTML e também falhou com `spawn EPERM`, dessa vez no esbuild. A alternativa ficou apenas no comando de diagnóstico. |
| `node scripts/qa_node_probe.mjs --output .local/mission-node-probe.json` | Subprocessos com stdout herdado ou ignorado passaram. Pipe de subprocesso devolveu `EPERM`; named pipe próprio também. |
| `npm.cmd run test:e2e`, `npm.cmd run test:ui` e `npm.cmd run test:browser:local` | Chrome retornou `browserType.launch: spawn EPERM`. Os processos de navegador já eram configurados com sandbox. |
| `npm.cmd run test:http` com `TAPSERVE_SITE_PREVIEW_PORT=44321` | 13 rotas, imagens, srcset, OG, quatro HTTP 404, POST 405 e cabeçalhos conferidos no artefato local existente. |
| MCP Playwright | Navegação e inspeção renderizada da home e demo do artefato existente, além do formulário de login da equipe no DEV. Rota inexistente apresentou HTTP 404, com o erro de recurso esperado no console. As chamadas de resize e execução de script foram bloqueadas pela política de aprovação. A matriz vigente de 112 combinações requer nova execução. |
| `npm.cmd run check:release` | Gate recusou a publicação pelas seis aprovações pendentes em `docs/site/RELEASE_APPROVALS.json`. |
| `python -m pip check`, `python -m ruff check .`, `python -m mypy apps common config` | Dependências instaladas coerentes. Ruff aprovado. Mypy aprovado após reparar 23 diagnósticos iniciais relacionados ao código comercial. |
| `python manage.py check`, `python manage.py makemigrations --check --dry-run`, `python -B scripts/extract_architecture.py` | Django sem erros, migrações alinhadas e 35 requisitos rastreáveis após incluir a mídia privada. |
| `python manage.py check --deploy --fail-level WARNING` com configuração sintética de produção | Saiu com código 1. Foram apontados avisos de cobertura e identificadores de operações da documentação OpenAPI de billing/comércio, além do aviso de preload HSTS. O check isolado `--deploy --tag security` apontou apenas preload HSTS, mantido desabilitado no perfil existente. |
| `python -m pytest -q -p no:cacheprovider --tb=short tests/test_operations_artifacts.py -k 'not overwrites'` | 7 passaram. O caso que usa `tmp_path` foi exercitado na regressão completa. |
| `python -m pytest -q -p no:cacheprovider --tb=short --basetemp=../.local/release-trace-temp tests/test_traceability.py` | Alternativa de diretório explícito ainda retorna `PermissionError [WinError 5]` em fixture e encerramento. O script de rastreabilidade executado diretamente passou. |
| `npm audit --package-lock-only` por projeto e `python -m pip_audit -r backend/requirements.lock --no-deps --disable-pip` | O npm informou zero vulnerabilidades para cada lock. O audit Python chegou à consulta PyPI, mas a conexão com o proxy foi recusada com `WinError 10061`. |
| `python -B scripts/check_secrets.py` | Zero ocorrências na varredura por padrões conhecidos. Cobertura limitada a padrões na árvore lida, sem histórico. |

## Regressão integral de linha de base

`python -m pytest -q -p no:cacheprovider --tb=short --junitxml=../.local/release-baseline.xml` terminou em 46 min 21 s com **316 aprovações, 2 falhas, 3 skips e 22 erros de setup/teardown**. Um mesmo caso pode ter corpo aprovado e teardown com erro. O XML registrou 335 casos. Os skips corresponderam aos dois perfis opt-in e ao Asaas Sandbox externo.

- **Falhas de asserção**. O teste de CSP procurava o cabeçalho anterior à inclusão do Google Identity. A expectativa foi atualizada para conferir a diretiva efetiva e o teste passou na repetição. O teste de entregas mediu 13 consultas para um orçamento de 12. A autorização financeira e de unidade foi consolidada para reutilizar a mesma leitura da assinatura sem alterar os critérios de autorização.
- **Erros de ambiente e infraestrutura de teste**. Oito ocorrências de `WinError 5` nos diretórios privados do pytest, oito `statement timeout` durante limpeza do schema e seis duplicidades de fixture depois de limpezas incompletas. A alternativa `--basetemp` continuou bloqueada pelo Windows. A limpeza de base de teste foi corrigida separadamente.

## Repetições direcionadas e ensaios

O teste de fanout nativo executado antes da ampliação e a suíte de comércio com respostas controladas passaram no PostgreSQL descartável. No teste ampliado, cliente, atendimento e cozinha receberam a mesma invalidação. A reconexão em outro processo consultou o pedido existente. A execução concorrente teve timeout no `flush` de teardown e erros posteriores de duplicidade de fixture, separados das asserções de fanout.

A correção reserva 60 s para o `TRUNCATE` de manutenção da fixture, usando `SET LOCAL`. Os limites de execução e espera por locks das consultas normais permanecem como configurados. A execução de `pytest -vv -x -p no:cacheprovider --tb=short` com `test_distributed_realtime.py`, `test_realtime_lifecycle.py`, `test_http_flow.py` e o teste de concorrência/idempotência de `test_orders.py` terminou com **8 aprovados**, sem falha ou erro. Relatórios locais `.local/release-critical.xml` e `.local/release-critical-final.xml` registram a tentativa anterior e a repetição.

Uma segunda bateria na revisão final terminou com **6 aprovados**. Os casos confirmaram preços e capacidade contratada, suspensão em D+8 após verificação, recuperação financeira, um vencedor na reserva concorrente, isolamento da equipe, ausência de privilégio de equipe para o cliente e configuração de mídia privada. Relatório local em `.local/release-commercial-security.xml`.

Após a correção da autorização, a regressão de entregas passou no teto original de 12 consultas. A bateria `pytest` com entregas, ativação, tolerância financeira, `test_lan_access.py`, fanout nativo e a diretiva CSP teve **16 aprovados**, sem falhas ou skips. Relatório local em `.local/release-entitlements-final.xml`.

Os **11 testes distintos** que apresentaram timeout de limpeza ou erro de fixture em cascata passaram após a correção do teardown. O lote incluiu chegada de pedido por HTTP, presença em WebSocket, rate limit concorrente, edições de item, fechamento/recebimento, reserva de código e transições conflitantes. Relatório local em `.local/release-recovered-fixtures.xml`. Os oito erros de diretório privado do Windows continuam pendentes de execução em ambiente apto.

As quatro baterias direcionadas somaram **37 casos distintos aprovados**. Os dois perfis opt-in foram executados separadamente. O de cliente passou com 81 produtos e 1.601 itens. O cardápio usou 8 consultas por amostra, e a lista de pedidos usou 8 ou 9. O perfil operacional passou com 60 sessões, 1.200 pedidos e 4.800 itens após mover a validação das constraints dos dados sintéticos para a criação em lotes. Em 25 amostras por rota, a operação usou 16 consultas com p95 local de 239 ms, produção usou 16 com p95 de 330 ms e entregas de proprietário usaram 15 com p95 de 282 ms. O limite de 12 consultas da regressão de entregas se aplica ao atendente. Os resultados de tempo representam esse laboratório sintético. Relatório operacional em `.local/release-profile-final.xml`.

Em ensaio separado, `deploy/lab_backup.py backup` e `restore` recuperaram uma linha sintética. O segundo ensaio restaurou 72 migrações e 34 triggers de aplicação em base vazia. Em banco recém-migrado e sem configuração de provedores, `run_billing` terminou duas vezes e emitiu `billing_run_completed`. No ensaio dos papéis, uma conexão migrator assumiu a role owner. O runtime leu e escreveu dados, sem permissão CREATE no schema.

O backend de mídia gravou, leu e removeu o arquivo de ensaio em diretórios sintéticos previamente criados no workspace. O ensaio de `tar -cf` e `tar -xf` em diretório vazio recuperou conteúdo byte por byte. A criação de diretórios privados pelo processo recebeu `WinError 5` no Windows restrito, o mesmo tipo de bloqueio observado no pytest. O comportamento de criação e isolamento no host Linux permanece no checklist de staging.
