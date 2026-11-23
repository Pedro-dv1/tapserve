import type { ReactNode } from 'react';
import { contact } from './contact';

export const legalVersion = '2026-11-14';
export type LegalKind = 'privacidade' | 'termos';
type Section = { id: string; title: string; content: ReactNode };
type Document = { title: string; introduction: string; sections: Section[] };

function Identification() {
  return <dl className="legal-identification">
    <div><dt>Marca do serviço</dt><dd>TapServe</dd></div>
    <div><dt>Fornecedor responsável</dt><dd>[PREENCHER ANTES DA PUBLICAÇÃO: razão social ou nome civil do fornecedor]</dd></div>
    <div><dt>Inscrição</dt><dd>[PREENCHER ANTES DA PUBLICAÇÃO: CNPJ ou CPF do fornecedor, conforme aplicável]</dd></div>
    <div><dt>Endereço físico</dt><dd>[PREENCHER ANTES DA PUBLICAÇÃO: endereço completo do fornecedor]</dd></div>
    <div><dt>Contato eletrônico</dt><dd><a href={contact.email}>pedrocarrega5@gmail.com</a></dd></div>
  </dl>;
}

const privacy: Document = {
  title: 'Política de Privacidade',
  introduction: 'Entenda como as informações circulam entre o seu dispositivo, o TapServe e o estabelecimento que realiza o atendimento.',
  sections: [
    { id: 'responsaveis', title: 'Responsáveis pelo tratamento', content: <>
      <p>Esta Política descreve o tratamento de dados pessoais relacionado ao site institucional e ao software TapServe. A identificação jurídica de seu fornecedor deve ser completada nos campos abaixo. A marca TapServe, isoladamente, não identifica uma pessoa jurídica.</p>
      <Identification />
      <p><strong>Quando decide as finalidades e os meios essenciais do tratamento</strong>, o fornecedor do TapServe atua como controlador: por exemplo, no relacionamento comercial e de suporte que mantém diretamente, na administração de seus operadores de plataforma e nas operações de segurança ou cumprimento de obrigações legais que lhe incumbam.</p>
      <p><strong>Nos dados da operação do estabelecimento</strong>, como nomes da equipe, participantes, pedidos e chamados, o estabelecimento normalmente atua como controlador e o TapServe como operador, tratando informações para prestar o software conforme instruções lícitas e o contrato. O papel depende de cada operação efetiva; a contratação do software não transfere ao TapServe todas as decisões do estabelecimento. Este deve identificar-se e disponibilizar seu próprio canal e informações de privacidade.</p>
    </> },
    { id: 'abrangencia', title: 'A quem esta Política se aplica', content: <>
      <p>A Política se aplica a visitantes do site, pessoas que procuram demonstração ou suporte, representantes de estabelecimentos, administradores, funcionários, operadores da plataforma e consumidores que utilizam as interfaces de cardápio e atendimento.</p>
      <p>O TapServe organiza empresas e suas unidades em ambientes com acessos e permissões distintos. A consulta ao site institucional e sua demonstração são diferentes do uso operacional em um estabelecimento: a demonstração funciona com dados de exemplo em memória e não envia pedidos reais.</p>
    </> },
    { id: 'dados', title: 'Quais dados são tratados', content: <>
      <ul>
        <li><strong>Relacionamento:</strong> nome e meios de contato que a pessoa fornecer por e-mail ou WhatsApp, identificação do negócio e conteúdo das mensagens de demonstração, suporte ou privacidade.</li>
        <li><strong>Organização e equipe:</strong> nomes e códigos de empresas e unidades, nome do funcionário, código individual de acesso, vínculo à unidade, perfil, permissões, situação da conta e datas de cadastro ou desativação. Contas com senha utilizam nome de usuário e credenciais de autenticação.</li>
        <li><strong>Autenticação:</strong> representações protegidas de senhas e PINs, identificadores de sessão, desafios de autenticação multifator, segredo protegido do autenticador e representações protegidas de códigos de recuperação, quando aplicáveis.</li>
        <li><strong>Atendimento:</strong> nome de exibição de participantes, mesa ou ponto de serviço, itens, opções e adicionais, quantidades, valores, observações, modalidade de consumo, solicitações de atendimento e conta, estados e horários dos pedidos e funcionários responsáveis pelas ações.</li>
        <li><strong>Recebimentos externos:</strong> valor, método declarado, observações, funcionário responsável e histórico de estorno ou encerramento do atendimento. Esse registro é uma declaração da equipe sobre pagamento feito fora do TapServe, sem captura de cartão ou acesso à conta bancária.</li>
        <li><strong>Identificadores e registros técnicos:</strong> identificadores de navegador e dispositivo, vínculo ao ponto e à sessão, solicitações de autorização, emissão, validade, revogação e última atividade do acesso, identificador de requisição, método, resultado e horários. O endereço IP é processado para comunicação e controles de segurança, incluindo limites de tentativas e de rede.</li>
        <li><strong>Arquivos e histórico:</strong> imagens, vídeos e logotipos enviados para o catálogo e registros de ações administrativas e operacionais, com autoria, justificativas e informações necessárias à rastreabilidade.</li>
      </ul>
      <p>Um consumidor não precisa criar uma conta pessoal permanente com senha para usar o atendimento. O acesso é associado ao dispositivo e ao ponto autorizado. Nomes de exibição e identificadores técnicos podem permitir identificação direta ou indireta, mesmo sem CPF ou e-mail.</p>
    </> },
    { id: 'origem', title: 'Como as informações são obtidas', content: <>
      <p>As informações são fornecidas pela própria pessoa, inseridas pelo estabelecimento e sua equipe ou geradas durante o uso do serviço. O estabelecimento cadastra funcionários, configura acessos e pode lançar pedidos em nome do atendimento. Consumidores informam escolhas, nomes de participantes e mensagens; o sistema registra as ações e seus resultados.</p>
      <p>A aproximação NFC abre um endereço no navegador. O vínculo com a mesa decorre desse endereço e da autorização de acesso, não de rastreamento por GPS. O serviço não solicita acesso à agenda do celular, biometria ou localização precisa nos fluxos implementados. Não informe dados de terceiros sem necessidade e legitimidade.</p>
    </> },
    { id: 'finalidades-bases', title: 'Finalidades e bases legais', content: <>
      <p>Cada tratamento deve ter finalidade determinada e base legal adequada. As bases abaixo não constituem autorização genérica para usos incompatíveis. Nos tratamentos por conta do estabelecimento, cabe a ele definir e demonstrar a hipótese aplicável e fornecer instruções ao TapServe.</p>
      <ul>
        <li><strong>Atender solicitações comerciais e prestar o serviço:</strong> procedimentos preliminares solicitados pelo titular e execução de contrato do qual ele seja parte (art. 7º, V, da LGPD). Para representantes e funcionários que não sejam partes do contrato, o legítimo interesse pode sustentar a comunicação profissional e a gestão de acesso, com análise de necessidade, expectativas e direitos (arts. 7º, IX, e 10).</li>
        <li><strong>Registrar e encaminhar pedidos e chamados:</strong> execução da relação de atendimento e das providências solicitadas pelo consumidor (art. 7º, V), limitada aos dados necessários à escolha, preparo, entrega e acompanhamento.</li>
        <li><strong>Autenticar, prevenir abuso e manter a rastreabilidade:</strong> legítimo interesse na segurança do serviço e das pessoas, mediante ponderação e minimização (art. 7º, IX); cumprimento de obrigação legal quando houver dever específico (art. 7º, II).</li>
        <li><strong>Cumprir deveres e tratar reclamações ou litígios:</strong> obrigação legal ou regulatória e exercício regular de direitos, conforme a situação (art. 7º, II e VI). Uma obrigação fiscal do estabelecimento não é automaticamente uma obrigação do TapServe.</li>
        <li><strong>Tratamentos opcionais que dependam de consentimento:</strong> somente após informação específica e manifestação livre, destacada e demonstrável, com possibilidade de revogação (arts. 7º, I, e 8º). A versão examinada não implementa publicidade comportamental ou cookies opcionais de análise.</li>
      </ul>
      <p>A leitura desta Política ou o aceite dos Termos não representa consentimento para todos os tratamentos. Dados necessários à autenticação e à execução de uma solicitação podem ser indispensáveis a essas funções; sua ausência pode impedir o acesso ou a conclusão da operação correspondente.</p>
    </> },
    { id: 'cookies', title: 'Cookies, sessões e armazenamento no navegador', content: <>
      <p><strong>Site institucional:</strong> o código desta versão não instala cookies, ferramentas de publicidade ou análise de audiência e não mantém a demonstração em armazenamento persistente. Fontes e recursos visuais são servidos pelo próprio site. A entrega das páginas envolve a comunicação técnica com a infraestrutura de hospedagem, cuja identificação está pendente na seção de prestadores.</p>
      <p><strong>Aplicativo operacional:</strong> utiliza tecnologias necessárias à autenticação, proteção contra requisições indevidas, autorização de dispositivos e continuidade de operações solicitadas pelo usuário.</p>
      <dl className="legal-identification">
        <div><dt>Sessão da equipe</dt><dd>Cookie de sessão, denominado __Host-tapserve-session na configuração de produção, com validade configurada de oito horas; o encerramento de sessão e a invalidação de credenciais podem interromper o acesso antes disso.</dd></div>
        <div><dt>Proteção de requisições</dt><dd>Cookie __Host-tapserve-csrf em produção, utilizado contra requisições indevidas. Sua validade padrão é de até 364 dias, renovável quando utilizado pelos fluxos de proteção; pode persistir além da sessão de login.</dd></div>
        <div><dt>Navegador e dispositivo</dt><dd>Cookies __Host-tapserve-browser e __Host-tapserve-device em produção, utilizados para vincular a solicitação e a autorização de acesso. Os vínculos de navegador e os acessos de dispositivo têm validade técnica de até doze horas, podendo ser revogados ou encerrados antes.</dd></div>
        <div><dt>Dados da aba</dt><dd>Armazenamento de sessão do navegador para carrinho, participantes do rascunho, autorização pendente, pedidos manuais e tentativas de registro de recebimento. Permite recuperar operações e evitar duplicidade ao recarregar. Em regra acompanha a sessão da aba; navegadores podem restaurá-la.</dd></div>
      </dl>
      <p>Os nomes dos cookies podem variar em ambientes locais. A expiração de um cookie não elimina pedidos ou históricos no servidor. É possível bloquear ou remover cookies e dados de sites nas configurações do navegador; isso pode interromper login, acesso à mesa e recuperação de operações. Confira pedidos ou recebimentos pendentes com a equipe antes de limpar os dados.</p>
      <p>As tecnologias necessárias descritas não são usadas para publicidade e não dependem de um aceite geral de cookies. Se forem introduzidas tecnologias opcionais que dependam de consentimento, deverão permanecer desativadas até uma escolha específica, com recusa e revogação tão acessíveis quanto a aceitação.</p>
    </> },
    { id: 'visibilidade', title: 'Quem pode visualizar o atendimento', content: <>
      <p>A equipe autorizada do estabelecimento recebe os dados necessários ao atendimento, à produção e à gestão, conforme suas permissões. Os consumidores autorizados na mesma sessão podem visualizar informações compartilhadas do atendimento, incluindo nomes de participantes e pedidos. O uso de um aparelho próprio não torna a sessão da mesa individual ou sigilosa em relação aos demais participantes autorizados.</p>
      <p>Use um nome de exibição suficiente para organizar o consumo, evitando nome completo ou outras informações desnecessárias. A separação entre empresas e unidades e as permissões limitam o acesso operacional; não impedem tratamentos legitimamente necessários ao suporte, à segurança ou a deveres legais.</p>
    </> },
    { id: 'prestadores', title: 'Compartilhamento e prestadores de serviço', content: <>
      <p>O tratamento pode envolver prestadores de hospedagem, banco de dados, armazenamento de arquivos e comunicação, estritamente conforme sua participação na prestação do serviço. Quem atuar por instrução deverá observar obrigações de confidencialidade, segurança, limitação de finalidade e proteção de dados. O estabelecimento também poderá tratar dados em seus próprios sistemas e com seus prestadores, sob sua responsabilidade.</p>
      <p>Os canais configurados utilizam WhatsApp, do grupo Meta, e uma caixa de e-mail Gmail, do Google. Ao iniciar contato, a pessoa utiliza o serviço externo escolhido, sujeito às condições próprias desse prestador. O site não envia uma mensagem apenas por abrir o aplicativo. Evite enviar credenciais ou informações sensíveis por esses canais.</p>
      <p>A configuração de produção prevê armazenamento privado de mídias compatível com Amazon S3. Essa previsão não comprova contratação, região ou implantação efetiva. <strong>[PREENCHER ANTES DA PUBLICAÇÃO: identificar os prestadores efetivamente contratados de hospedagem, banco, mídia, backup e comunicação, seus papéis, locais de tratamento e eventual acesso do exterior.]</strong></p>
      <p>Dados também poderão ser fornecidos para cumprimento de determinação válida de autoridade, obrigação legal ou exercício regular de direitos, nos limites da necessidade e da lei. Não há mecanismo implementado de venda de dados ou compartilhamento de pedidos com redes de publicidade.</p>
    </> },
    { id: 'seguranca', title: 'Proteção das informações e incidentes', content: <>
      <p>O software implementa controles de acesso por empresa, unidade e permissões, proteção de senhas e PINs por funções de hash, limites de tentativas, revogação de acessos e registros de ações. Há autenticação multifator nos fluxos de gestão que a exigem e proteção criptográfica de determinados segredos e tokens. A configuração de produção exige conexões HTTPS e cookies com atributos de segurança.</p>
      <p>Esses controles não significam que todo dado armazenado seja criptografado, que a infraestrutura de produção já tenha sido validada ou que incidentes sejam impossíveis. Proteja suas credenciais, encerre sessões em dispositivos compartilhados e informe suspeitas pelos canais de contato.</p>
      <p>Em incidente envolvendo dados pessoais, o controlador deve avaliar natureza, alcance e riscos, adotar contenção e manter os registros exigíveis. Quando houver risco ou dano relevante, a comunicação à ANPD e às pessoas afetadas observará a LGPD e a Resolução CD/ANPD nº 15/2024, inclusive os prazos aplicáveis. Como operador, o TapServe deve informar o controlador sem demora injustificada e cooperar com a resposta, sem substituir suas atribuições legais.</p>
    </> },
    { id: 'conservacao', title: 'Conservação e prazos', content: <>
      <p>Dados pessoais devem ser mantidos somente enquanto necessários às finalidades informadas ou a uma hipótese legal de conservação, considerando contrato, atendimento, obrigações legais e exercício regular de direitos. Não existe um prazo único válido para todas as categorias.</p>
      <p>Os prazos de oito e doze horas da seção de cookies dizem respeito à validade de acesso, não ao apagamento do banco. O sistema dispõe de manutenção de registros técnicos expirados mediante execução administrativa controlada; não há exclusão automática geral de pedidos, participantes, recebimentos, auditoria, mídias ou backups.</p>
      <p>Quando aplicável ao provedor, o art. 15 do Marco Civil da Internet exige conservação dos registros de acesso à aplicação por seis meses, sob sigilo e segurança; ordem válida de preservação pode exigir extensão. Esse dever não autoriza guardar indiscriminadamente todo o conteúdo dos pedidos. Os registros técnicos da aplicação não devem ser confundidos com prova de implantação de uma política completa de logs.</p>
      <p>Registros de incidentes de segurança, inclusive os não comunicados, estão sujeitos à guarda mínima de cinco anos prevista na Resolução CD/ANPD nº 15/2024, sem prejuízo de obrigação adicional aplicável. Esse prazo específico também não se estende automaticamente a todos os dados de atendimento.</p>
      <p><strong>[DEFINIR ANTES DA PUBLICAÇÃO: prazos e critérios operacionais por categoria, responsáveis pela execução, guarda dos registros de acesso, periodicidade de revisão, descarte de mídias e ciclo de backups.]</strong> Esses parâmetros devem ser compatíveis com as obrigações de cada controlador. A ausência atual de rotina automática não constitui fundamento jurídico para retenção por tempo indeterminado.</p>
    </> },
    { id: 'eliminacao', title: 'Eliminação e encerramento de acessos', content: <>
      <p>Encerrada a finalidade e inexistindo fundamento para conservação, os dados devem ser eliminados ou anonimizados de forma adequada, conforme os arts. 15 e 16 da LGPD e a viabilidade técnica. Quando o TapServe atuar como operador, a destinação dos dados deve observar instruções lícitas do estabelecimento e as obrigações aplicáveis.</p>
      <p>Desativar ou remover um funcionário interrompe seu acesso, mas preserva sua referência em históricos. Remover um participante da interface também não apaga pedidos já confirmados. O encerramento de uma sessão, a limpeza do navegador e o cancelamento do serviço não equivalem à exclusão integral de dados pessoais.</p>
      <p>Não há botão de autoexclusão integral. Solicitações devem ser encaminhadas pelo procedimento abaixo. Se alguma informação precisar ser conservada, a resposta deve indicar o fundamento e o alcance da conservação, limitando seu uso. O tratamento de cópias de segurança deve integrar a política de descarte, ainda pendente de definição operacional.</p>
    </> },
    { id: 'direitos', title: 'Direitos dos titulares', content: <>
      <p>Nos termos da LGPD, a pessoa titular pode solicitar, conforme as condições legais:</p>
      <ul>
        <li>confirmação de tratamento e acesso aos dados;</li>
        <li>correção de informações incompletas, inexatas ou desatualizadas;</li>
        <li>anonimização, bloqueio ou eliminação de dados desnecessários, excessivos ou tratados em desconformidade;</li>
        <li>portabilidade, observada a regulamentação aplicável e os segredos comercial e industrial;</li>
        <li>eliminação dos dados tratados com consentimento, ressalvadas as hipóteses legais de conservação;</li>
        <li>informação sobre compartilhamentos, possibilidade de não consentir e consequências da negativa;</li>
        <li>revogação do consentimento e oposição ao tratamento realizado com dispensa de consentimento em caso de descumprimento da LGPD;</li>
        <li>revisão de decisões tomadas unicamente por tratamento automatizado que afetem seus interesses e informação sobre os critérios e procedimentos, nos limites legais.</li>
      </ul>
      <p>As regras automáticas de validade, permissões e segurança não representam concessão de crédito ou perfil comercial. Não há mecanismo implementado de publicidade comportamental. A pessoa pode questionar um bloqueio e pedir esclarecimentos. Os direitos não dependem de pagamento ou de possuir contrato diretamente com o TapServe.</p>
    </> },
    { id: 'solicitacoes', title: 'Como solicitar acesso, correção ou exclusão', content: <>
      <p>Escreva para <a href={contact.email}>pedrocarrega5@gmail.com</a>, indicando no assunto “Privacidade — TapServe”, ou utilize o <a href={contact.support} target="_blank" rel="noopener noreferrer">canal de atendimento por WhatsApp</a>. Informe o pedido, um meio para resposta e, se relacionado a atendimento, o estabelecimento, a unidade e uma referência aproximada de data ou mesa. Não envie senha, PIN, código do autenticador ou dados completos de cartão.</p>
      <p>Quando os dados forem controlados pelo estabelecimento, também é possível procurar diretamente seu responsável. O TapServe deve orientar o encaminhamento ao controlador competente e prestar o auxílio que lhe couber. A confirmação proporcional de identidade ou representação pode ser necessária para evitar entrega ou exclusão indevida; documentos adicionais somente devem ser pedidos quando necessários, por meio adequado.</p>
      <p>Pedidos de confirmação e acesso devem receber resposta simplificada imediatamente ou declaração completa em até quinze dias, nos termos do art. 19 da LGPD, ressalvadas hipóteses e prazos específicos previstos em lei ou regulamentação. Para outros direitos, aplicam-se os respectivos prazos legais. Eventual impedimento deve ser explicado. A pessoa pode apresentar petição à <a href="https://www.gov.br/anpd/pt-br/canais_atendimento/cidadao-titular-de-dados">ANPD</a> e recorrer aos órgãos de defesa do consumidor e ao Judiciário, sem exigência de renúncia a esses meios.</p>
    </> },
    { id: 'sensiveis', title: 'Dados sensíveis e observações de pedidos', content: <>
      <p>Não há campos próprios para coleta sistemática de biometria, religião, origem racial ou informações de saúde. Entretanto, observações de pedidos e mensagens podem conter alergias ou outras informações de saúde, que são dados pessoais sensíveis. Evite inserir dados sensíveis, documentos ou informações íntimas nesses campos; uma observação pode ser visualizada pela equipe e por participantes autorizados do atendimento.</p>
      <p>Quando uma informação de saúde for indispensável, procure a equipe para definir o meio adequado de comunicação e confirme as condições de preparo. O controlador deve identificar uma hipótese válida do art. 11 da LGPD e adotar proteção proporcional; execução contratual e legítimo interesse, isoladamente, não são bases para dados sensíveis. Estes documentos não implementam um fluxo de consentimento específico nem autorizam coleta indiscriminada.</p>
    </> },
    { id: 'menores', title: 'Crianças e adolescentes', content: <>
      <p>A contratação e a gestão do serviço destinam-se a representantes com capacidade e poderes adequados. A interface de cardápio pode ser acessada por crianças e adolescentes em estabelecimentos; essa possibilidade exige consideração de seu melhor interesse e não é afastada por uma declaração de público adulto.</p>
      <p>Deve-se reduzir os dados ao necessário e observar a LGPD, o ECA e o ECA Digital (Lei nº 15.211/2025), seu Decreto nº 12.880/2026 e as normas aplicáveis ao uso concreto. Quando a base adotada exigir consentimento parental, ele deverá ser específico, destacado e verificável. Não é necessário informar o nome completo de uma criança para organizar a mesa; um adulto pode conduzir o pedido e usar identificação mínima.</p>
      <p>O fluxo atual não solicita data de nascimento e não implementa aferição de idade ou supervisão parental. Não se declara que essas proteções estejam disponíveis. <strong>[VALIDAR ANTES DA PUBLICAÇÃO E DA OFERTA CORRESPONDENTE: enquadramento de acesso provável, classificação indicativa e medidas técnicas necessárias, especialmente para exposição ou oferta de bebidas alcoólicas e outros produtos restritos.]</strong> Uma orientação aos pais não substitui medidas exigíveis ao fornecedor.</p>
      <p>Responsáveis podem utilizar os canais desta Política para solicitar providências sobre dados de menores ou comunicar riscos e conteúdos inadequados, identificando o estabelecimento e a situação, com o mínimo de dados necessário. Comunicações de violação de direitos de crianças e adolescentes devem receber tratamento prioritário, conforme a legislação.</p>
    </> },
    { id: 'transferencias', title: 'Transferências internacionais', content: <>
      <p>O uso de provedores de comunicação, hospedagem ou suporte pode envolver tratamento ou acesso a partir do exterior. Os países e mecanismos aplicáveis ao ambiente operacional ainda precisam ser confirmados; não se afirma que todos os dados permaneçam no Brasil nem que exista determinada garantia contratual já assinada.</p>
      <p>Uma transferência deve ter base legal para o tratamento e mecanismo válido dos arts. 33 e seguintes da LGPD e da Resolução CD/ANPD nº 19/2024, como decisão de adequação aplicável ou cláusulas-padrão efetivamente incorporadas. Não se presume adequação de qualquer país. A Resolução nº 32/2026 reconhece a adequação da União Europeia nos limites de seu ato; isso não confirma destinos ou autoriza automaticamente outros fluxos.</p>
      <p><strong>[PREENCHER ANTES DA PUBLICAÇÃO: destinatários e países, finalidade, forma e duração de cada transferência, responsabilidades e mecanismo efetivamente utilizado.]</strong> Quando aplicável, o titular poderá solicitar informações sobre as garantias e a íntegra das cláusulas, observados os segredos protegidos e os prazos regulamentares.</p>
    </> },
    { id: 'contato', title: 'Canal de privacidade e encarregado', content: <>
      <p>O contato disponível para questões de privacidade é <a href={contact.email}>pedrocarrega5@gmail.com</a>. O canal também recebe reclamações e comunicações de segurança; identifique o assunto para facilitar o encaminhamento.</p>
      <p><strong>[PREENCHER ANTES DA PUBLICAÇÃO: identidade e contato público do encarregado, quando exigível, ou identificação do responsável pelo canal e fundamento de eventual dispensa.]</strong> Não se presume que o TapServe se enquadre no regime de pequeno porte. Eventual dispensa de encarregado depende dos requisitos da Resolução CD/ANPD nº 2/2022 e não afasta o dever de manter canal para titulares ou de observar as demais obrigações. A atuação do encarregado deve observar a Resolução nº 18/2024.</p>
    </> },
    { id: 'atualizacoes', title: 'Vigência e alterações', content: <>
      <p>Versão preparada em 14 de novembro de 2026, identificada como {legalVersion}. <strong>[PREENCHER ANTES DA PUBLICAÇÃO: data de início da vigência.]</strong> A data de atualização indica a preparação deste conteúdo, sem atestar implantação de controles ou suprir os campos pendentes.</p>
      <p>Alterações relevantes nas finalidades, nos agentes, no compartilhamento ou nos direitos deverão ser informadas em destaque nas interfaces afetadas e, quando houver canal de relacionamento disponível e cabível, por comunicação direta. A versão aplicável deverá permanecer identificável. Novo consentimento será solicitado quando exigido; a mera continuidade da navegação não autoriza uma finalidade que dele dependa.</p>
      <p>Consulte também os <a href="/termos">Termos de Uso</a> e as <a href="#fontes-oficiais">fontes oficiais</a> indicadas ao final. Esta Política não substitui os avisos do estabelecimento sobre tratamentos próprios.</p>
    </> },
  ],
};

