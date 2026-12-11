# Implantação e recuperação do TapServe

Os exemplos usam um host Linux com nginx, systemd, Daphne, PostgreSQL privado e um diretório persistente de mídia. A implantação precisa ser validada no host escolhido, incluindo DNS, certificados, backup e restauração.

## Topologia preparada

```mermaid
flowchart LR
  B[Browser HTTPS/WSS] --> N[nginx TLS público]
  N -->|TLS verificado em loopback| D1[Daphne 8010]
  N -->|TLS verificado em loopback| D2[Daphne 8011]
  D1 --> P[(PostgreSQL privado verify-full)]
  D2 --> P
  P -->|LISTEN/NOTIFY por processo| D1
  P -->|LISTEN/NOTIFY por processo| D2
  D1 --> S[Diretório persistente privado]
  D2 --> S
```

O aplicativo permanece monólito Django/DRF/Channels, sem Redis. Cada processo tem um listener PostgreSQL próprio. O proxy distribui conexão; não é necessária sessão aderente, pois sessão, leases, rate buckets e eventos estão no banco.

## Arquivos e decisões

| Arquivo | Uso e limite |
|---|---|
| `production.env.example` | Parâmetros obrigatórios; placeholders precisam ser substituídos pelo secret manager. O arquivo real fica fora do release/repositório. |
| `tapserve@.service` | Dois processos ASGI supervisionados por systemd, executados por usuário dedicado sem privilégios; instâncias 8010/8011. Não executa migrações no startup. |
| `ops/billing/tapserve-billing.service` e `.timer` | Execução periódica de `run_billing`. Use o mesmo arquivo de ambiente da API. Em `ACTIVATION_CODE`, o worker envia apenas e-mails de conta. |

O [guia de ativação por código](../docs/ATIVACAO_POR_CODIGO.md) descreve as configurações, a migração e a conferência dos contratos externos antes de habilitar a modalidade temporária.
| `nginx.conf.example` | HTTPS/WSS público e TLS até o upstream; headers sanitizados; limites separados para bootstrap/health; logs sem URI/query/Referer/cookies. |
| `postgresql-roles.sql.example` | Papéis de owner, migrator e runtime separados; executar somente após revisão pelo DBA, nunca como parte do startup. |
| `s3-policy.json.example` | Política mínima de objetos nos prefixos reais `products/` e `logos/`; substituir bucket e usar role de workload. |
| `lab_backup.py` | Ensaio exclusivo em DB sintético de loopback com nome/confirmador explícitos; não é ferramenta para produção. |
| `.github/workflows/validate.yml` | Validação em PostgreSQL descartável e segredos efêmeros, incluindo migrations, concorrência e dois workers nativos existentes; não faz deploy. |

## TLS, proxy e origem do cliente

O exemplo usa TLS nos dois trechos para preservar `request.is_secure()` e o scheme WSS sem introduzir confiança cega em `X-Forwarded-Proto`. Emitir um certificado de upstream com SAN `tapserve-upstream.internal`, assinado pela CA indicada em `proxy_ssl_trusted_certificate`; proteger a chave de Daphne com acesso somente ao usuário do serviço. Não desativar `proxy_ssl_verify` para contornar certificado incorreto. A CA interna pode ser diferente da pública.

O serviço inicia Daphne com `python -m config.daphne`, que preenche o scheme do WebSocket a partir do transporte TLS da conexão. O endpoint é `ssl:port=8010:interface=127.0.0.1:privateKey=...:certKey=...` e a porta 8011 pertence ao segundo processo. Esses listeners ficam em loopback e devem permanecer inacessíveis de fora da VPS. Não usar `--proxy-headers` nesse desenho. `TRUSTED_PROXY_NETWORKS` permite apenas os endereços de loopback usados pelo nginx; o proxy sobrescreve `X-TapServe-Client-IP` com `$remote_addr` e remove Forwarded, X-Forwarded-For/Proto e X-Real-IP. O browser não escolhe o IP aceito pelo backend.

Não configurar `real_ip_header` copiando um valor enviado pelo cliente. Se houver CDN/load balancer antes do nginx, é obrigatório definir seus endereços autenticados, TLS, sobrescrita de headers e controles de acesso antes de alterar esse exemplo.

`Origin` do WebSocket é preservado e validado pelo ASGI contra `CSRF_TRUSTED_ORIGINS`. Não substituir Origin pelo domínio do proxy para fazer um handshake indevido passar. HTTP mutation mantém CSRF. Proxy não repete POST (`proxy_next_upstream off`); retry de operação é decidido pela aplicação com chave idempotente.

## Publicação de release e migrações

