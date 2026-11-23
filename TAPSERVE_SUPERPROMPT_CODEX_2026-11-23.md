# SUPERPROMPT CODEX — IMPLEMENTAÇÃO INTEGRAL DA CONTRATAÇÃO, ASSINATURA, NFC, LOGÍSTICA E VENDAS PRESENCIAIS DO TAPSERVE

Você é o engenheiro líder responsável por IMPLEMENTAR, no repositório existente do TapServe, a reformulação completa de contratação e operações comerciais descrita abaixo. Isto é uma MISSÃO DE IMPLEMENTAÇÃO, não um pedido de arquitetura conceitual, diagnóstico isolado, checklist sem código ou protótipo. **Modifique os arquivos necessários, crie as migrações, desenvolva as telas e endpoints, escreva os testes, execute o que for possível e entregue o relatório final.** Não encerre após apresentar plano; trabalhe de forma incremental até concluir o que puder de verdade.

## 0. Instrução decisiva: integrações completas agora; credenciais depois

- **Implemente desde já os conectores de Asaas e Melhor Envio**, o código de integração, contratos de serviços, estados, filas, handlers, callbacks OAuth, verificação de webhooks, rotinas de reconciliação, UIs e testes; não espere o fundador fornecer API keys, Client ID, Client Secret, token ou webhook URL.
- Reaproveite o Asaas já existente. Não crie um segundo sistema de billing nem destrua os fluxos que foram homologados no Sandbox.
- Leia a documentação oficial atualizada e implemente de acordo com capacidades reais da API, distinguindo Sandbox e produção. **Jamais invente endpoint, payload, token, escopo OAuth, comportamento de cobrança, confirmação de entrega ou autorização de Pix.** Se uma capacidade depender de habilitação na conta, implemente a estrutura e deixe a função desabilitada de forma segura até estar disponível.
- Prepare `.env.example` COMPLETO, sem valores secretos, e um arquivo `docs/INTEGRACOES_TAPSERVE.md` com uma tabela: variável exata -> finalidade -> onde obtê-la -> Sandbox/produção -> obrigatoriedade -> URL/callback relacionada -> como testar. Ao final, relate **precisamente quais chaves, tokens, credenciais, URLs e habilitações externas ainda faltam**, já com o código finalizado. Não peça essas credenciais agora. Não exponha segredos no código, nos logs, no Git ou no frontend.
- Parâmetros de negócio não secretos, como preço da plaquinha, endereço remetente, peso e dimensões dos pacotes, devem ser configuráveis no `/platform`, com RBAC, validação e auditoria. Apenas segredos e parâmetros operacionais sensíveis vão em ambiente/secret manager.
- **Regra de segurança:** mocks/fakes e cotações sintéticas só em DEV/QA/testes; em produção, se integração não estiver funcional, mostre estado indisponível e bloqueie a ação correspondente. Nunca confirme pagamento, entrega ou ativação a partir de simulações.
- Integração “implementada” não significa “produção liberada”: não alegue homologação de pagamentos reais, OAuth de provedor, credenciamento de tokenização, Pix Automático, frete real ou gravação física NFC quando ainda não ocorreram.

## 1. Leia e preserve o sistema real antes de editar

Inspecione rotas, serviços, modelos, migrações e testes existentes: Django/DRF/PostgreSQL e React/Vite/TypeScript (confirme no repositório), autenticação de e-mail/Google, cadastro, `/admin`, `/platform`, ServicePoint/mesas, NFC, multiempresa/multiunidade, permissões, isolamento de tenant, checkout e billing Asaas, reconciliação manual, processamento de webhooks e `run_billing`/workers. Não imponha nomes de modelos ou caminhos hipotéticos se já houver equivalentes.

Contexto conhecido, sujeito à verificação real do repositório: DEV backend 8004 e frontend 5177; QA backend 8003 e frontend 5176; integração Asaas Sandbox existente com endpoint `/api/v1/billing/webhooks/asaas/`; algumas assinaturas antigas/testes podem existir. Verifique isso antes de reutilizar rotas. Preserve verificação de e-mail, recuperação, MFA, login Google, staff PIN/permissões e UX de mobile. Não reintroduza página de “Faturamento” no `/admin` que foi removida; use a área de assinatura/configuração apropriada.

Faça inventário do que já existe, defina mudanças incrementais e, em seguida, IMPLEMENTE. Crie migrações não destrutivas, preservação de dados e testes de regressão. **Não migre nem cobre assinaturas legadas de maneira automática**; mantenha tratamento explícito de contratos antigos e plano de migração documentado, sem cobrar clientes ou testes antigos indevidamente.

## 2. Contrato comercial definitivo

| Plano | Mensalidade | Unidades máximas | Mesas incluídas (soma das unidades) |
|---|---:|---:|---:|
| Inicial | R$ 159,90 | 1 | 60 |
| Comercial | R$ 229,90 | 5 | 250 |
| Profissional | R$ 449,90 | 15 | 825 |