const terms: Document = {
  title: 'Termos de Uso',
  introduction: 'As condições de utilização do TapServe para estabelecimentos, administradores, equipes e consumidores.',
  sections: [
    { id: 'fornecedor', title: 'Identificação do fornecedor', content: <>
      <p>Estes Termos disciplinam o uso do site e das interfaces do software TapServe, observada a legislação brasileira e as condições específicas validamente contratadas. A contratação deve identificar o fornecedor do software e o estabelecimento contratante.</p>
      <Identification />
      <p>Os campos pendentes precisam ser preenchidos antes da publicação e da contratação. O nome de uma empresa ou unidade cadastrada no sistema identifica um cliente do serviço e não comprova a identidade jurídica de seu fornecedor.</p>
    </> },
    { id: 'definicoes', title: 'Definições essenciais', content: <>
      <dl className="legal-identification">
        <div><dt>Plataforma ou TapServe</dt><dd>Software de cardápio, pedidos e organização do atendimento, incluindo suas interfaces e o site institucional.</dd></div>
        <div><dt>Estabelecimento</dt><dd>Negócio que utiliza o software para suas unidades e responde pelo atendimento e pelas ofertas que realiza.</dd></div>
        <div><dt>Administrador e equipe</dt><dd>Pessoas autorizadas a gerir ou operar a unidade, conforme perfis e permissões individuais.</dd></div>
        <div><dt>Consumidor</dt><dd>Pessoa que consulta o cardápio ou utiliza as funções de pedido e atendimento do estabelecimento.</dd></div>
        <div><dt>Ponto e sessão</dt><dd>Mesa ou outro ponto configurado e o contexto de atendimento que reúne participantes, pedidos e chamados autorizados.</dd></div>
        <div><dt>Contrato específico</dt><dd>Instrumento ou proposta expressamente aceita que define o fornecimento do software, os recursos contratados e as condições comerciais.</dd></div>
      </dl>
    </> },
    { id: 'servico', title: 'Finalidade e alcance do serviço', content: <>
      <p>O TapServe conecta a consulta de cardápio e o envio de pedidos à rotina de atendimento, produção e gestão. O consumidor acessa a interface pelo navegador a partir de NFC ou endereço autorizado do estabelecimento, sem instalação obrigatória de aplicativo. A equipe recebe pedidos e chamados e acompanha as etapas permitidas por seu acesso.</p>
      <p>As funções implementadas incluem catálogo com imagens, vídeos e opções, carrinho, participantes, pedidos por sessão, chamados, produção por setor, gestão de equipe e pontos de atendimento. O conjunto disponível depende da configuração da unidade e do que houver sido contratado. Opções de levar itens ou solicitar embalagens dependem de habilitação; não se presume serviço de entrega em domicílio.</p>
      <p>O TapServe fornece a tecnologia e não prepara alimentos nem executa fisicamente o atendimento. A distribuição de tarefas não afasta responsabilidades que a lei atribua a cada integrante da relação.</p>
    </> },
    { id: 'condicoes', title: 'Condições de utilização', content: <>
      <p>É necessário utilizar navegador e dispositivo compatíveis, conexão disponível e acesso legitimamente concedido. A leitura NFC depende do aparelho, de suas configurações e da instalação do ponto de acesso. O uso deve respeitar a lei, estes Termos, as permissões concedidas e as orientações operacionais lícitas do estabelecimento.</p>
      <p>O representante que contratar deve ter capacidade civil e poderes para vincular o estabelecimento. A consulta ao site, o pedido de demonstração e o login de um funcionário não criam, por si, uma assinatura, dívida ou autorização de cobrança. A demonstração do site é uma simulação, sem pedido real, reserva de produto ou pagamento.</p>
    </> },
    { id: 'cadastro', title: 'Cadastro de estabelecimentos e administradores', content: <>
      <p>Empresas, unidades e primeiros responsáveis são configurados por mecanismos administrativos autorizados. Não há cadastro público autônomo de assinatura nesta versão. O estabelecimento deve fornecer informações corretas, manter seu representante e contatos atualizados e conferir as unidades e os acessos sob sua gestão.</p>
      <p>O acesso de operador da plataforma é separado do acesso operacional das unidades. Credenciais de provisionamento não representam acesso irrestrito de rotina aos pedidos de todas as empresas. A atuação de cada pessoa deve observar a finalidade autorizada e os controles disponíveis.</p>
    </> },
    { id: 'equipe', title: 'Contas e acessos da equipe', content: <>
      <p>O estabelecimento define quem pode atuar em cada unidade e concede apenas as permissões necessárias. Funcionários utilizam identificação individual e PIN; funções de gestão podem exigir senha e autenticação multifator. O login por PIN está sujeito às redes autorizadas na configuração do serviço.</p>
      <p>Credenciais não devem ser compartilhadas, publicadas ou utilizadas em nome de outra pessoa. A gestão deve revisar acessos, desativar os de quem deixar a operação e solicitar providências em caso de suspeita de comprometimento. A recuperação de PIN deve ser tratada com o responsável autorizado pela unidade.</p>
      <p>O sistema registra autoria e justificativas de determinadas ações. O estabelecimento deve orientar sua equipe sobre essa rastreabilidade, suas responsabilidades e o uso adequado de dados pessoais, sem presumir autorização para vigilância incompatível com a lei.</p>
    </> },
    { id: 'consumidores', title: 'Uso pelos consumidores', content: <>
      <p>O acesso do dispositivo pode depender de autorização da equipe e se vincula ao ponto e à sessão de atendimento. Pode expirar, ser revogado ou se tornar indisponível quando a sessão for encerrada. Não compartilhe o endereço de acesso ou códigos de autorização com pessoas alheias ao atendimento.</p>
      <p>Antes de confirmar, confira estabelecimento, ponto, produtos, opções, quantidades, modalidade de consumo e valores. O carrinho ainda não enviado não é pedido confirmado. Verifique a confirmação e o estado do pedido; se houver falha ou dúvida, procure a equipe antes de reenviar para evitar duplicidade.</p>
      <p>Participantes são identificações do atendimento, não contas individuais permanentes. Informações da sessão podem ser vistas por outros dispositivos nela autorizados. Use apenas dados necessários. Se não puder ou não quiser usar a interface digital, procure o estabelecimento para orientação e atendimento disponível.</p>
    </> },
    { id: 'pedidos', title: 'Pedidos, alterações e solicitações', content: <>
      <p>Pedidos são encaminhados ao estabelecimento e acompanham estados operacionais, como recebimento, preparo e entrega. A equipe pode lançar pedidos manuais, registrar intervenções e informar justificativas. O estado mostrado auxilia o acompanhamento e deve ser conciliado com a situação real pelo estabelecimento.</p>
      <p>As possibilidades de edição ou cancelamento na interface dependem do estado do item, das permissões e da janela configurada da unidade. A indisponibilidade de um botão não elimina direitos previstos em lei: dúvidas, divergências, cancelamentos e correções devem ser tratados com a equipe. O simples envio de um chamado não garante atendimento imediato ou prazo de preparo específico.</p>
      <p>O estabelecimento deve informar e respeitar disponibilidade, condições da oferta, tempo estimado quando aplicável e valores efetivamente devidos. Antes de fornecer dados sobre alergias ou restrições de saúde, confirme com a equipe o meio adequado de comunicação e as condições reais de preparo.</p>
    </> },
    { id: 'ofertas', title: 'Produtos, preços e informações do estabelecimento', content: <>
      <p>O estabelecimento responde pelas informações que publica: identificação do fornecedor ao consumidor, descrição, imagens, composição, alérgenos, riscos, disponibilidade, preços, adicionais, tributos e demais condições exigíveis. Deve possuir direitos sobre os materiais enviados e manter o catálogo atualizado, claro e compatível com sua oferta real.</p>
      <p>O estabelecimento é responsável pelo preparo, qualidade, segurança sanitária, entrega física, atendimento, documentos fiscais e recebimento dos valores de seus produtos e serviços. Valores ou descrições incorretos devem ser tratados conforme a legislação e a oferta vinculante; estes Termos não autorizam recusa automática de obrigação legal por alegação genérica de erro.</p>
      <p>O TapServe responde por seus próprios atos e pelos deveres legalmente atribuídos ao serviço de tecnologia. Uma informação inserida pelo estabelecimento não afasta, por si só, eventual responsabilidade legal da plataforma.</p>
    </> },
    { id: 'uso-adequado', title: 'Utilização adequada e condutas proibidas', content: <>
      <p>É vedado utilizar o serviço para fraudes, pedidos fictícios ou abusivos, assédio, discriminação, divulgação de dados indevidos, violação de direitos autorais ou oferta de produtos ilícitos. Também são proibidos acesso sem autorização, tentativa de contornar permissões, exploração maliciosa de falhas, captura indevida de dados, compartilhamento de credenciais e interferência na disponibilidade do serviço.</p>
      <p>Não envie arquivos maliciosos nem informações excessivas ou sensíveis nos campos livres. A gestão deve impedir que o catálogo contenha materiais ilegais ou que violem direitos, especialmente de crianças e adolescentes. Suspeitas e notificações podem ser encaminhadas aos canais de contato, com identificação da unidade e do conteúdo, sem reprodução desnecessária de dados pessoais.</p>
    </> },
    { id: 'planos', title: 'Planos, funcionalidades e contratação', content: <>
      <p>Não há tabela pública de planos ou contratação automática implementada nesta versão. Recursos mostrados no site ou em demonstração descrevem possibilidades do software e não substituem uma proposta comercial completa. O escopo contratado deve identificar unidades, usuários ou limites que forem efetivamente acordados, implantação, suporte e eventuais materiais físicos.</p>
      <p><strong>[DEFINIR NO INSTRUMENTO COMERCIAL ANTES DA CONTRATAÇÃO: plano ou escopo, limites, preço, implantação, materiais NFC, treinamento, suporte e eventuais níveis de serviço.]</strong> Nenhum valor, franquia, benefício gratuito ou garantia de resultado é criado por estes Termos.</p>
    </> },
    { id: 'cobranca', title: 'Cobrança e pagamentos', content: <>
      <p>O software examinado não implementa checkout de assinatura, processamento bancário ou cobrança automática de consumidores. O registro de recebimento externo, incluindo dinheiro, Pix ou cartão, é inserido pela equipe e não é confirmação de banco, adquirente ou instituição de pagamento. Não informe dados completos de cartão ou senhas bancárias no TapServe.</p>
      <p>Pagamentos de consumo são tratados com o estabelecimento e pelos meios que ele disponibilizar. A remuneração do software depende de contratação específica. <strong>[DEFINIR ANTES DA CONTRATAÇÃO: valores totais e adicionais, periodicidade, vencimento, formas de pagamento, emissão de documentos, reajustes e consequências proporcionais de atraso, se acordadas.]</strong> Não se presume débito recorrente, multa ou autorização para cobrança sem informação e manifestação válidas.</p>
    </> },
    { id: 'renovacao', title: 'Renovação e cancelamento do serviço', content: <>
      <p>Prazo contratual, renovação, aviso de cancelamento, eventual fidelidade e efeitos financeiros devem constar do instrumento específico, com informação prévia e respeito às normas aplicáveis. Não existe rotina automática de renovação ou cancelamento de assinatura implementada na interface atual.</p>
      <p>O estabelecimento pode solicitar esclarecimentos ou cancelamento por <a href={contact.email}>e-mail</a> ou pelo <a href={contact.support} target="_blank" rel="noopener noreferrer">WhatsApp de atendimento</a>. A solicitação deve identificar contratante e unidade, sem envio de credenciais. A manifestação e seu recebimento deverão ser documentados no atendimento; abrir o aplicativo de mensagens, isoladamente, não envia a solicitação.</p>
      <p><strong>[DEFINIR ANTES DA CONTRATAÇÃO: duração, regra de renovação, procedimento e efeitos do cancelamento, valores eventualmente devidos, restituições e destinação dos dados.]</strong> A ausência de regra específica não cria renovação, multa ou perda de direito. O cancelamento do software é distinto do cancelamento de um pedido de consumo.</p>
    </> },
    { id: 'direitos-consumidor', title: 'Direitos do consumidor e arrependimento', content: <>
      <p>Quando caracterizada relação de consumo, aplicam-se o Código de Defesa do Consumidor e as normas pertinentes, inclusive o Decreto nº 7.962/2013 nas contratações eletrônicas a que se destina. O contratante deve receber previamente informações claras sobre fornecedor, serviço, preço, restrições e condições, poder corrigir erros e conservar o instrumento contratado.</p>
      <p>Nas situações abrangidas por esse Decreto, o fornecedor deve confirmar imediatamente o recebimento da aceitação e das demandas de atendimento e encaminhar manifestação a estas em até cinco dias, conforme seu art. 4º. A abertura de um canal externo no site não substitui o envio da mensagem nem representa confirmação automática de recebimento.</p>
      <p>Quando incidente o art. 49 do CDC, é assegurado o direito de arrependimento no prazo legal de sete dias, contado da assinatura ou do recebimento do produto ou serviço, conforme o caso, com os efeitos de restituição previstos em lei. O pedido poderá ser apresentado pelo meio utilizado para contratar e pelos canais de atendimento, sem imposição de canal mais oneroso.</p>
      <p>Não há renúncia a garantias legais, reparação de danos ou acesso aos órgãos competentes. A aplicação do CDC a uma contratação empresarial depende dos pressupostos legais do caso; a denominação de contrato entre empresas não resolve essa questão por si só.</p>
    </> },
    { id: 'suspensao', title: 'Suspensão e encerramento de acessos', content: <>
      <p>Acessos podem expirar ou ser revogados conforme as regras técnicas e a autorização da unidade. Medidas de suspensão do serviço devem ter causa legítima e ser proporcionais, como contenção de risco de segurança, uso ilícito, determinação de autoridade ou descumprimento contratual relevante, observadas as condições válidas e a legislação.</p>
      <p>Sempre que compatível com a urgência e com a proteção do serviço, o interessado deve receber informação sobre o motivo e a forma de esclarecimento ou regularização. Medida emergencial deve limitar-se ao necessário e permitir revisão. Estes Termos não estabelecem suspensão arbitrária ou retenção de dados como penalidade.</p>
      <p>O encerramento deve considerar operações pendentes e direitos de acesso a informações. Prazos e formatos de eventual entrega contratual de dados precisam ser definidos no contrato; não há ferramenta geral de exportação ou de exclusão integral prometida por esta versão. Direitos de titulares permanecem assegurados pela lei.</p>
    </> },
    { id: 'disponibilidade', title: 'Disponibilidade, suporte e manutenção', content: <>
      <p>O funcionamento depende de conexão, dispositivos, navegador, infraestrutura e configuração adequada. Podem ocorrer interrupções, manutenção e indisponibilidade de terceiros. Quando viável, intervenções planejadas com impacto relevante devem ser comunicadas aos estabelecimentos pelos meios de relacionamento disponíveis.</p>
      <p>Não há percentual de disponibilidade, prazo de atendimento, tempo de recuperação ou funcionamento ininterrupto estabelecido nestes Termos. Eventuais compromissos específicos devem constar do contrato. O estabelecimento deve orientar sua equipe sobre como conferir pedidos e atender consumidores durante uma interrupção, sem presumir que o sistema funcione sem conexão.</p>
      <p>Falhas podem ser informadas por e-mail ou WhatsApp, com contexto suficiente para análise e sem credenciais. A referência a dependências técnicas não exclui deveres de diligência, informação, correção ou reparação que sejam legalmente exigíveis ao TapServe.</p>
    </> },
    { id: 'propriedade', title: 'Propriedade intelectual e materiais enviados', content: <>
      <p>O software, sua estrutura, interfaces, marca e materiais próprios são protegidos pela legislação de propriedade intelectual. A disponibilização do serviço concede o uso nas condições contratadas, sem transferência de titularidade sobre o software. Não é autorizada reprodução, distribuição ou exploração indevida desses elementos, ressalvados direitos e exceções legais e licenças de componentes de terceiros.</p>
      <p>O estabelecimento conserva os direitos que legitimamente detenha sobre seus logotipos, fotos, vídeos e conteúdo. Ao fornecê-los para o catálogo, autoriza somente os usos necessários à hospedagem, adaptação técnica, exibição e prestação contratada. Isso não concede autorização geral para campanhas do TapServe ou uso independente de imagens de pessoas.</p>
      <p>Dados pessoais não são objeto de apropriação por esta cláusula e permanecem sujeitos aos direitos de seus titulares.</p>
    </> },
    { id: 'responsabilidade', title: 'Responsabilidades do TapServe', content: <>
      <p>O fornecedor responde pelo serviço que presta nos limites e condições da legislação aplicável, incluindo seus deveres de segurança, informação, proteção de dados e cumprimento da oferta e do contrato. Não se excluem responsabilidade por defeito do serviço, dolo, culpa quando juridicamente relevante ou outras hipóteses cuja exclusão seja vedada.</p>
      <p>A apuração deve considerar o fato, a obrigação de cada agente, o dano e o nexo causal, segundo o regime legal pertinente, inclusive responsabilidades solidárias quando previstas. Estes Termos não estabelecem limite geral de indenização, transferência integral de risco ao usuário ou exclusão automática por atos de terceiros.</p>
      <p>Estabelecimentos, administradores e consumidores devem cooperar na apuração de problemas e na redução de danos, sem prejuízo de seus direitos. Eventual falha deve ser descrita pelos canais de contato para permitir esclarecimento e providências.</p>
    </> },
    { id: 'privacidade', title: 'Privacidade e proteção de dados', content: <>
      <p>O tratamento de dados está descrito na <a href="/privacidade">Política de Privacidade</a>, incluindo categorias, finalidades, cookies necessários, direitos e canais. O estabelecimento é normalmente controlador dos dados de sua equipe e do atendimento, e o TapServe atua como operador nesses tratamentos, conforme as decisões efetivas e as instruções lícitas. O TapServe também pode ser controlador de tratamentos próprios.</p>
      <p>A contratação deve definir instruções, responsabilidades, segurança, assistência a titulares, incidentes, prestadores e destinação dos dados. O estabelecimento deve informar seus usuários e não exigir tratamentos ilegais. O TapServe deve respeitar instruções válidas e obrigações que lhe sejam próprias. O aceite contratual não substitui consentimento específico quando legalmente necessário.</p>
    </> },
    { id: 'menores', title: 'Proteção de crianças e adolescentes', content: <>
      <p>A utilização por menores exige respeito à capacidade civil, à proteção integral e ao melhor interesse. A contratação empresarial é feita por representante com poderes e capacidade adequados. O acompanhamento de um adulto pode ser necessário ao pedido, mas não substitui obrigações legais do TapServe e do estabelecimento.</p>
      <p>O cardápio pode alcançar menores. O ECA Digital e sua regulamentação devem ser considerados conforme a oferta, a facilidade de acesso e os riscos do uso concreto. É proibido utilizar a plataforma para venda ou facilitação ilícita de produtos restritos a menores. A versão atual não oferece verificação de idade; não se deve presumir que a autorização do dispositivo pela equipe a realize.</p>
      <p><strong>[VALIDAR ANTES DA PUBLICAÇÃO E DA OFERTA CORRESPONDENTE: classificação indicativa, enquadramento e medidas exigíveis para menores, incluindo restrição efetiva de acesso a produtos proibidos.]</strong> Riscos e conteúdos que violem direitos podem ser comunicados por <a href={contact.email}>e-mail</a> ou pelo canal de atendimento, devendo receber tratamento prioritário quando envolverem crianças ou adolescentes.</p>
    </> },
    { id: 'alteracoes', title: 'Aceite, versões e alterações dos Termos', content: <>
      <p>A contratação do software depende de manifestação válida do representante autorizado sobre as condições apresentadas. A versão destes Termos incorporada ao contrato, a data da manifestação e a identificação do representante devem ser documentadas no instrumento ou no meio de contratação utilizado. O fluxo atual não coleta aceite eletrônico contratual no cadastro ou login; entrar no sistema não constitui comprovante de um aceite que não foi registrado.</p>
      <p>Alterações relevantes devem ser comunicadas de forma clara nas interfaces afetadas e, quando cabível, pelos canais de relacionamento. Mudanças em obrigações contratuais que exijam concordância dependem de manifestação válida, sem aplicação retroativa prejudicial ou presunção de consentimento para dados pessoais. A versão aplicável às operações anteriores deve poder ser identificada.</p>
      <p>Última atualização: 14 de novembro de 2026. Versão: {legalVersion}. <strong>[PREENCHER ANTES DA PUBLICAÇÃO: data de início da vigência e vinculação ao instrumento de contratação.]</strong></p>
    </> },
    { id: 'conflitos', title: 'Atendimento, legislação e resolução de conflitos', content: <>
      <p>Dúvidas, reclamações, solicitações e notificações podem ser apresentadas a <a href={contact.email}>pedrocarrega5@gmail.com</a> ou pelo <a href={contact.support} target="_blank" rel="noopener noreferrer">WhatsApp de atendimento</a>. Para questões sobre o consumo, procure também o estabelecimento responsável. A tentativa de solução pelo atendimento é facultativa e não condiciona o acesso a outros meios legais.</p>
      <p>Aplica-se a legislação brasileira, incluindo LGPD, Marco Civil da Internet, Código Civil, normas de proteção do consumidor quando incidentes e regras de proteção de crianças e adolescentes. Eventual invalidade de cláusula não retira os direitos assegurados por lei nem autoriza substituir a cláusula por condição mais onerosa unilateralmente.</p>
      <p>Os conflitos serão submetidos ao juízo competente segundo as regras legais, preservado o foro do domicílio do consumidor e outras competências protetivas quando aplicáveis. Não se impõe foro exclusivo distante, arbitragem obrigatória ou renúncia a direitos. Nenhuma destas disposições afasta providências perante ANPD, Procon, Ministério Público ou demais autoridades competentes.</p>
    </> },
  ],
};

