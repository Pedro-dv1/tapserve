# Grupo 1 · Roteiro de aceite e recuperação

Este roteiro usa ambiente de ensaio isolado. A promoção requer a revisão e o manifesto dos artefatos que passaram pelas provas.

## Transição de acesso e expediente

1. Programe a aplicação das migrações `orders.0016_service_shift` e `commerce.0005_legacy_nfc_alias` conforme o procedimento de release. Valide antes em cópia.
2. Unidades ativas existentes ganham um expediente inicial de transição. A abertura registrada é a data da migração e não tem ator humano. Unidades novas exigem abertura em **Configurações**. Nenhuma ocupação é criada pelo expediente.
3. Distribua o mesmo endereço do ponto para QR e NFC. A autorização de pedidos permanece na operação da equipe. A configuração de emissão do QR e de preparação do NFC controla o material, sem revogar o endereço compartilhado.
4. Placas previamente vinculadas conservam o endereço legado na versão atual do ponto. Uma placa de estoque ainda sem ponto exige gravação do endereço canônico após o vínculo. Remover ou mover um registro de inventário não apaga a URL gravada no chip. Ao mover uma placa, regrave-a com o endereço do ponto de destino.
5. **Gerar novo identificador** revoga a versão anterior e os dispositivos do ponto, incluindo sessões autenticadas pelo alias legado. Imprima o QR atualizado e regrave a placa. Se uma placa antiga estiver fisicamente bloqueada para gravação, substitua-a por outra etiqueta convencional gravável. O QR atualizado pode ser emitido pelo painel da unidade.
6. Depois de fechar o expediente, confira a lista das mesas com contas abertas. Conclua a produção, a entrega e a baixa. Após a abertura seguinte, uma mesa cujo atendimento anterior ainda está em encerramento permanece bloqueada para novos pedidos e dispositivos.
7. A continuidade financeira é limitada à suspensão confirmada do tipo `SUSPENDED`, com empresa/unidade ativas, contrato não cancelado e sem sinal de inativação pelo provedor. Em contrato comercial, a ativação da unidade permanece requisito. Estados ambíguos devem ser tratados pelo suporte. Uma suspensão não altera o contrato nem o horário do expediente.

## Ensaio em Linux com Nginx e WSS

### GitHub Actions na branch de homologação

O push em `homologacao/grupo-1` seleciona a [regressão completa](../.github/workflows/validate.yml) e o [ensaio Linux](../.github/workflows/group1-acceptance.yml). Ambos usam PostgreSQL 18 descartável, conforme a versão de produção informada, e conferem a versão real do servidor antes dos testes. O ensaio executa a bateria nativa do roteiro, repete o cenário de dois Daphne com Nginx sobre TLS nas duas conexões e reinicia o contêiner PostgreSQL do próprio job. Duas portas de entrada de loopback fixam os upstreams durante a parada de A. O ensaio verifica TLS, WSS e a separação entre processos. A distribuição por `least_conn`, os certificados públicos e a rede de staging precisam de validação externa.

O job também gera um pacote sintético com dump, imagem e manifesto, restaura para outro banco vazio e valida a leitura da conta, do pedido, da mídia e da capacidade cifrada. Os relatórios JUnit são os únicos artefatos novos. As chaves, certificados privados e o pacote sintético permanecem no runner descartável. Os workflows usam checkout sem persistência de credenciais e permissões de leitura.

### PostgreSQL e dois Daphne nativos

Execute em um Linux de ensaio, como usuário sem privilégios de administração, a partir da raiz do workspace. O roteiro exige Python 3.12, PostgreSQL 18 (servidor e clientes) e uma porta de loopback livre. Ele cria uma instância própria e usa as dependências travadas do repositório.