- Destacar **Comercial** com selo **“Mais usado”** na seleção de planos.
- **20 mesas adicionais = R$ 59,90/mês por bloco**, na mesma assinatura; não amplia o limite de unidades. Validar de forma consistente backend e frontend. O total de mesas é compartilhado; não fixar 50/55 mesas por filial. Mesas físicas adquiridas não devem ser confundidas com capacidade máxima do plano.
- Preço unitário físico das plaquinhas NFC: **ainda não definido**. Criar no `/platform` campo monetário editável, inicialmente não configurado; nunca colocar R$ 12, R$ 19,90 ou qualquer valor de produção inventado. Preço e mudanças com auditoria; salvar snapshot por pedido.
- Frete de entrega convencional: calculado a partir do CEP real, origem, serviço, peso, dimensões, valor declarado quando exigido, embalagem e tarifas do provider. Não assumir valor zero silenciosamente.
- Uma assinatura por **empresa**, com ativação separada por **unidade**. Não multiplicar assinaturas por filial.
- Pagamento inicial online: **somente valor das plaquinhas + frete aplicável**, jamais primeira mensalidade. A compra física e a recorrência mensal têm objetos financeiros separados.
- Primeira mensalidade da empresa: **um mês de calendário depois da ativação efetiva da primeira unidade**, seja ativada pelo botão, pela entrega confirmada pela transportadora ou por entrega presencial verificada. As próximas unidades compartilham o mesmo plano e a mesma data de cobrança, sem gerar novo teste grátis ou redefinir vencimento.
- Vencimento com inadimplência: **sete dias corridos de tolerância**; suspender operações a partir do oitavo dia se houver débito vencido e não quitado, após conferir os dados financeiros; reabilitar após confirmação da regularização.
- Após cancelamento normal da assinatura, as plaquinhas compradas ficam com o cliente, mas seu acesso NFC operacional cessa; sem reembolso automático de placas fora de hipóteses legais/contratuais aplicáveis. Permitir devolução/reembolso quando cabível (arrependimento, defeitos, erro/não entrega etc.).

## 3. DOIS canais no mesmo cadastro — online e presencial

**Canal A — Entrega por transportadora:** o proprietário cria conta ou usa Google, cadastra estabelecimento e unidades, escolhe plano + blocos de mesas, informa mesas/plaquinhas por unidade, declara método futuro de pagamento da assinatura, escolhe **“Entrega no endereço”**, fornece destinatário/CEP/endereços por remessa, recebe cotações e paga só placas + frete. Após confirmação financeira real, a ordem aparece em `/platform` para gravação, numeração, conferência, geração de etiqueta, envio e acompanhamento da entrega.

**Canal B — Recebimento por representante TapServe:** o MESMO cliente usa o MESMO cadastro e escolhe o MESMO plano, porém seleciona **“Recebimento por representante TapServe”** e informa código válido fornecido por representante autenticado. Esta opção **dispensa o checkout CONVENCIONAL das plaquinhas e dispensa o frete**, NÃO dispensa registro do fornecimento físico nem presume gratuidade ou pagamento. Uma solicitação de placas/estoque/instalação aparece no `/platform`, associada ao representante. O preço devido, a condição comercial (paga, a pagar, bonificada/aprovada) e eventual quitação precisam de registro rastreável. Preferir cobrança avulsa Asaas quando cabível, inclusive Pix/cartão; se houver recebimento presencial por outro meio, usar fluxo de comprovação e aprovação de operador financeiro autorizado, sem o representante poder marcar unilateralmente “pago”. Sem valor definido/condição especial aprovada, não liberar operação nem classificar fornecimento como grátis.

**Conciliação entre canais:** selecionar representante NÃO cobra a primeira mensalidade antes da ativação; “concluir contratação da assinatura” significa firmar condições, autorização futura e dados de cobrança, sem débito mensal imediato. A modalidade de representante não modifica plano, data âncora ou inadimplência.

**A opção presencial não é uma conta paralela, não exige criação de assinatura diferente e não é um atalho no sistema financeiro.** Representantes podem levar estoque de tags genéricas pré-gravadas, ainda sem vínculo definitivo, e vinculá-las às mesas na visita.

## 4. Cadastro, checkout e consentimentos