O manifesto do candidato deve guardar o SHA de `git rev-parse HEAD`, a versão dos pacotes de aplicação, as saídas de `pip check`, `npm ci`, `manage.py migrate --plan`, os hashes de `frontend/dist` e a referência anterior de rollback. Anexe a relação de mudanças revisada e o resultado da regressão ao candidato.

1. Construir release imutável em diretório novo a partir da referência revisada; `pip install -r backend/requirements.lock`, `pip check` e `npm ci` usam dependências fixadas. Executar os gates do workflow antes de aceitar o release. Pin de digest das imagens e SHA das actions deve ser revisado no ambiente de CI adotado; tags do exemplo não são atestado de procedência.
2. Configurar segredos independentes de DEV/teste; manter `DJANGO_SETTINGS_MODULE=config.settings.prod` e `TAPSERVE_LOAD_ENV=0`. Não usar Vite dev nem `scripts/dev.py` em produção. Verificar `python manage.py check --deploy --settings=config.settings.prod` contra os parâmetros reais sem imprimir seu conteúdo.
3. Provisionar PG em rede privada com certificado cujo nome corresponda a POSTGRES_HOST, CA válida e `verify-full`. Runtime não é superuser, não possui tabelas/triggers e não herda o papel owner. Para a credencial do migrator, conferir `SELECT session_user, current_user` em conexão nova com o banco após executar o exemplo. O primeiro valor deve indicar o migrator, e o segundo o owner sem LOGIN. Isso faz os objetos criados por `manage.py migrate` receberem os default privileges esperados.
4. Preparar backup e ensaiar a restauração antes de alterações de schema. Revisar `showmigrations`, `migrate --plan` e os SQL/RunPython do release; aplicar uma única vez com o migrator em janela autorizada. Não executar schema changes por cada worker.
5. Substituir domínio/certificados/caminhos no nginx, copiar a SPA construída para o release e executar `nginx -t`. Revisar validade real da CSP com as telas de cliente/staff/plataforma; API tem CSP própria adicional. HSTS de subdomínios exige que os subdomínios envolvidos suportem HTTPS.
6. Validar a unidade systemd com `systemd-analyze verify`, preparar arquivos root-owned fora do repositório e iniciar instâncias apenas em janela aprovada. Reload do proxy e restart de workers são ações da implantação futura, não foram executados nesta fase.
7. Em staging, executar smoke test pelo mesmo proxy previsto para o piloto: health, CSRF, login, acesso automático do dispositivo por link durante expediente, pedido sintético, duas conexões WS em processos diferentes e revogação.

A porta pública necessária é HTTPS, com HTTP para redirecionamento. Restrinja rede e egress aos serviços utilizados. Instale o arquivo real de ambiente com proprietário root e modo 0640, com acesso restrito ao grupo de serviço.

## Storage e segredos

Crie o diretório com `install -d -m 0700 -o tapserve -g tapserve /var/lib/tapserve/media`. Os workers usam o mesmo volume, persistente entre releases. Deixe o diretório fora da raiz estática e dos aliases do nginx. Os endpoints Django de produto, vídeo e logo aplicam a autorização e entregam os arquivos. Se usar outro caminho, ajuste `TAPSERVE_MEDIA_ROOT` e `ReadWritePaths` da unidade. Verifique permissões, espaço livre e uma leitura autenticada em staging.

Implantações existentes com armazenamento S3 podem deixar `TAPSERVE_MEDIA_ROOT` vazio e conservar o backend privado já configurado. A migração entre armazenamentos exige copiar e verificar os objetos antes de trocar o backend.

`DJANGO_SECRET_KEY` e `TAPSERVE_TOKEN_KEYS` devem ser independentes. A primeira chave Fernet é a chave de escrita; as demais só permitem decriptar ciphertext antigo. Rotacionar exige acrescentar nova chave, testar decriptação dos ciphertexts existentes, recriptografar em operação controlada ou manter a chave anterior até não haver dados que dependam dela. Não remover uma chave só porque o tempo de vida de um cookie terminou: o identificador físico da mesa e sementes MFA podem depender de ciphertext durável. A rotação Fernet não é a rotação/revogação dos QR/NFC. Backup das chaves deve estar cifrado, separado dos dados e com acesso auditado. Perder as chaves pode impedir recuperação dos links e de MFA.

Troca de SECRET_KEY pode invalidar sessões e hashes derivados; planejar a janela e eventual mecanismo de fallback oficial do Django antes da implantação. Não registrar chave, seed TOTP, token QR, PIN, senha ou código de recuperação em stdout, tickets ou logs.

## Logs, monitoramento e limites