export const legalDocuments: Record<LegalKind, Document> = { privacidade: privacy, termos: terms };

export const legalSources = [
  ['LGPD — Lei nº 13.709/2018 (texto atualizado)', 'https://www2.camara.leg.br/legin/fed/lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html'],
  ['Marco Civil da Internet — Lei nº 12.965/2014', 'https://www2.camara.leg.br/legin/fed/lei/2014/lei-12965-23-abril-2014-778630-normaatualizada-pl.html'],
  ['Código de Defesa do Consumidor — Lei nº 8.078/1990', 'https://www2.camara.leg.br/legin/fed/lei/1990/lei-8078-11-setembro-1990-365086-normaatualizada-pl.html'],
  ['Comércio eletrônico — Decreto nº 7.962/2013', 'https://www2.camara.leg.br/legin/fed/decret/2013/decreto-7962-15-marco-2013-775557-publicacaooriginal-139266-pe.html'],
  ['ANPD — regulamentações (pequeno porte, encarregado, incidentes e transferências)', 'https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/'],
  ['ANPD — Guia de Cookies e Proteção de Dados Pessoais', 'https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia_orientativo_cookies_e_protecao_de_dados_pessoais'],
  ['ANPD — guias de agentes de tratamento e de fornecedores de tecnologia', 'https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes'],
  ['ECA Digital — Lei nº 15.211/2025 (texto atualizado)', 'https://www2.camara.leg.br/legin/fed/lei/2025/lei-15211-17-setembro-2025-797997-normaatualizada-pl.html'],
  ['Decreto nº 12.880/2026 — publicação oficial e atos relacionados', 'https://www.gov.br/mj/pt-br/assuntos/arquivos-imprensa/sedigi/decretos-eca-digital.pdf'],
] as const;