- Aproveite cadastro existente, Google/e-mail, etapas, máscaras, mensagens personalizadas, verificação, acessibilidade, responsividade e prevenção de teclado mobile cobrindo campos.
- Campos: dados da empresa e responsável; nome/telefone do destinatário; endereço completo para entrega convencional (CEP, logradouro, número, bairro, complemento, cidade, UF, país), separado de dados fiscais; unidades múltiplas, com endereços diferentes; quantidade de mesas/plaquinhas por unidade e blocos adicionais.
- Exibir no resumo **“A pagar agora”** (placas + fretes, ou a condição presencial claramente identificada) separado de **“Mensalidade futura”** (plano + adicionais), incluindo data relativa ao primeiro dia de ativação e informação de que entrega confirmada pode ativar automaticamente a respectiva unidade.
- O cliente escolhe forma de pagamento **da compra física** quando aplicável e, separadamente, **da recorrência futura**. Cartão pode ser recorrente se consentido e tokenizado no gateway; Pix Automático somente com autorização bancária efetiva, conta habilitada e fluxo API suportado; Pix comum é cobrança mensal **manual**, sem prometer débito automático. Informar isso no checkout e registrar consentimentos e versão dos termos.
- Para cartão recorrente, implementar tokenização sem cobrança imediata se suportada/habilitada; usar abordagem oficial do Asaas e HTTPS. Nunca armazenar PAN/CVV; nunca reutilizar automaticamente cartão do pagamento físico como autorização da assinatura sem consentimento válido.
- Se credenciais ou elegibilidade do Pix Automático estiverem ausentes, desabilitar com explicação e manter fallback de Pix mensal manual **somente se o cliente aceitar claramente**. Nenhuma recorrência automática sem mandato válido.
- Criar contrato local de futura assinatura com método escolhido e status das autorizações, sem emitir primeira mensalidade na compra física. Criar/provisionar a assinatura remota no primeiro evento legítimo de ativação, usando a data de primeira cobrança apropriada e prevenção de duplicação; se provider exigir etapa técnica antecipada, respeitar suas regras sem debitar antes. Se falhar, estado pendente de sincronização e reconciliação segura; não declarar operação financeira ativa sem consistência.
- Para compra online, pagamento do pedido físico precisa estar confirmado por webhook autenticado ou consulta/conciliação Asaas antes de entrar em produção/envio. Não confiar em redirect de checkout, botão ou screenshot do cliente.
- Não bloquear todo o produto em “assinatura não paga” enquanto ele prepara o estabelecimento após pagar fisicamente: separar modo `PREPARACAO` de operação produtiva real. Entretanto, cliente com pagamento inicial pendente não recebe liberação indevida de áreas pagas.

## 5. Códigos de representantes — 15 minutos, uso único, seguros

Implementar em `/platform` gestão de representantes, permissões mínimas e códigos individuais. Representante precisa autenticar-se com papel/escopo próprio; não deve receber permissões financeiras ou administração global por padrão.

- Geração por representante autenticado (ou superior) usando CSPRNG; código legível e seguro, sem sequência previsível; TTL **15 minutos para apresentação/validação**, NÃO para pagar ou finalizar instalação.
- Código vinculado ao representante; idealmente à oportunidade/empresa quando existir. Proteger contra uso em outra empresa/conta após reserva.
- Estados: `AVAILABLE`, `RESERVED`, `USED`, `EXPIRED`, `REVOKED`; campos auditoria, expiração, escopo e limite de tentativas. Persistir hash do código quando viável, exibir plaintext uma só vez, validar SOMENTE backend, rate limit IP/usuário e não vazar existência de códigos.
- **Validação/reserva atômica:** um código só pode ficar associado a UMA contratação. Validar 15 minutos, vincular à contratação e consumir definitivamente no momento de conclusão efetiva; se checkout falha, permitir retomar a MESMA contratação com reserva existente sem liberar uso em outra conta. Reserva possui TTL próprio, configurável de forma segura, e limpeza periódica; código não se torna reutilizável por outra contratação após consumo. Evitar dupla reserva concorrente com locks/constraints transacionais.
- Permitir revogação, expiração, visualização auditada e histórico; UI clara para inválido/expirado/usado/revogado. Reprocessamento/idempotência não cria nova solicitação física.
- A simples validação do código **NÃO** ativa unidade, não comprova entrega e não confirma pagamento.

## 6. `/platform`: solicitações, estoque, produção física, representantes

Criar telas reais completas, consistentes com o design TapServe, com permissões e ações funcionais:

1. **Configurações comerciais:** preço unitário NFC (valor não preenchido até fundador configurar), blocos de mesas, parâmetros não secretos de envio, endereços/remetente, peso e dimensões de embalagem, fornecedores, política de validação; histórico de alteração. Planos contratados não devem ser recalculados retroativamente.
2. **Representantes:** criar/desativar representantes, gerar/revogar/consultar autorizações temporárias, oportunidades vinculadas, pedidos presenciais, entrega, estoque alocado e auditoria; preparado para futura gestão de comissões, mas não inventar política de comissão agora.
3. **Pedidos de plaquinhas:** lista, detalhe, filtros, preço snapshots, unidades/mesas, pagamentos, tipo de recebimento, endereço, remessa, histórico, reclamações, ações e status persistidos.
4. **Estoque NFC:** cadastro/importação de lotes, código interno único, disponibilidade, alocação a representante, reserva, transferência, gravação/teste, perda, defeito, devolução, revogação e reposição. Evitar que estoque seja alocado duas vezes.
5. **Produção NFC:** geração de URL/token aleatório, lista de gravação e números de mesas, associação por unidade/mesa, etapa “gravada”, “testada”, “numerada”, “embalada”. Para entrega online, plaquinhas devem sair **numeradas e já associadas às mesas**. Para presencial, o representante pode levar estoque pré-gravado genérico e vincular na visita.
6. **Logística:** cotações, etiqueta, rastreamento, eventos, entregas parciais, divergências, remessas para múltiplos endereços, devolução/reembolso e contestação de entrega.
7. **Financeiro operacional:** cobranças físicas e assinaturas, conciliação pendente, webhook não processado, autorização recorrente pendente, inadimplência, solicitação de reembolso, auditoria e correções restritas.