```bash
set -eu
umask 077
repo=$(pwd -P)
mkdir -p "$repo/.local"
lab=$(mktemp -d "$repo/.local/ts05-linux.XXXXXXXX")
pgbin=$(pg_config --bindir)
"$pgbin/postgres" --version | grep -Eq 'PostgreSQL\) 18([. ]|$)'
export POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=55441 POSTGRES_DB=tapserve_lab POSTGRES_USER=tapserve_ts05
export POSTGRES_PASSWORD=$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(32))')
export DJANGO_SECRET_KEY=$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(64))')
export TAPSERVE_TOKEN_KEYS=$(python3.12 -c 'import base64, secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())')
export DJANGO_SETTINGS_MODULE=config.settings.test TAPSERVE_LOAD_ENV=0 PYTHONDONTWRITEBYTECODE=1
unset TAPSERVE_ENV TAPSERVE_TEST_SCHEMA
printf '%s\n' "$POSTGRES_PASSWORD" > "$lab/pg-init-password"
"$pgbin/initdb" -D "$lab/pg" -U "$POSTGRES_USER" --auth=scram-sha-256 \
  --pwfile="$lab/pg-init-password" --locale=C --encoding=UTF8
"$pgbin/pg_ctl" -D "$lab/pg" -l "$lab/postgres.log" \
  -o "-h $POSTGRES_HOST -p $POSTGRES_PORT -c unix_socket_directories=''" -w start
trap '"$pgbin/pg_ctl" -D "$lab/pg" -m fast -w stop' EXIT
PGPASSWORD="$POSTGRES_PASSWORD" "$pgbin/createdb" -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" \
  -U "$POSTGRES_USER" "$POSTGRES_DB"
python3.12 -m venv "$lab/venv"
"$lab/venv/bin/python" -m pip install -r "$repo/backend/requirements.lock"
cd "$repo/backend"
"$lab/venv/bin/python" -m pytest -q -s --tb=short -p no:cacheprovider \
  --junitxml="$lab/ts05.xml" \
  tests/test_distributed_realtime.py tests/test_realtime_lifecycle.py tests/test_realtime.py \
  tests/test_service_requests.py::test_free_point_notifications_do_not_leak_to_other_free_point_or_rollback \
  tests/test_service_requests.py::test_calls_on_free_point_are_idempotent_then_join_first_occupation \
  tests/test_orders.py::test_two_initial_orders_commit_to_one_session_and_duplicate_key_creates_one_batch \
  tests/test_settlement.py::test_external_receipts_enforce_grants_scope_values_and_replay
```

O teste SQL exige eventos de uma sessão distinta após o commit. O teste integrado cruza os PIDs de escuta com `pg_stat_activity` no banco em que os pedidos são gravados e compara `notification_channel` com o canal calculado pelo schema da tabela. Após o reinício, B deve manter o PID de escuta, o PID antigo de A deve sair e o novo deve aparecer. Exija `ORDER_CREATED` com o mesmo ID do evento confirmado nas conexões autorizadas antes, durante e depois da parada de A. O teste registra separadamente commit, recepção, encaminhamento, envio do frame e snapshot HTTP.

### Aceite pelo proxy TLS/WSS em staging

- Use banco descartável e duas instâncias de `tapserve@.service`. Instale a configuração de [Nginx](nginx.conf.example) para o domínio de staging com os certificados próprios. Verifique `nginx -t`, `systemd-analyze verify tapserve@8010.service tapserve@8011.service` e `systemctl is-active tapserve@8010 tapserve@8011`. Em staging, inclua `$upstream_addr` no log seguro para distinguir os destinos 8010 e 8011. Exclua URI, corpo, cookies e identificadores públicos.
- Use conexões diretas ao PostgreSQL ou pooling com afinidade de sessão. Habilite `TAPSERVE_REALTIME_DEBUG=1` no ambiente descartável dos dois workers e registre a evidência com `journalctl -u tapserve@8010 -u tapserve@8011 -o cat`. A partir dos registros estruturados, compare `process_id`, `database_pid`, `notification_channel`, `event_id` e as fases `notification_listener_ready`, `notification_committed`, `notification_received`, `notification_dispatch` e `notification_sent`. Desabilite o nível de diagnóstico após o aceite.
- Pelo proxy TLS, abra o cliente, o salão e a cozinha em navegadores de teste. Em cada um, confirme o `101` com certificado válido e anote o upstream no log restrito do Nginx. Envie um pedido e observe a mesma invalidação nos dois workers antes de qualquer atualização manual. Compare o ID de evento, o GET disparado pelo frontend e o pedido exibido.
- Reinicie `tapserve@8010` no staging em um ensaio e mantenha o consumidor do `8011` conectado. Envie um pedido durante o reinício e outro após o novo `notification_listener_ready`. Confirme a entrega em B durante a reinicialização e em ambos após a recuperação. Em outra rodada, no PostgreSQL descartável, confirme `pg_stat_activity.datname`, `application_name = 'tapserve_realtime'` e o `pid` registrado por A antes de encerrar apenas essa conexão com `pg_terminate_backend`. Observe fechamento 1013, GET bem-sucedido enquanto a escuta está indisponível e, após a reconexão, o snapshot e a entrega nativa de outro evento nos dois workers.
- Para ensaiar a indisponibilidade de todo o banco, provisionar um cluster exclusivo do staging com o procedimento acima e manter os dois Daphne em execução. No terminal que criou esse cluster, confirmar que `"$pgbin/pg_ctl" -D "$lab/pg" status` aponta para o diretório temporário, host de loopback e porta do ensaio. Executar `"$pgbin/pg_ctl" -D "$lab/pg" -m fast -w stop`. Confirmar que os dois sockets deixam o estado ativo. Reexecutar o comando `pg_ctl ... start` do mesmo procedimento, preservando porta e diretório. Confirmar novas conexões PostgreSQL nos dois workers, snapshot HTTP do último estado confirmado e um novo `ORDER_CREATED` recebido em ambos os WSS.
- Repita a submissão com a mesma chave da primeira tentativa para pedido, chamado e recebimento, usando a sessão original. Confira um único registro para cada ação. Feche o expediente e depois a conta. Confira que a mesa em encerramento aceita a consulta, e que após fechar a conta a sessão pública e seu WSS caducam. Guarde evidência com SHA, upstreams e IDs internos de evento, sem credenciais.