O formato `tapserve_safe` registra request_id, origem, método, status, tamanho e duração, sem URI/query/Referer/cookies. Logs de erro nginx podem incluir request line mesmo quando o access log é seguro; o exemplo desativa esse conteúdo detalhado. Monitorar logs de serviço/configuração com canal separado seguro; nunca reativar dump de requests para diagnosticar QR. Daphne tem access log desativado e aplicação mantém logs estruturados por request_id. Validar também logs de CDN, WAF, load balancer e S3.

Manter alarmes para 5xx, falha/latência health, 429 persistente, reinícios do serviço, listener indisponível, conexões/locks/latência/disco do PG, falhas de mídia e manutenção. Definir dono, canal e procedimento de resposta; nenhum alerta real foi instalado. Health deve ser sondado por monitor autorizado em frequência compatível (por exemplo 15s, confirmar a capacidade), sem gerar sessão. Os limites propostos no nginx são orçamento inicial revisável por restaurante/NAT, não capacidade comprovada em carga.

Use `journalctl -u tapserve-billing.service` para verificar `billing_run_completed` e alertar se o sinal deixar de chegar. Trate `billing_provider_job_failed` ou `commerce_provider_job_pending` repetidos como pendência de conciliação. O evento de término informa que o ciclo do worker terminou, enquanto erros de operações individuais podem continuar na fila. Para mídia, sonde o volume, espaço e uma leitura autorizada em staging.

Daphne limita frames e mensagens WS a 256 bytes; watchdog e leases continuam no app. O proxy usa HTTP timeout120s de escrita para upload e read60s compatível com heartbeat5s. O teto geral28MiB acompanha a configuração padrão de imagem2MiB+vídeo25MiB+multipart; se mudar limites do app, ajustar o proxy com teste de fronteira. O app continua a aplicar limites menores por endpoint, o nginx não torna todas as APIs permissivas.

## Backup, restauração e rollback

Use o [roteiro do Grupo 1](GRUPO1_ACEITE.md) para criar e verificar o pacote de recuperação, ensaiar a restauração e validar o WSS por dois processos.

Associe dump PostgreSQL em formato custom, snapshot do diretório de mídia e revisão Git no mesmo manifesto. Pause mutações durante a captura se o host não oferecer snapshots coordenados. Calcule SHA-256 nos artefatos, cifre antes de transferir e guarde em cópia fora do host. Guarde as chaves de decriptação separadamente. Defina a retenção no destino selecionado e ative exclusão somente depois de aprovar o prazo e testar uma restauração. Em staging, confirme conteúdo, referências de mídia, versão, chaves disponíveis e evidência de RPO/RTO. Aplique novamente as solicitações de exclusão aprovadas conforme a política de dados.

Em uma janela coordenada, com o cliente PostgreSQL já autenticado via libpq e as variáveis `BACKUP_WORKDIR` e `TAPSERVE_MEDIA_ROOT` configuradas em diretórios privados:

```bash
set -euo pipefail
umask 077
backup_dir=$(mktemp -d "${BACKUP_WORKDIR:?}/tapserve.XXXXXXXX")
pg_dump --no-password --format=custom --no-owner --no-privileges --file="$backup_dir/db.dump"
tar -C "${TAPSERVE_MEDIA_ROOT:?}" -cf "$backup_dir/media.tar" .
( cd "$backup_dir" && sha256sum db.dump media.tar > SHA256SUMS )
```

Antes de extrair o backup de mídia em um volume separado, confirme a identidade do backup e rode `sha256sum -c SHA256SUMS` no diretório de trabalho. Restaure os arquivos com `tar -xf media.tar -C "$RESTORE_MEDIA_ROOT"` em um diretório vazio criado para o ensaio. Confira proprietário e modo do diretório e a correspondência entre arquivos e referências dos registros restaurados.

O script `lab_backup.py` apenas ensaia com **dados sintéticos**. Requer PGHOST literal loopback, PGPORT não privilegiada, PGUSER simples, PGDATABASE no formato `tapserve_lab_<32hex>`, TAPSERVE_BACKUP_LAB igual ao nome e `--confirm-database` explícito. Recusa PGSERVICE/PGOPTIONS e outros caminhos alternativos de conexão, não sobrescreve archive e restaura somente banco vazio, sem `--clean`/`--create`. Credenciais são via libpq/PGPASSFILE protegido, nunca URI com senha. Um arquivo parcial de backup que falhou não deve ser usado como evidência de sucesso.

```text
python -B deploy/lab_backup.py backup <novo-arquivo.dump> --confirm-database <nome-lab>
python -B deploy/lab_backup.py restore <arquivo-lab-confiavel.dump> --confirm-database <outro-nome-lab-vazio>
```