Preços monetários com `Decimal`/centavos exatos. Toda mudança de configuração deve criar trilha: ator, data, antes/depois, motivo quando sensível. Não expor dados fiscais/contatos de clientes a representantes sem justificativa/permissão.

## 7. Tags NFC, leitura em celular e segurança das mesas

- Cada tag: ID interno, token/URL opaco aleatório de alta entropia, estado físico, empresa/unidade/mesa ou `UNASSIGNED`, lote, representante em posse, estado de gravação/teste, revogação/substituição e histórico.
- Não usar ID de mesa ou empresa previsível na URL; não usar UID NFC físico como único segredo de segurança; token revogável, vínculo exclusivo, constraints. Revogar tag extraviada/substituída imediatamente.
- Para entrega presencial, implementar interface em `/platform` utilizável em celular com fluxo: abrir pedido -> escolher mesa -> ler/identificar placa -> confirmar vínculo -> verificar -> repetir. Se Web NFC disponível em navegador/ambiente compatível, oferecer leitura; caso contrário, fallback confiável de digitação/escaneamento de identificador físico de inventário ou leitura de URL/registro já gerado, sem presumir Web NFC no iPhone/Safari. **Não acrescentar QR Code às plaquinhas de cliente**; se usar etiquetas de estoque, não as confunda com interface final do produto.
- A gravação NFC real depende de hardware/dispositivo: implementar geração de payload, fila de produção, modo de gravação onde houver suporte, teste e confirmação; não fingir que um browser desktop não compatível gravou tags.
- NFC de empresa com assinatura suspensa/cancelada, ou unidade `NOT_ACTIVE`, **não abre cardápio funcional, não inicia sessão, não cria pedido, não permite chamar garçom ou pagar**. Mostrar só página neutra de indisponibilidade/404, sem vazar estabelecimento, mesa ou IDs. Validar SEMPRE no backend, incluindo APIs, WebSockets, sessões pré-existentes e tarefas; não apenas no React.
- Preservar regras de segurança existentes (tokens de acesso, sessões, rate limiting, revogação, logs, limite de dispositivos etc.), sem introduzir autorização manual por atendente em cada cliente. Token NFC não é prova infalível de presença física; não declarar segurança perfeita.

## 8. Ativação individual da unidade; assinatura única da empresa

- Unidade é independente: `PREPARING`, `AWAITING_DELIVERY`, `READY_TO_ACTIVATE`, `ACTIVE`, `DELIVERY_DISPUTED` ou nomenclatura alinhada ao banco existente. Assinatura da empresa possui status independente (`PENDING_FIRST_ACTIVATION`, `TRIAL_ACTIVE`, `ACTIVE`, `PAST_DUE`, `SUSPENDED`, `CANCELLED` etc.). Não misturar status físicos e financeiros em um único booleano.
- Após compra física confirmada/condição presencial aprovada, `/admin` libera configuração (produtos, cardápio, equipe, mesas já cadastradas, permissões etc.), mas bloqueia pedidos REAIS até unidade ativa e conta sem suspensão.
- Barra/CTA **“Ativar TapServe”** permanece fixa no rodapé responsivo do painel de cada unidade ainda inativa, sem cobrir conteúdo ou teclado mobile. Mostrar status da entrega e explicar que a ativação inicia a contagem até a primeira mensalidade. Exigir confirmação explícita de recebimento físico, dados da unidade e data financeira; prevenir clique acidental. Desaparece após ativação. Manter possibilidade de navegação/configuração antes da ativação.
- **Ativação automática:** ao receber evento **autenticado e verificado** da transportadora marcando a REMESSA correspondente como `DELIVERED`, atualizar entrega e ativar SOMENTE a unidade atendida, desde que pré-requisitos financeiros/contratuais/NFC estejam satisfeitos. Para remessas parciais, esperar todas as placas indispensáveis à unidade, ou aprovação explícita de ativação parcial pelo responsável, com registro. Uma entrega contestada ou inconsistente deve impedir ativação automática pendente de revisão.
- **Ativação manual antecipada:** dono da unidade pode ativar depois de receber placas mesmo antes do rastreio atualizar. Validar permissões e pré-requisitos; salvar evidência/declaracão. Se o rastreio chegar dias depois, evento idempotente não altera data nem cria cobrança duplicada.
- **Presencial:** ativação após entrega/instalação verificada, confirmação do cliente e quitação/condição física aprovada; NÃO por simples código de representante. O representante não pode ativar unidade/assinatura arbitrariamente sem prova ou autorização; se realizar ação em nome do cliente, requer comprovação e auditoria.
- A primeira unidade ativada define, atomicamente, `company.first_activated_at`, vencimento da primeira mensalidade `+1 mês de calendário` no fuso `America/Sao_Paulo`, e cria/provisiona exatamente UMA assinatura Asaas para a empresa. As unidades ativadas depois não mudam assinatura, preço, vencimento nem renovação. Tratar 29, 30, 31, fevereiro/ano bissexto/horário de verão conforme comportamento real do provedor e documentar regra.
- Proteger concorrência: ativação do botão e webhook no mesmo instante deve produzir uma ativação, uma data âncora e uma assinatura. Persistência atômica + idempotency keys/outbox + retries reconciliados.
- Se provisionamento Asaas falhar, registrar pendência recuperável e bloquear somente ações que exijam contrato financeiro efetivado, evitando ativação falsa ou cobrança ausente; reparar por job idempotente sem duplicar assinatura.
- **Falsa entrega:** cliente pode abrir “Não recebi minhas plaquinhas”; registrar evidência e enviar para revisão no `/platform`. Se já ativado automaticamente por status incorreto, permitir contestação e pausa/correção financeira auditada sem inventar estorno automático; não eliminar provas ou indiscriminadamente reescrever data âncora. Ao corrigir, aplicar regra explícita documentada e notificar cliente.