## Backup e restauração

O pacote guarda dump custom PostgreSQL, mídia e manifesto SHA-256. Os segredos para recuperação ficam sob custódia separada, referenciados por uma versão opaca no manifesto. Guardar `DJANGO_SECRET_KEY`, a cadeia completa de `TAPSERVE_TOKEN_KEYS` ainda em uso, acesso a provedores/SMTP quando habilitados, papéis PostgreSQL e certificados/configurações de topologia em cofre adequado. Segredos, arquivo de ambiente, credenciais de serviço e dumps de configuração não devem entrar no diretório de mídia.

1. Planeje a janela de consistência. Pause alterações de banco e mídia, incluindo jobs e uploads, ou disponibilize snapshots coordenados e mantidos estáveis até a cópia terminar. O `pg_dump` tem snapshot próprio, mas ele não coordena sozinho o estado dos arquivos. Em S3 privado, obtenha uma cópia estável das versões dos prefixos necessários com acesso autorizado e use-a como origem de mídia. O script recebe um diretório local ou montado.
2. Em Linux, crie um destino privado (0700), cifrado ou protegido pelo storage. Para cópia fora do servidor, use um volume separado autorizado e verifique o pacote também no destino. Use `PGSERVICE` configurado em área restrita ou as variáveis libpq sem password em argumentos. Autenticação por cofre/passfile privado e TLS conforme o host. Execute:

   ```sh
   python deploy/recovery_bundle.py backup "$DESTINO_PRIVADO" "$MIDIA_CONSISTENTE" \
     --quiesced --revision "$SHA_COMPLETO" --key-reference "$VERSAO_NO_COFRE"
   python deploy/recovery_bundle.py verify "$PACOTE"
   python deploy/recovery_bundle.py retention-candidates "$DESTINO_PRIVADO" --days "$RETENCAO_DIAS"
   ```

   O término só anuncia pacote completo após checksum e promoção do diretório. Monitore código de saída, ausência de pacote novo e diretórios incompletos. A retenção lista candidatos verificados para a política do storage. A supervisão de vencimento e cópia externa precisam de proprietário definido. Retenção, RPO e RTO requerem decisão do responsável.
3. Use host ou cluster dedicado ao ensaio e banco vazio `tapserve_lab_<32 hex>`. Configure o destino de restauração por libpq, com `PGHOST` literal de loopback, `PGPORT`, `PGUSER`, `PGDATABASE` e `TAPSERVE_BACKUP_LAB` iguais ao nome de laboratório confirmado. O helper recusa destino não vazio e não usa `--clean`. Verifique a origem do manifesto por canal autenticado. Um checksum detecta corrupção, sem substituir a autenticidade do storage. Restaure:

   ```sh
   python deploy/recovery_bundle.py verify "$PACOTE"
   python deploy/lab_backup.py restore "$PACOTE/database.dump" --confirm-database "$PGDATABASE"
   python deploy/recovery_bundle.py restore-media "$PACOTE" "$MIDIA_NOVA"
   ```

4. Forneça segredos de teste/restauração via cofre e configure o Django para o banco isolado e o novo diretório de mídia. Rode `manage.py check` e `manage.py showmigrations --plan` com o settings do ensaio. Confira FKs, funções, constraints, índices, extensões e triggers, incluindo `domain_notify`, `external_receipt_guard`, `lifecycle_guard` e unicidade de expediente ativo. O dump preserva schema e dados. Papéis e configuração externa do cluster são provisionados à parte.
5. Com contas autorizadas, reconcilie contagens de pedidos, contas, recebimentos e auditorias. Confira uma capacidade cifrada e MFA/chaves de integração conforme o perfil, downloads de imagens e logos e requisição Range de vídeo. Reproduza login, admissão por link durante expediente, leitura de pedido, recebimento e encerramento em banco permitido. Execute o smoke sob o proxy do ambiente de ensaio. Registre origem, SHA, duração, idade do snapshot e estados observados. O laboratório local demonstra o procedimento, enquanto a homologação depende da infraestrutura e custódia reais.