Antes da restauração, apontar as variáveis PG e o confirmador para o segundo banco descartável. Só restaurar dump confiável, criado no laboratório; um dump de terceiro pode conter SQL malicioso. Depois comparar dados, constraints/triggers, guards cross-unit, eventos pós-commit e fluxo de duas ocupações; validar que DeviceAccess expirado/revogado continua inválido. Esse teste não altera nada na infraestrutura real.

Rollback é primeiro retorno ao release de código anterior compatível com o schema aditivo, preservando banco. Não automatizar `migrate <versão-antiga>` se remover coluna/tabela/histórico operacional ou MFA. Se houver incompatibilidade, suspender novas mutações, aplicar plano revisado ou restaurar em ambiente separado para recuperação controlada; nunca sobrescrever banco ativo para esconder falha. Guardar o manifesto dos releases e a saída de migrations/plano com dados secretos redigidos.

## Manutenção e retenção DATA-002

O comando `maintain_data` é somente relatório por padrão. Expiração técnica já vem dos respectivos TTLs; nenhum prazo jurídico novo é imposto. Um agendador pode executar dry-run e encaminhar JSON de contagens para canal protegido; `--apply` só deve ser configurado após aprovação com ticket e teste em cópia sintética. Batch padrão1000, teto10000, transação e skip_locked evitam corrida entre mantenedores. Runtime de consulta tem os timeouts PostgreSQL configurados; ajustar capacidade somente com medição.

```text
python manage.py maintain_data --settings=config.settings.prod --dry-run
python manage.py maintain_data --settings=config.settings.prod --apply --approved-policy OPS-123
python manage.py maintain_data --settings=config.settings.prod --dry-run --event-days <prazo-aprovado> --replay-days <prazo-aprovado> --retry-window-days <janela-de-retry-aprovada> --history-days <prazo-para-revisao>
```

| Classe | Tratamento disponível |
|---|---|
| DeviceAccess expirado | Revoga e remove ciphertext/browser_digest recuperáveis; mantém linha/UUID/digest/FKs de histórico. Nunca toca token físico do ponto nem MfaCredential. |
| Django sessions, rate buckets, socket leases | Remove somente expirados (rate buckets ainda têm margem técnica12h já usada no projeto). Sem dump de session_key/digest no relatório. |
| MfaChallenge / DeviceAdmission expirados | Remove desafios técnicos vencidos e limpa vínculo de browser de admissões vencidas sem device ativo. Não remove credenciais MFA, registros históricos ou autorizações ativas. |
| IdempotencyRecord | Sem purge padrão. Prazo opt-in precisa cobrir retry-window; apenas ORDER/CALL_CREATE de DeviceAccess expirado além do prazo. Resultados staff e ações administrativas permanecem. |
| DomainEvent | Sem purge padrão. Prazo opt-in; invalidações de sessão somente CLOSED/MERGED, eventos de ponto sem sessão podem ser elegíveis. Não confundir com AuditEvent. |
| Participantes, sessões, pedidos, chamados, recebimentos, funcionários | Nenhum apagamento ou anonimização de histórico. Contagens elegíveis para revisão de política via history-days; não altera nomes, snapshots ou observações. |
| AuditEvent e PlatformAuditEvent | Preservados, inclusive triggers append-only. Retenção/sink/anonimização requerem decisão específica e rastreável. |
| Mídias e backups | Nenhum sweep ou exclusão automática de arquivos. Referências, versões e solicitações de titular precisam de processo aprovado. |

`--approved-policy` é uma referência de processo, não um sistema de aprovação nem autorização para usar produção nesta execução. A execução CLI exige acesso administrativo ao host; proteger esse acesso e logs. O relatório mostra contagens, modo, janela e referência, sem dados pessoais/cookies/tokens. Purges opcionais são irreversíveis sem backup; dry-run e uma restauração ensaiada devem antecedê-los. A janela de retry deixa de ser eterna quando a política de expurgo é aplicada: não remover registros ainda necessários a operações pendentes.

## Verificações externas ainda necessárias

Valide a sintaxe real do nginx e systemd com os caminhos e certificados do host. Confirme TLS, SNI, renovação, sobrescrita de headers, firewall, grants, mídia privada, CSP no navegador, alertas e RPO/RTO em staging. O workflow está preparado e a execução no GitHub permanece pendente. Para S3 existente, verifique também a política do bucket e a identidade do runtime.

Fontes primárias consultadas: [Daphne endpoints TLS](https://github.com/django/daphne/blob/main/README.rst), [proxy TLS e headers nginx](https://nginx.org/en/docs/http/ngx_http_proxy_module.html), [WebSocket nginx](https://nginx.org/en/docs/http/websocket.html), [Django5.2 deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/), [pg_restore PostgreSQL17](https://www.postgresql.org/docs/17/app-pgrestore.html). Essas referências orientam os exemplos; não comprovam uma implantação.