## 9. Asaas — cobrança física, assinatura futura e eventos

Reaproveitar serviços/credenciais/webhook Asaas já existentes e atualizar de forma segura:

**Pagamento físico online:** cobrança avulsa por Pix (QR Code e copia-e-cola) e cartão; webhook autenticado + conciliação marcam pedido `PAID`. Pagamento de placas não é mensalidade e não ativa unidade sozinho. Cobranças duplicadas proibidas.

**Fornecimento presencial:** não cobrar frete; não criar cobrança física online automática se modalidade foi autorizada; MAS manter pedido físico e tratamento financeiro: pagamento Asaas avulso separado quando aplicável, condição comercial bonificada aprovada explicitamente ou confirmação financeira verificada por pessoal autorizado. Registrar origem, valor, recebimento, comprovante/sinalização e auditoria. Nenhum representante dá baixa sozinho.

**Assinatura:** registrar método futuro no contrato e autorizações, mas primeira cobrança só vence 1 mês após primeira ativação. Criar assinatura no Asaas com `nextDueDate` e `cycle` corretos, preservando isolamento de ambiente; valores = plano + blocos recorrentes. Manter processamento e reconciliação de `payment`, `subscription`, `customer` e correlação com empresa. Não criar uma assinatura por unidade. Não cobrar assinatura no ato de compra física.

**Cartão:** autorizar tokenização sem cobrança agora, usando rota e habilitação oficial (ou fluxo hosted seguro suportado) e guardar apenas identificador/token do provedor e metadados não sensíveis; jamais PAN/CVV. Se indisponível, pedir método alternativo/regularização antes da ativação, sem falsa promessa de débito futuro garantido.

**Pix:** Pix mensal comum exige ação humana para pagar, mesmo que sistema envie aviso. **Pix Automático** requer elegibilidade da conta Asaas, autorização bancária ACTIVE do pagador e lifecycle oficial da autorização; implementar criação/consulta/webhook e atualização/cancelamento, com feature gating e fallback manual claramente aceito. A API do Asaas tem modalidades de oferta Pix Automático para assinaturas elegíveis; ler documentação atual, não inferir que “selecionar PIX” cria mandato ativo.

**Webhooks:** assinatura/token de autenticação específico de webhook (não a API key), validação do header exigido pelo Asaas, autenticação e persistência do evento bruto de forma protegida, deduplicação por event ID, consumidor assíncrono, ordem variável/replay, retry, dead-letter/alerta, relatórios e reconciliação pelo provedor. Nunca considerar redirecionamento do checkout confirmação de pagamento. Usar job para conferir cobranças pendentes antes da suspensão.

**Inadimplência:** em vencimento D, notificar; D+1 até D+7 manter operação com avisos; a partir de D+8 suspender operações de TODAS unidades se cobrança ainda não confirmada como quitada. Bloquear novas sessões/pedidos na API, preservando acesso mínimo para pagar, suporte e exportação de dados conforme política; não apagar produtos/mesas. Pagamento posterior confirma pelo Asaas e reabilita automaticamente. Não reiniciar ciclo nem dar novo mês grátis com reativação financeira. Tentar evitar falso bloqueio por atraso de webhook com consulta de estado na API; se provedor inacessível, aplicar estado conservador e registrar pendência.

**Cancelamento:** cancelar recorrência e agendamentos futuros de maneira consistente com contrato, sem cobrar após data efetiva, reconciliar pendências e impedir operação NFC após encerramento. Prover recuperação segura de falhas no provedor; não afirmar cancelamento financeiro final sem confirmação.

## 10. Melhor Envio — integração completa preparada para preencher chaves depois

Implemente provider real desacoplado de logística, preferencialmente Melhor Envio, com:

1. configuração OAuth2 (Client ID, Client Secret, redirect/callback, escopos mínimos, autorização e renovação segura de tokens; segredos só backend);
2. cotação por CEP + origem + destino + volumes/pesos/dimensões + escolha/validação de serviço;
3. fluxo efetivo de geração/compra de etiquetas quando permitido, impressão/obtenção, tracking, comprovantes e status;
4. captura de remessas, diversas unidades/endereços, eventos de entrega, status de embalagem, tentativas e devoluções;
5. endpoint de webhook do Melhor Envio com validação da assinatura `X-ME-Signature` por HMAC-SHA256 usando o secret previsto na documentação, comparação em tempo constante, deduplicação/idempotência, auditoria e retries;
6. conciliação/polling da etiqueta para perda de evento, reconciliando provedores sem tratar qualquer status textual arbitrário como “entregue”.

