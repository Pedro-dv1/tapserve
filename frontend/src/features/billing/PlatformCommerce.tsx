import { useEffect, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { ErrorState } from '../../components/Interface';
import { money, read, write } from './api';
import type { Page } from './api';
import { AddressFields, normalizeAddress } from './PhysicalOrders';
import type { PhysicalOrder, Shipment } from './PhysicalOrders';
import { nfcCapabilities, verifyTag, writeTag } from '../staff/nfc';

type Role = 'ADMIN' | 'REPRESENTATIVE' | 'FINANCE' | 'INVENTORY';
type Code = { id: string; state: string; code?: string; expires_at: string; representative: number };
type Operator = { pk: number; active: boolean; role: Role; user__username: string };
type Tag = { code: string; batch: string; state: string; table: string | null; url: string | null; representative: number | null };
type Settings = {
  plate_cents: number | null; sender: Record<string, string>; package: Record<string, number>; services: number[];
  supplier: string; fiscal_policy: string; reservation_minutes: number; oauth_configured: boolean; oauth_connected: boolean;
};
type Detail = Omit<PhysicalOrder, 'shipments'> & {
  shipments: (Shipment & { tables: { id: string; number: number; name: string }[] })[];
  events: { kind: string; created_at: string; detail?: object }[];
};
type ServiceCase = { id: string; kind: string; shipment: string; state: string; reason: string; tracking: string };
type Pending = { contracts: { id: number; sync_state: string; first_due: string }[]; shipping: { key: string; kind: string; attempts: number; error: string }[] };
type Audit = { kind: string; created_at: string; resource: string; detail: object };

const path = '/platform/commerce/';
const text = (data: FormData, key: string) => String(data.get(key) ?? '').trim();
const optional = (data: FormData, key: string) => text(data, key) || undefined;
const time = (value: string) => new Date(value).toLocaleString('pt-BR');
const NDEF = () => nfcCapabilities(window).supported ? window.NDEFReader : undefined;

function Form({ children, submit, title, busy }: { children: ReactNode; submit: (data: FormData) => void; title: string; busy: boolean }) {
  function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const password = form.elements.namedItem('password');
    if (password instanceof HTMLInputElement) password.value = '';
    submit(values);
  }
  return <form className="saas-inline-form" onSubmit={send}>{children}<button className="saas-secondary" disabled={busy}>{title}</button></form>;
}

const boxFields = [
  ['height', 'Altura em cm'], ['width', 'Largura em cm'], ['length', 'Comprimento em cm'],
  ['tare_grams', 'Peso vazio em gramas'], ['plate_grams', 'Peso por plaquinha em gramas'],
  ['capacity', 'Plaquinhas por embalagem'], ['agency', 'Agência de postagem'],
] as const;

