# Estado do TapServe para piloto

**Parecer atual: NÃO PRONTO PARA PILOTO.** Há evidência local do backend operacional, fanout nativo e cenários de comércio simulados. As barreiras para aprovação incluem build e fluxo do restaurante em navegador, regressão completa limpa, staging com TLS/WSS e validação de tag física.

## Progresso por critério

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