Não hardcodar URLs de produção do domínio TapServe. Criar rotas no repositório e gerar documentação com a URL pública exata (padrão HTTPS) e instruções de cadastrar nos consoles. Não assumir que webhooks funcionam para etiquetas emitidas fora do aplicativo integrado; validar o escopo. Configurar `/platform` para origem, características da embalagem e serviços aceitos. Sem OAuth credenciado, os endpoints e serviços ficam implementados, mas checkout de envio real exige cotação válida; não colocar frete zero nem liberar pagamento com valor falso.

Se acesso à documentação ou API não estiver disponível, NÃO inventar resposta. Implementar contrato/adaptador, testes de contrato e estado bloqueado seguro, registrando dependência precisa, mas concluir as demais funcionalidades.

## 11. Entrega física, entrega presencial e exceções

- Criar remessas `Shipment` ligadas a pedidos/unidades e seus itens/tags; status e histórico; etiquetas, rastreio e IDs externos. Online: entrega confirmada pelo Melhor Envio (com prova/consultas). Presencial: termo/aceite eletrônico autenticado pelo cliente e registro do representante, datas, tag IDs, quantidade, unidade, geografia apenas quando necessária e com minimização de LGPD.
- Entrega parcial não presume pedido completo nem ativa unidade incompleta por acidente. Suportar plaquinhas danificadas, faltantes, troca de remessa, erro de endereço, extravio, devolução à origem, instalação posterior, divergência de mesa, cancelamento e contestação.
- Um operador de `/platform` com permissão específica pode corrigir status após verificar comprovantes, informando motivo, documentos/evidências e trilha de auditoria. Representante não pode forjar entrega ou quitação que ativa faturamento sem controle independente.
- Eventos de entrega fora de ordem, repetidos e atrasados não criam novas ativações, nem atualizam vencimento da empresa; cada tag/remessa precisa guardar relação com unidade certa.

## 12. Cancelamento, devolução, reembolso e garantia

- Implementar solicitação pelo cliente, acompanhamento no admin e tratamento no `/platform`: arrependimento legal quando aplicável, defeito, mercadoria divergente, não entregue, envio incompleto, arrependimento fora de prazo com análise, reenvio/troca e reembolso.
- Preservar direitos legais aplicáveis à compra remota e à relação de consumo, incluindo avaliação do CDC em compras B2B quando couber. Não criar cláusula absoluta “nunca devolvemos dinheiro”, nem negar automaticamente direitos por a plaquinha ser personalizada. Termos/política com revisão jurídica antes de produção.
- Quando cancelamento for somente do SaaS, cliente pode manter placas já adquiridas; interromper novas cobranças conforme contrato, revogar funcionamento dos links sem apagar dados financeiros/auditoria.
- Em devoluções válidas: identificar tags afetadas, emitir orientação de retorno e rastreio reverso quando aplicável, conferir recebimento físico, registrar autorização e execução real de estorno/refund no Asaas (não confundir ‘aprovado internamente’ com dinheiro devolvido), revogar NFC e corrigir estados financeiros/contrato. Não apagar registros contábeis.
- Preparar campos/estados para documentação fiscal, sem inventar emissão fiscal; registrar pendências de contador e política final.

## 13. UI/UX, design e acesso

**Checkout:** mesmo wizard do TapServe para online e presencial, etapa de entrega com duas opções; código só na opção de representante; formulário de CEP/endereço e cotação só no online; resumo duplo “hoje” versus “futuro”; Comercial “Mais usado”; telas para tokenização/Pix, QR/copia-e-cola de PIX DE PAGAMENTO (não QR nas plaquinhas NFC), falhas e retomada de contratação; links legais e consentimentos.

**`/admin`:** após pagamento físico regularizado, tudo para preparar (cardápio, produtos, equipes, mesas numeradas por unidade, configurações); status e rastreio, barra fixa “Ativar TapServe” da unidade, informações sobre entrega automática, data da primeira mensalidade e assinatura única, mensagens de autorização Pix/cartão, avisos D+1..D+7 e tela D+8 para pagamento, solicitação de reposição/devolução/contestações. Barra mobile não pode cobrir input nem controles. Não recriar página de faturamento removida intencionalmente.

