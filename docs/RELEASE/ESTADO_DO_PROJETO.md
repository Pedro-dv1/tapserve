# Estado do TapServe para piloto

**Parecer atual: MVP PARCIALMENTE FUNCIONAL.** A jornada de uma conta nova chegou à operação pelo QR em PostgreSQL descartável, com e-mail e Asaas simulados. A aprovação depende da regressão completa, do fluxo em navegador, do build do site, da homologação dos provedores e da validação física no restaurante. Consulte o [checklist do piloto](CHECKLIST_PILOTO.md) e os [resultados dos testes](RELATORIO_DE_TESTES.md).

## Escopo alterado nesta etapa

| Área | Arquivos | Alteração |
| --- | --- | --- |
| Identidade do proprietário | `backend/apps/billing/accounts.py`, `urls.py` e `frontend/src/features/billing/OwnerScreen.tsx`, `OwnerForm.tsx` | Confirmação de senha obrigatória no cadastro por e-mail, retorno de confirmação apenas após senha válida e saída da sessão de provisionamento. |
| Contratação, planos e publicação | `backend/apps/billing/checkout.py`, `views.py`, `backend/apps/commerce/models.py`, `services.py`, `owner.py`, `payments.py`, `frontend/src/features/billing/OwnerContract.tsx`, `AdminBilling.tsx`, `SubscriptionStatus.tsx`, `PhysicalOrders.tsx`, `api.ts` | Perfil digital com aceite, Pix mensal e publicação da primeira unidade. Uso das regras e preços dos planos existentes, validação de limites e cobrança ancorada na primeira ativação. A alteração de plano consulta as opções e preços do backend. |
| QR, NFC e pausa | `backend/apps/access/services.py`, `backend/apps/commerce/platform.py`, `backend/apps/orders/services.py`, `interventions.py`, `backend/apps/organizations/models.py`, `frontend/src/features/staff/OrderPolicy.tsx`, `StaffScreen.tsx` | QR e NFC independentes. Pausa por unidade aplicada à criação de pedidos, com reenvios já confirmados recuperáveis. |
| Notinha e relatórios | `backend/apps/orders/settlement.py`, `reports.py`, `backend/config/urls.py`, `frontend/src/app/App.tsx`, `routes.ts`, `frontend/src/features/staff/SessionSettlement.tsx`, `SessionReceipt.tsx`, `receipt.css`, `SalesReport.tsx`, `navigation.ts` | Consulta de demonstrativo e agregados sob escopo da unidade. A notinha usa dados registrados e impressão do navegador. O relatório usa a unidade selecionada no painel. |
| Site, configuração e testes | `site/src/App.tsx`, `pages.tsx`, `site/src/components/ui.tsx`, `site/src/config/registration.ts`, `site/.env.example`, `site/tests/site.test.mjs`, `backend/config/settings/base.py`, `prod.py`, `deploy/production.env.example`, testes de cadastro, comércio, migração, pedidos e encerramento | Origem configurável do aplicativo, flag de piloto restrita ao Sandbox e testes da jornada e do isolamento. |

As migrações `commerce.0003` e `organizations.0006` são aditivas para os dados existentes. Não houve alteração nas dependências ou nos preços. As aprovações públicas continuam registradas à parte. O rollback do esquema de comércio requer atenção depois que houver ativações digitais gravadas.

## Pendências para o restaurante

| Prioridade | Pendência | Ação e responsável | Impede o piloto |
| --- | --- | --- | --- |
| P0 | Build completo, CI e jornada em navegador | Engenharia executa `.github/workflows/validate.yml` em checkout identificado e repete os dez cenários críticos com conta nova e serviços isolados. | Sim |
| P0 | Notificação nativa em dois processos | Engenharia reproduz a regressão de `test_distributed_realtime.py` no runner Linux e em staging, confirma recuperação via HTTP e reconexão do cliente. | Sim |
| P0 | Oferta digital, Asaas e e-mail | Proprietário aprova oferta e fornece acesso seguro ao Sandbox, documento de teste, token de webhook e SMTP. Engenharia confirma a criação, o vencimento, a suspensão e a regularização. | Sim |
| P0 | Suspensão com contas em aberto e publicação de unidades adicionais | Engenharia completa a continuidade operacional na suspensão e a publicação digital nas próximas unidades. | Suspensão impede o piloto sem contingência validada. A segunda unidade pode ficar fora do primeiro ensaio. |
| P1 | Cadastro comercial ampliado, horários, prévia e gestão de placas | Engenharia conclui os campos e os fluxos conforme a configuração do restaurante e valida transferência de placa. | Depende do escopo do restaurante. |
| P1 | Hardware, logística e fiscal | Proprietário fornece tags, celulares, impressoras e responsável fiscal. Para entrega online, fornece credenciais do Melhor Envio. | Sim para os recursos usados no piloto. |
| EXTERNO | Staging, backups e termo comercial | Proprietário define domínio, infraestrutura, identidade jurídica e aprovadores. Engenharia ensaia TLS/WSS, backup, recuperação e alertas. | Sim |