export default function PlatformCommerce({ role }: { role: Role }) {
  const [section, setSection] = useState('orders');
  const [rows, setRows] = useState<PhysicalOrder[]>([]);
  const [codes, setCodes] = useState<Code[]>([]);
  const [operators, setOperators] = useState<Operator[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const [cases, setCases] = useState<ServiceCase[]>([]);
  const [audit, setAudit] = useState<Audit[]>([]);
  const [pending, setPending] = useState<Pending>();
  const [settings, setSettings] = useState<Settings>();
  const [sender, setSender] = useState<Record<string, string>>({});
  const [selected, setSelected] = useState('');
  const [detail, setDetail] = useState<Detail>();
  const [tag, setTag] = useState<Tag>();
  const [tagInput, setTagInput] = useState('');
  const [issued, setIssued] = useState('');
  const [label, setLabel] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [version, setVersion] = useState(0);
  const [page, setPage] = useState(1);
  const [nextPage, setNextPage] = useState(false);
  const [channel, setChannel] = useState('');
  const [state, setState] = useState('');
  const canStock = role !== 'FINANCE', canFinance = role === 'ADMIN' || role === 'FINANCE';
  const admin = role === 'ADMIN', rep = role === 'REPRESENTATIVE';
  useEffect(() => {
    const abort = new AbortController();
    async function load() {
      try {
        if (section === 'settings') {
          const value = await read<Settings>(path + 'settings/', abort.signal);
          if (!abort.signal.aborted) { setSettings(value); setSender(value.sender); }
        } else if (section === 'operators') {
          setOperators(await read<Operator[]>(path + 'operators/', abort.signal));
        } else if (section === 'pending') {
          setPending(await read<Pending>(path + 'pending/', abort.signal));
        } else {
          const query = new URLSearchParams({ page: String(page) });
          if (section === 'orders') { query.set('channel', channel); query.set('state', state); }
          const result = await read<Page<PhysicalOrder | Code | Tag | ServiceCase | Audit>>(path + section + '/?' + query, abort.signal);
          if (abort.signal.aborted) return;
          setNextPage(Boolean(result.next));
          if (section === 'orders') setRows(result.results as PhysicalOrder[]);
          if (section === 'codes') setCodes(result.results as Code[]);
          if (section === 'tags') setTags(result.results as Tag[]);
          if (section === 'cases') setCases(result.results as ServiceCase[]);
          if (section === 'audit') setAudit(result.results as Audit[]);
        }
        if (selected && section === 'orders') setDetail(await read<Detail>(path + 'orders/' + selected + '/', abort.signal));
      } catch (cause) {
        if (!abort.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar a operação.');
      }
    }
    void load();
    return () => abort.abort();
  }, [section, selected, page, version, channel, state]);
  async function action(work: () => Promise<unknown>, refresh = true) {
    if (busy) return;
    setBusy(true); setError(''); setNotice('');
    try { await work(); setNotice('Operação concluída.'); if (refresh) setVersion(current => current + 1); }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.'); }
    finally { setBusy(false); }
  }
  const change = (value: string) => { setSection(value); setPage(1); setError(''); setNotice(''); setLabel(''); };
  const lookup = (code: string) => read<Tag>(path + 'tags/' + encodeURIComponent(code) + '/');
  async function scan() {
    const reader = NDEF();
    if (!reader) throw new Error('Use o identificador de inventário impresso na embalagem.');
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 25000);
    try {
      const value = await new Promise<string>((resolve, reject) => {
        controller.signal.addEventListener('abort', () => reject(new Error('A leitura expirou. Digite o identificador de inventário.')), { once: true });
        const nfc = new reader();
        nfc.onreading = event => {
          const record = event.message.records.find(entry => entry.recordType === 'url');
          if (record?.data) resolve(new TextDecoder().decode(record.data));
        };
        void nfc.scan({ signal: controller.signal }).catch(reject);
      });
      const hit = await write<Tag>(path + 'tags/scan/', { url: value });
      setTagInput(hit.code); setTag(hit);
    } finally { window.clearTimeout(timer); controller.abort(); }
  }
  const tabs = [
    ['orders', 'Pedidos', true], ['tags', 'Estoque e gravação', canStock], ['codes', 'Códigos', admin || rep],
    ['operators', 'Operadores', admin], ['settings', 'Configuração comercial', admin],
    ['cases', 'Atendimento', !rep], ['pending', 'Pendências', !rep], ['audit', 'Auditoria', admin],
  ] as const;
  return <section id="commerce" className="staff-platform-section saas-admin">
    <h2>Operação comercial</h2>
    <nav className="saas-actions" aria-label="Operação comercial">{tabs.filter(([, , visible]) => visible).map(([id, name]) => <button className="saas-secondary" type="button" key={id} aria-pressed={section === id} onClick={() => change(id)}>{name}</button>)}</nav>
    {error && <ErrorState message={error} />}
    {notice && <p role="status">{notice}</p>}
    {section === 'settings' && settings && <>
      <p>Melhor Envio {settings.oauth_connected ? 'autorizado' : settings.oauth_configured ? 'aguardando autorização' : 'aguardando configuração do aplicativo'}.</p>
      <button className="saas-secondary" disabled={busy || !settings.oauth_configured} onClick={() => { void action(async () => {
        const value = await write<{ url: string }>(path + 'melhor-envio/start/', {}); window.location.assign(value.url);
      }); }}>Autorizar Melhor Envio</button>
      <Form key={version} title="Salvar configuração" busy={busy} submit={data => { void action(() => {
        const price = text(data, 'plate_cents');
        const parts = price.replace(',', '.').split('.');
        if (price && !/^\d+(?:[.,]\d{1,2})?$/.test(price)) throw new Error('Informe um valor com até duas casas decimais.');
        const cents = price ? Number(parts[0]) * 100 + Number((parts[1] ?? '').padEnd(2, '0')) : null;
        const address = normalizeAddress(sender);
        const box = Object.fromEntries(boxFields.flatMap(([key]) => text(data, key) ? [[key, Number(text(data, key))]] : []));
        return write(path + 'settings/', {
          plate_cents: cents, ...(Object.keys(address).length ? { sender: address } : {}), ...(Object.keys(box).length ? { package: box } : {}),
          services: text(data, 'services').split(',').filter(Boolean).map(Number), supplier: text(data, 'supplier'),
          fiscal_policy: text(data, 'fiscal_policy'), reservation_minutes: Number(text(data, 'reservation_minutes')), reason: text(data, 'reason'),
        }, 'PATCH');
      }); }}>
        <label>Preço unitário da plaquinha em reais<input name="plate_cents" inputMode="decimal" defaultValue={settings.plate_cents === null ? '' : (settings.plate_cents / 100).toFixed(2)} /></label>
        <p>Bloco adicional de 20 mesas · {money(5990)} por mês</p>
        <fieldset><legend>Remetente</legend><AddressFields values={sender} change={(key, value) => setSender(current => ({ ...current, [key]: value }))} />
          <label>Inscrição estadual<input value={sender.state_register ?? ''} onChange={event => { const value = event.target.value; setSender(current => ({ ...current, state_register: value })); }} /></label>
          <label>CNAE<input value={sender.economic_activity_code ?? ''} onChange={event => { const value = event.target.value; setSender(current => ({ ...current, economic_activity_code: value })); }} /></label>
        </fieldset>
        <fieldset><legend>Embalagem</legend><div className="saas-columns">{boxFields.map(([key, label]) => <label key={key}>{label}<input type="number" min={1} name={key} defaultValue={settings.package[key]} /></label>)}</div></fieldset>
        <label>IDs dos serviços aceitos, separados por vírgula<input name="services" defaultValue={settings.services.join(',')} /></label>
        <label>Fornecedor<input name="supplier" maxLength={120} defaultValue={settings.supplier} /></label>
        <label>Política fiscal e operacional<input name="fiscal_policy" maxLength={300} defaultValue={settings.fiscal_policy} /></label>
        <label>Duração da reserva em minutos<input name="reservation_minutes" type="number" min={15} max={10080} required defaultValue={settings.reservation_minutes} /></label>
        <label>Motivo da mudança<input name="reason" maxLength={300} required /></label>
      </Form>
    </>}
    {section === 'operators' && <>
      <Form title="Habilitar operador" busy={busy} submit={data => { void action(() => write(path + 'operators/', { username: text(data, 'username'), role: text(data, 'role'), password: data.get('password') || undefined })); }}>
        <label>Usuário<input name="username" autoComplete="off" required /></label><label>Senha inicial para nova conta<input name="password" type="password" autoComplete="new-password" minLength={12} maxLength={256} /></label><label>Função<select name="role"><option value="REPRESENTATIVE">Representante</option><option value="INVENTORY">Estoque e logística</option><option value="FINANCE">Financeiro</option></select></label>
      </Form>
      <ul className="staff-list">{operators.map(item => <li key={item.pk}><div><strong>{item.user__username}</strong><p>{item.role} · ID {item.pk}</p></div>{item.active && <button className="saas-secondary" type="button" disabled={busy} onClick={() => { void action(() => write(path + 'operators/' + item.pk + '/disable/', {})); }}>Desativar</button>}</li>)}</ul>
    </>}
    {section === 'codes' && <>
      <Form title="Gerar código de 15 minutos" busy={busy} submit={data => { void action(async () => {
        const result = await write<Code>(path + 'codes/', { ...(admin ? { representative: Number(text(data, 'representative')), company: optional(data, 'company') } : {}) });
        setIssued(result.code ?? '');
      }); }}>
        {admin && <><label>ID do representante<input name="representative" type="number" min={1} required /></label><label>ID da empresa vinculada, se houver<input name="company" /></label></>}
      </Form>
      {issued && <label>Código exibido uma vez<input readOnly value={issued} onFocus={event => event.target.select()} autoComplete="off" /></label>}
      <ul className="staff-list">{codes.map(item => <li key={item.id}><div><p>{item.state} · {time(item.expires_at)}</p><p>Representante {item.representative}</p></div>{['AVAILABLE', 'RESERVED'].includes(item.state) && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(() => write(path + 'codes/' + item.id + '/revoke/', {})); }}>Revogar</button>}</li>)}</ul>
    </>}
    {section === 'tags' && <>
      {!rep && <Form title="Importar lote" busy={busy} submit={data => { void action(() => write(path + 'tags/', {
        batch: text(data, 'batch'), codes: text(data, 'codes').split(/[\s,]+/), representative: text(data, 'representative') ? Number(text(data, 'representative')) : undefined,
      })); }}><label>Lote<input name="batch" required maxLength={60} /></label><label>Códigos de inventário, um por linha<textarea name="codes" required /></label><label>ID do representante, se alocado<input name="representative" type="number" min={1} /></label></Form>}
      <Form title="Localizar placa" busy={busy} submit={data => { void action(async () => { setTag(await lookup(text(data, 'code'))); }, false); }}><label>Código de inventário<input name="code" required maxLength={60} /></label></Form>
      <ul className="staff-list">{tags.map(item => <li key={item.code}><div><strong>{item.code}</strong><p>{item.batch} · {item.state} {item.table}</p></div><button className="saas-secondary" type="button" disabled={busy} onClick={() => { void action(async () => { setTag(await lookup(item.code)); }, false); }}>Abrir</button></li>)}</ul>
      {tag && <div className="saas-card"><h3>Placa {tag.code}</h3><p>{tag.state} {tag.table}</p>
        {tag.url && <label>URL para gravação NFC<input value={tag.url} readOnly onFocus={event => event.target.select()} /></label>}
        {['STOCK', 'WRITTEN'].includes(tag.state) && NDEF() && tag.url && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(async () => {
          const Reader = NDEF(); if (!Reader || !tag.url) return;
          const signal = AbortSignal.timeout(45_000);
          const writing = tag.state === 'STOCK';
          if (writing) await writeTag(new Reader(), tag.url, signal);
          else await verifyTag(new Reader(), tag.url, signal);
          await write(path + 'tags/' + tag.code + '/', { action: writing ? 'WRITTEN' : 'TESTED' }); setTag(await lookup(tag.code));
        }); }}>{tag.state === 'STOCK' ? 'Gravar via NFC' : 'Verificar via NFC'}</button>}
        <Form title="Registrar etapa" busy={busy} submit={data => { void action(async () => {
          await write(path + 'tags/' + tag.code + '/', { action: text(data, 'action'), reason: optional(data, 'reason'),
            ...(text(data, 'action') === 'TRANSFER' ? { representative: text(data, 'representative') ? Number(text(data, 'representative')) : null } : {}),
          }); setTag(await lookup(tag.code));
        }); }}><label>Etapa<select name="action"><option value="WRITTEN">Confirmar gravação externa</option><option value="TESTED">Confirmar teste de leitura</option><option value="LOST">Comunicar extravio</option><option value="DEFECT">Comunicar defeito</option>{!rep && <><option value="PACKED">Marcar embalada</option><option value="REVOKED">Revogar</option><option value="TRANSFER">Transferir posse</option></>}</select></label><label>Motivo para revogação, perda ou transferência<input name="reason" maxLength={300} /></label>{!rep && <label>ID do novo representante na transferência<input name="representative" type="number" min={1} /></label>}</Form>
      </div>}
    </>}
    {section === 'orders' && <>
      <div className="saas-columns"><label>Canal<select value={channel} onChange={event => { setChannel(event.target.value); setPage(1); }}><option value="">Todos</option><option value="SHIPPING">Transportadora</option><option value="REPRESENTATIVE">Representante</option></select></label>
        <label>Situação financeira<select value={state} onChange={event => { setState(event.target.value); setPage(1); }}><option value="">Todas</option><option value="PENDING">Pendente</option><option value="PAID">Pago</option><option value="BONIFIED">Bonificado</option><option value="REVIEW">Em conciliação</option></select></label></div>
      <ul className="staff-list">{rows.map(row => <li key={row.id}><div><strong>{row.shipments.map(shipment => shipment.unit_name).join(', ')}</strong><p>{row.channel} · {row.financial_state} · {row.total_cents === null ? 'Valor a definir' : money(row.total_cents)}</p></div><button className="saas-secondary" type="button" onClick={() => { setSelected(row.id); setDetail(undefined); setLabel(''); }}>Abrir pedido</button></li>)}</ul>
      {detail?.id === selected && <div className="saas-card"><h3>Pedido {detail.id}</h3><p>Frete {money(detail.freight_cents)} · plaquinha {detail.plate_cents === null ? 'sem preço de tabela' : money(detail.plate_cents)} · {detail.financial_state}</p>
        {canFinance && <Form title="Registrar ação financeira" busy={busy} submit={data => { void action(() => write(path + 'orders/' + detail.id + '/finance/', {
          action: text(data, 'action'), method: optional(data, 'method'), cents: text(data, 'cents') ? Number(text(data, 'cents')) : undefined, reason: text(data, 'reason'),
        })); }}><label>Ação<select name="action"><option value="RECONCILE">Conciliar com Asaas</option><option value="BONIFY">Aprovar bonificação</option><option value="EXTERNAL_PAID">Aprovar quitação externa</option><option value="CHARGE">Emitir cobrança avulsa</option></select></label>
          <label>Meio para cobrança avulsa<select name="method"><option value="PIX">Pix</option><option value="CARD">Cartão</option></select></label>
          <label>Valor aprovado em centavos (se sem preço de tabela)<input name="cents" type="number" min={1} /></label><label>Motivo e referência do comprovante<input name="reason" required maxLength={300} /></label></Form>}
        {detail.shipments.map(row => <article className="saas-card" key={row.id}><h4>{row.unit_name} · {row.quantity} plaquinhas</h4><p>{row.status || 'Em preparação'} {row.label_state} {row.tracking}</p>
          {row.address && Object.keys(row.address).length > 0 && <p>{row.address.name} · {row.address.address}, {row.address.number} · {row.address.city}/{row.address.state_abbr} · {row.address.postal_code}</p>}
          {canStock && <Form title="Vincular placa à mesa" busy={busy} submit={data => { void action(() => write(path + 'tags/' + encodeURIComponent(text(data, 'tag')) + '/', { action: 'NUMBERED', unit_shipment: row.id, point: text(data, 'point') })); }}>
            <label>Mesa<select name="point" required><option value="">Selecione</option>{row.tables.map(table => <option key={table.id} value={table.id}>Mesa {table.number} {table.name}</option>)}</select></label><label>Código de inventário<input name="tag" value={tagInput} onChange={event => setTagInput(event.target.value)} required maxLength={60} /></label>
            {NDEF() && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(scan, false); }}>Ler via NFC</button>}
          </Form>}
          {canStock && <Form title="Executar ação da remessa" busy={busy} submit={data => { void action(async () => {
            const result = await write<{ url?: string }>(path + 'shipments/' + row.id + '/', { action: text(data, 'action'), fiscal_reference: optional(data, 'fiscal'), evidence: optional(data, 'evidence'), external_id: optional(data, 'external_id') });
            if (result.url) setLabel(result.url);
          }); }}><label>Ação<select name="action">
            {row.address && Object.keys(row.address).length > 0 ? <><option value="CART">Inserir no carrinho</option><option value="BUY">Comprar com saldo</option><option value="GENERATE">Gerar etiqueta</option><option value="PRINT">Obter impressão</option><option value="TRACK">Consultar rastreio</option><option value="ATTACH_LABEL">Conciliar etiqueta do carrinho</option><option value="CANCEL_LABEL">Solicitar cancelamento de etiqueta</option></> : <option value="DELIVERED_BY_REP">Registrar entrega presencial</option>}
            {admin && <><option value="RESOLVE_DISPUTE">Resolver contestação</option>{row.address && Object.keys(row.address).length > 0 && <option value="VERIFY_CARRIER_DELIVERY">Confirmar entrega com comprovante</option>}</>}
          </select></label>{!rep && <><label>Chave de NF-e para emissão<input name="fiscal" inputMode="numeric" maxLength={44} /></label><label>Identificador externo para conciliar<input name="external_id" /></label></>}<label>Referência do comprovante<input name="evidence" maxLength={300} /></label></Form>}
        </article>)}
        {label && <a href={label} target="_blank" rel="noreferrer">Abrir etiqueta no Melhor Envio</a>}
        {detail.events.length > 0 && <details><summary>Histórico do pedido</summary><ul>{detail.events.map((event, index) => <li key={event.created_at + index}>{time(event.created_at)} · {event.kind}</li>)}</ul></details>}
      </div>}
    </>}
    {section === 'cases' && <ul className="staff-list">{cases.map(row => <li key={row.id}><div><strong>{row.kind} · {row.state}</strong><p>{row.reason}</p>
      {row.kind !== 'DISPUTE' && <Form title="Registrar atendimento" busy={busy} submit={data => { void action(() => write(path + 'cases/' + row.id + '/', {
        action: text(data, 'action'), reason: text(data, 'reason'), tracking: optional(data, 'tracking'),
        tags: text(data, 'tags') ? text(data, 'tags').split(/[\s,]+/) : undefined, cents: text(data, 'cents') ? Number(text(data, 'cents')) : undefined,
      })); }}><label>Ação<select name="action"><option value="APPROVE">Aprovar devolução</option><option value="REJECT">Recusar com análise</option><option value="RECEIVE">Conferir retorno</option>{canFinance && <option value="REFUND">Enviar estorno ao Asaas</option>}</select></label>
        <label>Motivo<input name="reason" required maxLength={300} /></label><label>Rastreio de retorno<input name="tracking" maxLength={100} /></label><label>Tags recebidas<input name="tags" /></label>{canFinance && <label>Centavos a estornar<input name="cents" type="number" min={1} /></label>}</Form>}
    </div></li>)}</ul>}
    {section === 'pending' && pending && <>
      <h3>Sincronização de contratos</h3><ul>{pending.contracts.map(row => <li key={row.id}>{row.id} · {row.sync_state} · {row.first_due}</li>)}</ul>
      <h3>Eventos logísticos</h3><ul className="staff-list">{pending.shipping.map(row => <li key={row.key}><div>{row.kind} · {row.attempts} tentativas · {row.error}</div><button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(() => write(path + 'pending/' + row.key + '/retry/', {})); }}>Reprocessar</button></li>)}</ul>
    </>}
    {section === 'audit' && <ul className="staff-list">{audit.map((row, index) => <li key={row.created_at + index}><details><summary>{time(row.created_at)} · {row.kind} {row.resource}</summary><pre className="saas-audit-detail">{JSON.stringify(row.detail, null, 2)}</pre></details></li>)}</ul>}
    {['orders', 'tags', 'codes', 'cases', 'audit'].includes(section) && <div className="saas-actions"><button type="button" className="saas-secondary" disabled={page === 1 || busy} onClick={() => setPage(page - 1)}>Página anterior</button><button type="button" className="saas-secondary" disabled={!nextPage || busy} onClick={() => setPage(page + 1)}>Próxima página</button></div>}
  </section>;
}