**`/platform`:** áreas de representantes/códigos, pedidos, estoque/produção/gravação de placas, entrega por representante, logística Melhor Envio, preço de plaquinhas, atendimento de casos, ativação/auditoria, estado financeiro, integrações e painel de pendências. Respeitar design existente TapServe (#111111, #FFFFFF, #F5F5F3, #E5A62B), responsividade e padrões de navegação, sem componentes improvisados nem interface só mock.

**RBAC:** dono da empresa só vê sua empresa/unidades; representante só as operações permitidas/atribuídas; operadores financeiros aprovam pagamentos físicos/estornos; operadores de estoque gerenciam tags; platform superadmin com auditoria; equipe da unidade tem permissões existentes. Não expor PII/segredos em logs/retornos públicos. Usar proteção CSRF/auth/limites/rate limiting já presentes.

## 14. Modelagem e estados — não duplicar modelos existentes

Ajuste nomes à arquitetura real. Possíveis entidades: `CommercialSettings`, `Plan`, `PlanAddOn`, `CompanySubscription`, `PaymentMethodAuthorization`, `UnitActivation`, `Representative`, `RepresentativeAuthorizationCode`, `PhysicalOrder`, `PhysicalOrderItem`, `PaymentAllocation`, `NFCTag`, `InventoryBatch`, `InventoryTransfer`, `TagAssignment`, `ShippingAddress`, `Shipment`, `ShipmentEvent`, `DeliveryConfirmation`, `DeliveryDispute`, `ReturnRequest`, `Refund`, `IntegrationEvent`, `OutboxEvent`, `AuditLog`.

Restrições transacionais: uma assinatura corrente por empresa, ativação idempotente por unidade, código de representante consumível uma vez, tag vinculada no máximo a uma mesa ativa, integridade pedido-item-tag-unidade, status/event ID externo únicos, snapshots de preço, separação pedido físico/assinatura, concorrência protegida com locks PostgreSQL, Decimal monetário, limites de plano no banco/regra de domínio, escopo multi-tenant, timestamps em UTC e datas de cobrança interpretadas no Brasil. Events/outbox para efeitos externos e retentativas.

Não misturar “pagou placas”, “aceitou recorrência”, “recebeu placas”, “ativou unidade”, “assinatura em cobrança” e “mensalidade quitada” em um campo só. Um código presencial não é assinatura. Uma cotação não é etiqueta comprada. Webhook recebido não é automaticamente evento confiável antes de verificação. Autorização bancária não é pagamento. Código de rastreio não é prova irrevogável de entrega.

## 15. Testes completos, cenários obrigatórios e migrações

**Obrigatório executar testes reais disponíveis, não apenas escrever.** Cobrir no mínimo:

- Plano Inicial 1/60, Comercial 5/250, Profissional 15/825, adicionais +20/R$59,90, limites compartilhados e tentativas de burlar pela API; copy “Mais usado”.
- Preço NFC ausente bloqueia novo checkout online; preço definido em `/platform`, snapshot de compra imutável depois; quantidades, arredondamento de centavos e fretes separados.
- Online: cadastro -> pagamento físico Pix/cartão -> webhook duplicado -> pedido uma vez -> preparação -> plaquinhas numeradas -> etiqueta/rastreio -> entrega verificada -> ativação só da unidade correta -> primeira mensalidade no mês seguinte.
- Presencial: autorização 15 min, código inválido, expiração, revogação, uso único, reserva concorrente, consumo atômico, retomar checkout falhado, mesma empresa/contratação, não criar pedidos duplicados; sem checkout convencional/frete, mas condição física aprovada/quitada antes de operação; rep não consegue inventar pagamento.
- Estoque genérico transportado por representante, leitura em dispositivo compatível, fallback manual em iOS/navegador sem Web NFC, vínculo mesa correto, tentativa de reassociar tag, transferência/roubo/revogação, entrega parcial e confirmação pelo cliente.
- Admin pode configurar pré-ativação; ninguém consegue fazer pedido real via link NFC ou API enquanto unidade não ativa; conta suspensa bloqueia todas as unidades mesmo com sessão de mesa antiga; não há autorização manual de atendente por visitante.
- Manual antes de webhook, webhook antes do manual, ambos simultâneos, webhook duplicado ou falsificado, falso entregue contestado, múltiplas unidades e remessas, ativação subsequente não gera nova assinatura nem muda vencimento.
- Asaas: autorização cartão vs pagamento físico, futuro `nextDueDate`, Pix normal ≠ Pix Automático, mandato ativo/inativo, elegibilidade, eventos fora de ordem/duplicados e perda de webhook, conciliação, cobrança negada e recuperada.
- Tempo: virada de mês/ano, 29/30/31, fevereiro bissexto, fuso America/Sao_Paulo; D+7 mantém acesso e D+8 bloqueia; pagamento confirmado desbloqueia sem “novo mês grátis”.
- Cancelamento, arrependimento/devolução, estorno parcial/total, NFC devolvido revogado, sem dupla restituição, permanência das plaquinhas em cancelamento simples, permissões indevidas e isolamento de tenant.
- Mais de uma unidade com endereços diferentes, compra de placa adicional, nova unidade após início da assinatura, mudança de plano/adicionais sem prorrata inventada, assinaturas legadas inalteradas.
- Frontend mobile/desktop e acessibilidade; testes E2E com Playwright/browser se o ambiente permitir, sem mentir sobre testes que não executaram.

**Testes de integração** podem usar clientes fake, fixtures e Sandbox; nunca realizar cobrança real ou envio físico durante desenvolvimento. Validar migrações com PostgreSQL; documentar comandos, resultados e limitações.

## 16. Ordem de execução e definição de pronto

Fase 1: mapear sistema atual, documentar decisões reais de arquitetura, preparar backup/migração segura e atualizar planos/limites/configuração de preço.

Fase 2: modelos físicos, checkout unificado, entrega online vs representante, termos/consentimento, códigos de 15 minutos e RBAC.

Fase 3: Asaas pagamento físico + tokenização/mandatos + criação de assinatura futura, webhooks, reconciliação, inadimplência.

Fase 4: estoque, produção, pré-gravação, vinculação de tags, interface móvel de representantes, entregas presenciais e testes de NFC.

Fase 5: provider Melhor Envio integral (OAuth/callback, cotação, etiqueta, rastreio, webhook HMAC, reconciliação), interface e estados de entregas/contestações.

Fase 6: ativação individual com ciclo único por empresa, bloqueios server-side de NFC e pedidos, cancelamento/devolução/estornos.

Fase 7: revisão UX/responsividade, testes abrangentes, limpeza, documentação, regressão, diagnósticos e checklist de produção.

Não interrompa após plano, fase isolada ou “preciso das chaves”. O objetivo é **entregar a implementação completa que for tecnicamente possível offline, com conectores prontos para receber as chaves depois**. No código, estados bloqueados são honestos; não substituem integração real em produção.

## 17. Entrega obrigatória do Codex ao finalizar

Entregue um relatório em português com, nesta ordem:

1. **Resumo do que foi implementado**, com estados funcionais reais e diferenças entre online/presencial.
2. **Arquivos alterados/criados**, migrações e instruções para executar QA.
3. **Mapa de rotas/endpoints e telas**, inclusive webhooks e callback OAuth públicos; URLs exatas derivadas do repositório, sem adivinhação de domínio.
4. **Tabela de variáveis de ambiente**: nome REAL usado no código; ambiente (DEV/QA/prod); onde conseguir; exemplo seguro/placeholder; obrigatório/opcional; se segredo; o que acontece se faltar. Diferencie credenciais Asaas Sandbox/prod, auth token do webhook, credenciais OAuth Melhor Envio, URLs de callback, event queues, banco e serviços já existentes.
5. **Checklist click-by-click de configurações externas APÓS a implementação:** criar/autorizar app no Melhor Envio, cadastrar redirect e webhook reais, configurar eventos e authToken no Asaas, conferir tokenização cartão e Pix Automático, origem física/embalagens, credenciais finais e URLs públicas HTTPS; explique o que é configuração no portal do provedor e NÃO uma env. Se credencial de teste já existe, não a revele.
6. **Configurações em `/platform` que o fundador ainda precisa preencher**, sobretudo valor por plaquinha (indefinido), origem/frete/peso/embalagens, papéis de representantes e política fiscal/operacional. Não colocar essas configurações como API keys.
7. **Resultados exatos de testes**: comandos, contagem e falhas, testes não executados/causas; integração Sandbox realmente testada vs só mockada; riscos residuais.
8. **Estado de liberação** com GO/NO-GO separado para DEV, QA e PRODUÇÃO, e motivos verificáveis. NÃO anunciar produção pronta sem credenciais, OAuth/contas habilitadas, frete real, entrega confiável, autorização recorrente, confirmação fiscal/jurídica e homologação.
9. **Pendências que só dependem do usuário/provedores**. Para cada pendência informe uma ação objetiva, mas não fique pedindo dados no meio da implementação.

**Critérios de aceite finais:** uma assinatura empresa; três planos corretos; adicionais preservados; dois canais no mesmo checkout; código presencial 15 minutos e uso único; pedido físico íntegro e custo configurável; produção NFC operacional e segura; entrega por transportadora ou representante auditada; ativação só por unidade e idempotente; primeira mensalidade apenas um mês após primeira ativação; links NFC inativos sem pedidos; suspensão D+8 e desbloqueio após pagamento; devoluções e cancelamentos; Asaas/Melhor Envio implementados e documentados; segredos necessários listados ao final.

## 18. Fontes oficiais para consulta obrigatória

Asaas — assinatura e primeiro vencimento: https://docs.asaas.com/docs/criando-uma-assinatura

Asaas — cartão recorrente: https://docs.asaas.com/docs/criando-assinatura-com-cartao-de-credito

Asaas — tokenização sem cobrança: https://docs.asaas.com/reference/tokenizacao-de-cartao-de-credito

Asaas — Pix Automático e oferta em assinaturas: https://docs.asaas.com/docs/pix-automatico-implementacao e https://docs.asaas.com/docs/oferta-autom%C3%A1tica-de-pix-autom%C3%A1tico-em-assinaturas-via-api

Asaas — webhooks/validação: https://docs.asaas.com/docs/webhooks-e-eventos e https://docs.asaas.com/docs/receba-eventos-do-asaas-no-seu-endpoint-de-webhook

Melhor Envio — integração/OAuth: https://docs.melhorenvio.com.br/docs/introducao-a-integracao e https://docs.melhorenvio.com.br/docs/autenticacao

Melhor Envio — etiqueta/rastreio/webhooks: https://docs.melhorenvio.com.br/docs/fluxo-completo-de-integracao e https://docs.melhorenvio.com.br/docs/webhooks

Web NFC e disponibilidade por browser: https://developer.mozilla.org/en-US/docs/Web/API/Web_NFC_API

CDC, consulta legislativa: https://www2.camara.leg.br/legin/fed/lei/1990/lei-8078-11-setembro-1990-365086-normaatualizada-pl.html

**Agora execute no repositório. Faça o trabalho, não apenas explique. Preserve o que funciona, não invente cobrança/entrega/credencial, documente os bloqueios reais e, somente ao FINAL, diga quais chaves, tokens, webhooks e demais configurações devo fornecer.**
