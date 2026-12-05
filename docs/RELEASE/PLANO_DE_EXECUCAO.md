# Ordem de execução do release

| Ordem | Prioridade | Trabalho | Evidência de saída |
| --- | --- | --- | --- |
| 1 | P0 | Regressão de sessão, pedidos, produção, atendimento e contas em PostgreSQL descartável. Confirmar negativa entre empresas e unidades. | Relatório pytest, com identificação dos cenários de concorrência. |
| 2 | P0 | Exercitar fanout, reconexão, isolamento e revogação no transporte nativo. | Evento de pedido em dois processos independentes e recuperação do estado. |
| 3 | P1 | Validar checkout limpo, builds, TypeScript, Python, migrações e navegador com CI. | Execução GitHub Actions no commit candidato, artefatos e saídas dos testes. |
| 4 | P1 | Ensaiar no host de staging TLS, WSS, mídia privada, restauração e alertas. | Logs de verificações, restauração em banco separado e mensuração de RPO e RTO. |
| 5 | P1 | Completar roteiro do restaurante com operação e tag reais. | [Checklist do piloto](CHECKLIST_PILOTO.md) e registro de aprovações. |
| 6 | P2 | Homologar contratação e entrega comercial e aprovar site e documentos. | Evidência Sandbox, revisão profissional e autorizações registradas. |

O provisionamento manual permite exercitar a operação do restaurante. A habilitação de contratação, cobrança e expedição segue uma homologação própria.
