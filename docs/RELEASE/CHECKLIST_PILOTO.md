# Aceite do piloto assistido

- [ ] Repetir em navegador a jornada da conta nova com `VITE_TAPSERVE_APP_ORIGIN` apontando para homologação e e-mail real de teste. Verificar saída e retomada sem duplicar conta, empresa ou assinatura.
- [ ] Aprovar o perfil digital antes de habilitar `TAPSERVE_DIGITAL_PILOT_ENABLED` em instalação isolada. No Asaas Sandbox, confirmar vencimento após um mês, estado anterior à publicação, cancelamento antes da ativação e regularização após atraso.
- [ ] Validar QR do ponto antes e depois de vincular uma placa. Conferir leitura real, revogação restrita à placa e abertura de nova ocupação na mesma mesa.
- [ ] Conferir a notinha do expediente e a reimpressão no histórico em papel de 58 mm, 80 mm ou no formato utilizado pelo restaurante. Conferir totais após pagamentos parciais e manter o documento fiscal no processo homologado do restaurante.
- [ ] Em **Relatórios**, consultar a unidade selecionada e comparar contas fechadas, consumo, recebimentos, cancelamentos e saldo aberto usando períodos conhecidos. Validar fuso horário da unidade e negativa de acesso para perfis operacionais sem permissão.
- [ ] Identificar commit e artefatos, manter versão anterior acessível e registrar migrations pendentes.
- [ ] CI verde com build e E2E. Exercitar login, logout, permissões e isolamento com duas empresas e duas unidades.
- [ ] Em staging, abrir uma mesa em dois navegadores, admitir dispositivos, enviar pedidos simultâneos e confirmar uma ocupação e um lote por chave. Acompanhar cozinha, entrega, chamado, fechamento, revogação e reutilização da mesa.
- [ ] Confirmar WSS em processos distintos para cliente, atendente e cozinha. Interromper conexão, reconectar, conferir estado, ausência de duplicidade e revogação de sessão.
- [ ] Gravar e ler o NDEF real em dispositivos usados no restaurante. Verificar tag sem vínculo, vínculo autorizado, revogação, substituição e unidade inativa.
- [ ] Verificar domínio, certificado, proxy, horário, permissões do volume, integridade do backup, restauração completa separada e alerta recebido.
- [ ] Identificar responsável operacional, procedimento de contingência para pedidos, acesso ao suporte e processo de incidente e privacidade.
- [ ] Registrar perfil do piloto. No perfil comercial, confirmar Asaas e Melhor Envio Sandbox e evidência de ativação, D+7/D+8, pagamento, cancelamento e estorno.

O status da landing, os documentos públicos e os canais do proprietário seguem [checklist de lançamento](../site/OWNER_CHECKLIST.md).
