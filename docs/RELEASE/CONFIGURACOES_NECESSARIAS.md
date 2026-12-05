# Configuração por ambiente

| Área | Fonte | Requisitos |
| --- | --- | --- |
| DEV e QA | [ambientes locais](../ambientes-locais.md) e [exemplo raiz](../../.env.example) | Instâncias e origens isoladas. Usar manifesto de ambiente para evitar cruzamento entre bases. |
| Pytest e CI | [settings de teste](../../backend/config/settings/test.py) e [workflow](../../.github/workflows/validate.yml) | PostgreSQL descartável com nome aceito pela guarda, chaves efêmeras, autorização para criar schema. |
| API de staging e piloto | [production.env.example](../../deploy/production.env.example) | `DJANGO_SECRET_KEY` e `TAPSERVE_TOKEN_KEYS` independentes, `DJANGO_ALLOWED_HOSTS`, `PUBLIC_APP_ORIGIN`, `CSRF_TRUSTED_ORIGINS`, `POSTGRES_*` com CA, `STAFF_PIN_NETWORKS` e `TRUSTED_PROXY_NETWORKS` para a topologia verificada. |
| Mídia do piloto | [configuração de produção](../../backend/config/settings/prod.py) | `TAPSERVE_MEDIA_ROOT` absoluto, persistente, compartilhado pelos workers, privado e com espaço monitorado. Backups coordenados com o PostgreSQL. |
| Venda e expedição | [integrações](../INTEGRACOES_TAPSERVE.md) | `SAAS_SELF_SERVICE_ENABLED` e `TAPSERVE_PHYSICAL_CHECKOUT_ENABLED` começam desativados. A validação comercial usa credenciais de Sandbox isoladas. Provedor, ambiente e flags devem corresponder ao fluxo autorizado. |
| Site | [configuração de cadastro](../../site/src/config/registration.ts) | Definir `VITE_TAPSERVE_APP_ORIGIN` com a origem aprovada do aplicativo somente após validar o destino e obter autorização. Preservar `noindex` na prévia. |

Homologue o checkout de plaquinhas no perfil QA isolado, com as credenciais Sandbox. O perfil `prod` exige os ambientes de produção dos provedores ao habilitar esse checkout. Em staging com perfil `prod`, deixe o checkout desativado enquanto valida a operação manual.

O timer de billing usa as mesmas variáveis da API. Mantenha arquivos reais de ambiente fora do checkout, acessíveis apenas ao serviço. O procedimento de rotação e recuperação está no [guia de implantação](../../deploy/README.md).
