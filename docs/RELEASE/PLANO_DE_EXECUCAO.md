# Ordem de execução do release

## Da versão local ao primeiro restaurante

1. Identificar o commit candidato após a revisão do diff e executar o workflow `validate.yml` em runner apto a iniciar Vite, Chrome e Daphne. Registrar a regressão PostgreSQL, o fanout nativo e os dez cenários de navegador. Usar o banco descartável do workflow e repetir as duas migrações em cópia preservada da versão anterior.
2. Provisionar um ambiente de homologação separado. Configurar `PUBLIC_APP_ORIGIN` no backend e `VITE_TAPSERVE_APP_ORIGIN` no build do site para a mesma origem do aplicativo. Instalar o worker, configurar SMTP e aplicar as migrações. Validar TLS, WSS, mídia e restauração em banco separado conforme o [guia de implantação](../../deploy/README.md).
3. Após aprovação do perfil digital, configurar Asaas Sandbox, token de webhook independente, documento de teste e `TAPSERVE_DIGITAL_PILOT_ENABLED=true` na homologação isolada. Criar um novo titular por e-mail, confirmar a identidade, contratar Pix mensal, publicar a unidade e conferir no Asaas a primeira data e a regularização. O perfil de produção mantém a flag desligada.
4. Na visita, preparar um QR real, uma placa quando aplicável e os aparelhos do salão, da cozinha e do caixa. Realizar dois atendimentos na mesma mesa, com pedidos simultâneos, uma interrupção de rede, recebimentos parciais, fechamento e reimpressão. Conferir os números em **Relatórios**. Se o restaurante usar NFC, verificar o QR antes e depois de vincular a placa e repetir a leitura nos aparelhos reais.
5. Concluir a revisão jurídica e fiscal e registrar a autorização do piloto e o responsável por incidentes. Confirmar o processo de emissão fiscal do restaurante e a contingência para pedidos e pagamentos quando houver indisponibilidade. Usar o [checklist de aceite](CHECKLIST_PILOTO.md).

## Ordem da avaliação anterior

| Ordem | Prioridade | Trabalho | Evidência de saída |
| --- | --- | --- | --- |
| 1 | P0 | Regressão de sessão, pedidos, produção, atendimento e contas em PostgreSQL descartável. Confirmar negativa entre empresas e unidades. | Relatório pytest, com identificação dos cenários de concorrência. |
| 2 | P0 | Exercitar fanout, reconexão, isolamento e revogação no transporte nativo. | Evento de pedido em dois processos independentes e recuperação do estado. |
| 3 | P1 | Validar checkout limpo, builds, TypeScript, Python, migrações e navegador com CI. | Execução GitHub Actions no commit candidato, artefatos e saídas dos testes. |
| 4 | P1 | Ensaiar no host de staging TLS, WSS, mídia privada, restauração e alertas. | Logs de verificações, restauração em banco separado e mensuração de RPO e RTO. |
| 5 | P1 | Completar roteiro do restaurante com operação e tag reais. | [Checklist do piloto](CHECKLIST_PILOTO.md) e registro de aprovações. |
| 6 | P2 | Homologar contratação e entrega comercial e aprovar site e documentos. | Evidência Sandbox, revisão profissional e autorizações registradas. |

O provisionamento manual permite exercitar a operação do restaurante. A habilitação de contratação, cobrança e expedição segue uma homologação própria.
