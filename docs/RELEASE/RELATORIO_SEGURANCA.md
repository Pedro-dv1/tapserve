# Segurança, privacidade e operação

| Controle | Evidência no código e teste |
| --- | --- |
| Senha e PIN | `config/settings/base.py` prioriza Argon2. `test_identity.py`, `test_pin_network.py` e `test_mfa.py` cobrem PIN, redes, sessão, segundo fator e revogação. |
| Empresas, unidades e papéis | `apps/identity/platform.py`, `apps/identity/permissions.py` e `apps/orders/realtime.py`. Os testes de identidade, comércio, acesso e realtime cobrem listas e mutações em escopo, cliente sem privilégios e revogação de permissões. |
| Tokens de mesa | `apps/access/services.py` valida credencial, ponto, admissão, política de acesso, validade e expiração. `test_access.py`, `test_remediation_access.py` e `test_commerce.py` cobrem limites, unidade inativa, rotação, revogação e códigos. |
| Bordas HTTP e WSS | Cookies de produção seguros, CSRF nas mutações, validação de Origin no ASGI e limites no proxy. `test_foundation.py`, `test_lan_access.py` e `test_realtime.py`. Validação de TLS, cabeçalhos, CSP, limites e firewall permanece vinculada a staging. |
| Upload e mídia | Decodificação e reencodificação de imagens, limite de vídeo, endpoints com escopo. `test_catalog.py`, `test_update.py`, `test_unit_branding.py` e `test_foundation.py`. O perfil de piloto autoriza diretório persistente privado. |
| Integrações | URL do provedor validada, redirecionamentos limitados, token de webhook Asaas, HMAC Melhor Envio e OAuth cifrado. Consultar os testes de SaaS e comércio e a homologação pendente. |
| Logs e manutenção | `common/middleware.py`, `common/logging.py`, nginx e `maintain_data` limitam informações e expurgos. Verificar coleta e acesso no host. Monitorar indisponibilidade de health, 5xx, 429, erros de listener, mídia, integração e ausência de execuções bem-sucedidas do timer. |

O inventário de dados do site, operação, mídia e cookies está em [auditoria jurídica](../site/LEGAL_AUDIT.md). A revisão de privacidade deve acrescentar ao inventário agora documentado em [integrações](../INTEGRACOES_TAPSERVE.md) o documento fiscal cifrado, endereços de expedição, referências de pagamento, identificadores do provedor e eventos de logística. Os papéis de tratamento, países, subprocessadores, limites de retenção e destinos de backup dependem da implantação definida.

Nas minutas de termos e assinatura, descrever separação entre compra física e recorrência, início após ativação e tratamento de inadimplência. Na política de cancelamento e restituição, distinguir solicitação, devolução física, estorno confirmado e conciliação. Na política de privacidade e DPA, descrever dados do restaurante, dados do titular, fluxos para provedores e procedimento de exportação e exclusão quando autorizado. No atendimento, definir responsável, canal, verificação da solicitação, registro, escalonamento e comunicação de incidentes. Encaminhar as propostas ao revisor responsável antes de incorporar condições públicas.

A cobertura e as limitações desta execução constam no [relatório de testes](RELATORIO_DE_TESTES.md).