## Registro da avaliação anterior por critério

Cada linha tem critérios de igual peso. O percentual é a divisão entre os critérios comprovados e o total listado, arredondada para o inteiro mais próximo. Implementação, ensaio parcial e evidência histórica só contam quando correspondem ao critério indicado.

| Frente | Comprovados | Restantes | Progresso |
| --- | --- | --- | --- |
| Git e release | Inclusão seletiva, YAML e coerência do banco, processo de release | Execução do workflow em checkout limpo | 3/4 · 75% |
| Backend | Ruff e Mypy, checks e migrações, fanout nativo local | Suíte integral limpa | 3/4 · 75% |
| Frontend e site | Testes unitários, lint e tipos, smoke do artefato existente | Builds atuais, E2E integral, nova matriz de 112 combinações | 3/6 · 50% |
| Segurança e privacidade | Controles estáticos, testes de escopo e permissões, propostas de privacidade | Audit Python completo, controles operacionais de staging | 3/5 · 60% |
| Comercial e NFC | Contratos locais simulados, execução do worker em laboratório | Homologação Asaas, homologação Melhor Envio, NFC físico | 2/5 · 40% |
| Infraestrutura | Restauração PostgreSQL, ensaio de papéis, mídia local | Topologia TLS/WSS em staging, recuperação operacional e alertas | 3/5 · 60% |
| Documentação | Oito páginas de release, README e guia de implantação | — | 2/2 · 100% |

Os preços e limites do novo contrato constam na migração `0008_commercial_plans.py` e são exercitados em `test_commerce.py`: Inicial R$ 159,90 com uma unidade e 60 mesas, Comercial R$ 229,90 com cinco unidades e 250 mesas, Profissional R$ 449,90 com 15 unidades e 825 mesas. O bloco custa R$ 59,90 por 20 mesas compartilhadas. O contrato separa compra inicial da ativação e da primeira mensalidade, com tolerância de sete dias e suspensão em D+8 após conciliação confirmada. A autorização de Pix Automático depende de ação do cliente. O modo manual permanece disponível para empresa provisionada fora do self-service.

## Entregas desta execução

| Entrega | Arquivos | Estado |
| --- | --- | --- |
| Gates da revisão | `.gitignore`, `.github/workflows/validate.yml`, `docs/REQUIREMENTS_TRACEABILITY.md` | Regra de nome de banco preservada, workflow e arquivos exigidos visíveis para versionamento, gates implementados para runner Linux. |
| Correções comerciais | `backend/apps/commerce/{platform,services,shipping}.py`, `backend/apps/identity/platform.py` | Guardas e tipos conferidos pelo Mypy e regressões de comércio. |
| Consultas de autorização | `backend/apps/billing/entitlements.py`, `backend/apps/identity/permissions.py`, `backend/apps/orders/realtime.py` | As rotas operacionais reutilizam a leitura de assinatura para checar permissões financeiras e de unidade. A detecção de restrição comercial mantém o comportamento dos acessos legados. |
| Operação e recuperação | `backend/config/settings/prod.py`, exemplos de ambiente, `deploy/`, `run_billing.py` | Configuração local de mídia privada e alerta de término do worker. Backup local executado com PostgreSQL sintético. |
| Tempo real e segurança | `backend/tests/{conftest,test_distributed_realtime,test_commerce,test_foundation,test_operations_artifacts}.py` | Cobertura ampliada para participantes em processos distintos, mídia privada, contratação e CSP. A limpeza transacional de fixtures usa orçamento próprio de manutenção com os limites da aplicação preservados. |
| Site | `site/package.json`, `site/tests/{browser,http}.mjs`, `site/scripts/preview.mjs` | Matriz preparada para execução nativa no CI. Preservados publicação, identidade visual, noindex e aprovações. |
| Documentação | `README.md`, `docs/RELEASE/` e `deploy/README.md` | Auditoria, critérios, etapas, configuração, evidências e dependências documentadas. |

O checkout começou na branch `main`, revisão `69a06ea`, com trabalho local em billing, comércio, estoque, acesso, pedidos e frontend. Os arquivos existentes foram preservados. O release deve ser identificado pelo commit aprovado após revisão conjunta do diff e dos arquivos ainda sem rastreamento.

Consulte [auditoria](AUDITORIA_TECNICA.md), [testes](RELATORIO_DE_TESTES.md), [dependências externas](BLOQUEIOS_EXTERNOS.md) e [checklist](CHECKLIST_PILOTO.md).
