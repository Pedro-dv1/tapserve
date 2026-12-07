import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState } from '../../components/Interface';
import { randomUUID } from '../../lib/uuid';
import { dateLabel, money, read, write } from './api';
import { PrimaryAction } from './OwnerForm';
import './saas.css';

export type Shipment = {
  id: string; unit: string; unit_name: string; parcel: number; quantity: number; status: string; label_state: string;
  tracking: string; active: boolean; delivered_at: string | null; disputed_at: string | null;
  accepted_at: string | null; representative_delivered_at: string | null;
  cases: { id: string; kind: string; state: string; tracking: string }[];
  address?: Record<string, string>; external_id?: string;
};
export type PhysicalOrder = {
  id: string; channel: string; financial_state: string; plate_cents: number | null;
  freight_cents: number; total_cents: number | null; checkout_url: string | null;
  can_pix: boolean; shipments: Shipment[];
};
type Contract = { digital_pilot?: boolean; first_due: string | null; sync_state: string; method: string; card_authorized: boolean; cancel_requested: boolean };
type Commerce = {
  enabled: boolean; shipping_ready: boolean; plate_cents: number | null; card_recurring: boolean; pix_offer: boolean;
  current_unit: string; unit_active: boolean | null; units: { id: string; name: string }[];
  contract: Contract | null; orders: PhysicalOrder[];
};
type Quote = { id: string; name: string; days: number; cents: number };
type Selection = { unit: string; quantity: number; address: Record<string, string>; quotes: Quote[]; quote: string };

const addressFields = [
  ['name', 'Destinatário'], ['phone', 'Telefone com DDD'], ['email', 'E-mail'], ['postal_code', 'CEP'],
  ['address', 'Logradouro'], ['number', 'Número'], ['district', 'Bairro'], ['complement', 'Complemento'],
  ['city', 'Cidade'], ['state_abbr', 'UF'], ['document', 'CPF'], ['company_document', 'CNPJ'],
] as const;

export function AddressFields({ values, change }: { values: Record<string, string>; change: (key: string, value: string) => void }) {
  return <div className="saas-columns">
    {addressFields.map(([key, label]) => <label key={key}>{label}
      <input name={key} value={values[key] ?? ''} inputMode={['phone', 'postal_code', 'document', 'company_document'].includes(key) ? 'numeric' : 'text'}
        type={key === 'email' ? 'email' : 'text'} maxLength={key === 'state_abbr' ? 2 : 120}
        onChange={event => change(key, event.target.value)} />
    </label>)}
  </div>;
}

export function normalizeAddress(state: Record<string, string>) {
  return Object.fromEntries(Object.entries(state).flatMap(([key, raw]) => {
    const value = raw.trim();
    if (!value) return [];
    return [[key, ['phone', 'postal_code', 'document', 'company_document'].includes(key) ? value.replace(/\D/g, '') : key === 'state_abbr' ? value.toUpperCase() : value]];
  }));
}

const newSelection = (unit: string): Selection => ({ unit, quantity: 0, address: {}, quotes: [], quote: '' });

export function PhysicalCheckout({ plan, blocks, monthly, limit }: { plan?: string; blocks?: number; monthly: number; limit?: number }) {
  const [data, setData] = useState<Commerce>();
  const [rows, setRows] = useState<Selection[]>([]);
  const [channel, setChannel] = useState('SHIPPING');
  const [method, setMethod] = useState('PIX');
  const [code, setCode] = useState('');
  const [paymentMethod, setPaymentMethod] = useState('PIX');
  const [key] = useState(() => {
    if (!plan) return randomUUID();
    try {
      const stored = sessionStorage.getItem('tapserve-physical-request');
      if (stored) return stored;
      const next = randomUUID();
      sessionStorage.setItem('tapserve-physical-request', next);
      return next;
    } catch { return randomUUID(); }
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [unit, setUnit] = useState('');
  const [reserved, setReserved] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    void read<Commerce>('/commerce/orders/', abort.signal).then(result => {
      if (!abort.signal.aborted) { setData(result); setRows(result.units.map(item => newSelection(item.id))); }
    }).catch(cause => { if (!abort.signal.aborted) setError(String(cause.message ?? cause)); });
    return () => abort.abort();
  }, []);
  async function action(work: () => Promise<void>) {
    if (busy) return;
    setBusy(true); setError('');
    try { await work(); } catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.'); }
    finally { setBusy(false); }
  }
  function update(unitId: string, patch: Partial<Selection>) {
    setRows(current => current.map(row => row.unit === unitId ? { ...row, ...patch } : row));
  }
  const selected = rows.filter(row => row.quantity > 0);
  const freight = selected.reduce((amount, row) => amount + (row.quotes.find(quote => quote.id === row.quote)?.cents ?? 0), 0);
  const quoted = selected.length > 0 && selected.every(row => row.quote);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await action(async () => {
      const result = await write<PhysicalOrder>('/commerce/orders/', {
        key, channel, units: selected.map(row => ({ unit: row.unit, quantity: row.quantity, ...(channel === 'SHIPPING' ? { address: normalizeAddress(row.address), quote: row.quote } : {}) })),
        ...(channel === 'SHIPPING' ? { payment_method: paymentMethod } : { representative_code: code.trim() }),
        ...(plan ? { plan, extra_blocks: blocks, method, tax_id: String(form.get('tax_id')).replace(/\D/g, ''), accepted: form.get('accepted') === 'on' } : {}),
      });
      if (plan) {
        try { sessionStorage.removeItem('tapserve-physical-request'); } catch { /* Order is already saved. */ }
      }
      window.location.assign(result.checkout_url ?? '/assinatura/status');
    });
  }
  return <section className="saas-card">
    <h2>{plan ? 'Plaquinhas e entrega' : 'Comprar mais plaquinhas'}</h2>
    {error && <ErrorState message={error} />}
    {data && <form className="saas-inline-form" onSubmit={event => { void submit(event); }} aria-busy={busy}>
      <label>Recebimento<select value={channel} onChange={event => setChannel(event.target.value)}>
        <option value="SHIPPING">Entrega no endereço</option><option value="REPRESENTATIVE">Recebimento por representante TapServe</option>
      </select></label>
      {channel === 'REPRESENTATIVE' ? <>
        <label>Código do representante<input value={code} onChange={event => { setCode(event.target.value); setReserved(false); }} autoComplete="off" required minLength={24} maxLength={24} /></label>
        <button type="button" className="saas-secondary" disabled={busy || reserved || code.length !== 24} onClick={() => { void action(async () => {
          await write('/commerce/representative/reserve/', { key, representative_code: code }); setReserved(true);
        }); }}>{reserved ? 'Código reservado' : 'Reservar código'}</button>
        <p>A equipe confirma a condição comercial das placas. O representante entrega e instala sem frete.</p>
      </> : <>
        {!data.shipping_ready && <p role="status">A entrega por transportadora está indisponível no momento.</p>}
        <label>Pagamento das plaquinhas e frete<select value={paymentMethod} onChange={event => setPaymentMethod(event.target.value)}><option value="PIX">Pix</option><option value="CARD">Cartão à vista</option></select></label>
      </>}
      {rows.map(row => <fieldset key={row.unit}>
        <legend>{data.units.find(item => item.id === row.unit)?.name}</legend>
        <label>Plaquinhas para esta unidade<input type="number" min={0} max={825} step={1} value={row.quantity} onChange={event => update(row.unit, { quantity: Number(event.target.value), quotes: [], quote: '' })} /></label>
        {channel === 'SHIPPING' && row.quantity > 0 && <>
          <AddressFields values={row.address} change={(name, value) => update(row.unit, { address: { ...row.address, [name]: value }, quotes: [], quote: '' })} />
          <button type="button" className="saas-secondary" disabled={busy || !data.shipping_ready} onClick={() => { void action(async () => {
            const quotes = await write<Quote[]>('/commerce/quotes/', { unit: row.unit, quantity: row.quantity, address: normalizeAddress(row.address) });
            if (!quotes.length) throw new Error('Nenhum serviço disponível para esta remessa.');
            update(row.unit, { quotes, quote: quotes[0]?.id ?? '' });
          }); }}>Cotar frete</button>
          {row.quotes.length > 0 && <label>Serviço de entrega<select value={row.quote} onChange={event => update(row.unit, { quote: event.target.value })}>{row.quotes.map(quote => <option key={quote.id} value={quote.id}>{quote.name} · {quote.days} dias · {money(quote.cents)}</option>)}</select></label>}
        </>}
      </fieldset>)}
      {plan && typeof limit === 'number' && data.units.length < limit && <div className="saas-actions">
        <label>Nome da unidade adicional<input value={unit} maxLength={120} onChange={event => setUnit(event.target.value)} /></label>
        <button type="button" className="saas-secondary" disabled={busy || !unit.trim()} onClick={() => { void action(async () => {
          const result = await write<{ id: string; name: string }>('/commerce/units/', { name: unit, key: randomUUID() });
          setData({ ...data, units: [...data.units, result] }); setRows(current => [...current, newSelection(result.id)]); setUnit('');
        }); }}>Adicionar unidade</button>
      </div>}
      {plan && <>
        <label>CPF ou CNPJ para cobrança<input name="tax_id" inputMode="numeric" maxLength={18} required /></label>
        <label>Pagamento da mensalidade futura<select value={method} onChange={event => setMethod(event.target.value)}>
          <option value="PIX">Pix mensal manual</option>
          <option value="PIX_OFFER" disabled={!data.pix_offer}>Pix com oferta de autorização{data.pix_offer ? '' : ' · indisponível'}</option>
          <option value="CARD" disabled={!data.card_recurring || !window.isSecureContext || window.location.protocol !== 'https:'}>Cartão recorrente · autorização separada</option>
        </select></label>
        {method === 'PIX_OFFER' && <p>Até a confirmação pelo banco, aceito pagar cada mensalidade manualmente por Pix.</p>}
      </>}
      <dl className="saas-metrics">
        <div><dt>A pagar agora</dt><dd>{channel === 'REPRESENTATIVE' ? 'Condição presencial em análise' : quoted && data.plate_cents !== null ? money(selected.reduce((total, row) => total + row.quantity, 0) * data.plate_cents + freight) : 'Aguardando cotação'}</dd></div>
        {quoted && channel === 'SHIPPING' && <div><dt>Frete total</dt><dd>{money(freight)}</dd></div>}
        {plan && <div><dt>Mensalidade futura</dt><dd>{money(monthly)}</dd></div>}
      </dl>
      {plan && <><p>A primeira mensalidade vence um mês após a ativação da primeira unidade. Uma entrega confirmada pela transportadora pode ativar a unidade.</p>
        <label><input type="checkbox" name="accepted" required /> Aceito a contratação, a forma de pagamento futura e as condições de ativação. <a href="/termos">Termos de uso</a> · <a href="/privacidade">Privacidade</a></label>
      </>}
      <PrimaryAction pending={busy} disabled={selected.length === 0 || (channel === 'SHIPPING' && (!data.shipping_ready || !quoted))}>Confirmar pedido</PrimaryAction>
    </form>}
  </section>;
}

const financialLabels: Record<string, string> = {
  PENDING: 'Aguardando pagamento ou condição comercial', CREATING: 'Preparando pagamento', OPEN: 'Aguardando pagamento',
  REVIEW: 'Em conciliação', PAID: 'Pagamento confirmado', BONIFIED: 'Bonificação aprovada', EXTERNAL_PAID: 'Pagamento presencial confirmado',
  REFUNDED: 'Estornado', PAYMENT_DISPUTED: 'Pagamento em análise',
};

const cardFields = [
  ['holderName', 'Nome como no cartão', 'cc-name'], ['number', 'Número do cartão', 'cc-number'], ['expiryMonth', 'Mês de validade', 'cc-exp-month'],
  ['expiryYear', 'Ano de validade (4 dígitos)', 'cc-exp-year'], ['ccv', 'Código de segurança', 'cc-csc'],
  ['name', 'Nome do titular', 'name'], ['email', 'E-mail do titular', 'email'], ['cpfCnpj', 'CPF ou CNPJ do titular', 'off'],
  ['postalCode', 'CEP do titular', 'postal-code'], ['addressNumber', 'Número do endereço', 'off'], ['phone', 'Telefone com DDD', 'tel'],
] as const;

export default function PhysicalOrders({ admin = false, bar = false }: { admin?: boolean; bar?: boolean }) {
  const [data, setData] = useState<Commerce>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [pix, setPix] = useState<{ id: string; encodedImage: string; payload: string }>();
  const [more, setMore] = useState(false);
  const [card, setCard] = useState(false);
  const [receipt, setReceipt] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    void read<Commerce>('/commerce/orders/', abort.signal).then(setData).catch(() => { /* Billing access is shown by the parent. */ });
    return () => abort.abort();
  }, []);
  async function action(work: () => Promise<unknown>) {
    if (busy) return;
    setBusy(true); setError('');
    try { await work(); setData(await read<Commerce>('/commerce/orders/')); }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.'); }
    finally { setBusy(false); }
  }
  if (!data?.contract) return null;
  const contract = data.contract;
  const canBuy = !contract.cancel_requested && (!contract.digital_pilot || (data.enabled && contract.sync_state === 'SYNCED'));
  if (contract.digital_pilot && data.orders.length === 0 && (!admin || !canBuy)) return null;
  const pending = [...data.orders].reverse().flatMap(order => order.shipments).find(row => row.unit === data.current_unit && !row.disputed_at && !row.accepted_at && !row.delivered_at);
  if (bar) {
    if (!pending || data.unit_active || contract.cancel_requested) return null;
    return <div className="saas-activation-bar">
      {error && <p role="alert">{error}</p>}
      {receipt ? <form onSubmit={event => {
        event.preventDefault(); void action(async () => {
          await write('/commerce/shipments/' + pending.id + '/', { action: 'ACCEPT', accepted: true });
          setReceipt(false);
        });
      }}><label><input type="checkbox" required /> Recebi as {pending.quantity} plaquinhas de {pending.unit_name}. A primeira ativação inicia o prazo de um mês para o primeiro vencimento.</label>
        <div className="saas-actions"><button className="saas-primary" disabled={busy}>Confirmar ativação</button><button type="button" className="saas-secondary" onClick={() => setReceipt(false)}>Voltar</button></div>
      </form> : <button type="button" className="saas-primary" onClick={() => setReceipt(true)}>Ativar TapServe · {pending.unit_name}</button>}
    </div>;
  }
  return <div className="saas-card">
    <h2>Plaquinhas e ativação</h2>
    <p>Primeira mensalidade {contract.first_due ? dateLabel(contract.first_due) : 'um mês após a primeira ativação'}.</p>
    {['PENDING', 'REVIEW', 'BLOCKED'].includes(contract.sync_state) && <p role="status">A assinatura está aguardando confirmação do Asaas.</p>}
    {error && <ErrorState message={error} />}
    {!contract.cancel_requested && contract.method === 'CARD' && data.card_recurring && window.location.protocol === 'https:' && <>
      <button type="button" className="saas-secondary" onClick={() => setCard(!card)}>{card ? 'Fechar autorização' : contract.card_authorized ? 'Atualizar cartão recorrente' : 'Autorizar cartão recorrente'}</button>
      {card && <form className="saas-inline-form" onSubmit={event => {
        event.preventDefault(); const form = event.currentTarget;
        const entries = Object.fromEntries(new FormData(form)) as Record<string, string>;
        const field = (name: string) => (entries[name] ?? '').trim();
        const digits = (name: string) => field(name).replace(/\D/g, '');
        void action(async () => {
          try { await write('/commerce/contract/card/', {
            accepted: true,
            credit_card: { holderName: field('holderName'), number: digits('number'), expiryMonth: digits('expiryMonth'), expiryYear: digits('expiryYear'), ccv: digits('ccv') },
            holder: { name: field('name'), email: field('email'), cpfCnpj: digits('cpfCnpj'), postalCode: digits('postalCode'), addressNumber: field('addressNumber'), phone: digits('phone') },
          }); setCard(false); } finally { form.reset(); }
        });
      }}>
        <div className="saas-columns">{cardFields.map(([name, label, complete]) => <label key={name}>{label}<input name={name} autoComplete={complete} type={name === 'ccv' ? 'password' : name === 'email' ? 'email' : 'text'} required maxLength={name === 'ccv' ? 4 : 100} /></label>)}</div>
        <label><input type="checkbox" required /> Autorizo as mensalidades futuras neste cartão.</label><PrimaryAction pending={busy}>Enviar autorização ao Asaas</PrimaryAction>
      </form>}
    </>}
    {!contract.cancel_requested && contract.method !== 'PIX' && contract.sync_state !== 'SYNCED' && contract.sync_state !== 'REVIEW' && <form onSubmit={event => {
      event.preventDefault(); void action(() => write('/commerce/contract/action/', { action: 'PIX_FALLBACK', accepted: true }));
    }}><label><input type="checkbox" required /> Aceito pagar a mensalidade manualmente por Pix.</label><button className="saas-secondary" disabled={busy}>Alterar para Pix mensal</button></form>}
    {!contract.cancel_requested && contract.method === 'PIX_OFFER' && contract.sync_state === 'SYNCED' && <form onSubmit={event => {
      event.preventDefault(); void action(() => write('/commerce/contract/action/', { action: 'CANCEL_PIX', accepted: true }));
    }}><label><input type="checkbox" required /> Confirmo o cancelamento do débito automático e o pagamento manual.</label><button className="saas-secondary" disabled={busy}>Cancelar autorização Pix Automático</button></form>}
    {data.orders.map(order => <article key={order.id} className="saas-card">
      <h3>{order.channel === 'SHIPPING' ? 'Entrega no endereço' : 'Entrega por representante'}</h3>
      <p>{financialLabels[order.financial_state] ?? order.financial_state} · {order.total_cents === null ? 'Valor em análise' : money(order.total_cents)}</p>
      {order.checkout_url && <a href={order.checkout_url}>Pagar plaquinhas no Asaas</a>}
      {!['PAID', 'BONIFIED', 'EXTERNAL_PAID', 'REFUNDED'].includes(order.financial_state) && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(() => write('/commerce/orders/' + order.id + '/payment/', {})); }}>Atualizar pagamento das plaquinhas</button>}
      {order.can_pix && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void action(async () => {
        const value = await read<{ encodedImage: string; payload: string }>('/commerce/orders/' + order.id + '/payment/');
        setPix({ id: order.id, ...value });
      }); }}>Mostrar Pix das plaquinhas</button>}
      {pix?.id === order.id && order.can_pix && <div className="saas-card"><img width={180} height={180} src={'data:image/png;base64,' + pix.encodedImage} alt="QR Code do pagamento das plaquinhas" /><label>Pix Copia e Cola<input readOnly value={pix.payload} onFocus={event => event.target.select()} /></label></div>}
      {order.shipments.map(row => <details key={row.id}><summary>{row.unit_name} · volume {row.parcel} · {row.quantity} plaquinhas {row.active ? '· Unidade ativada' : ''}</summary>
        <p>{row.disputed_at ? 'Entrega em análise' : row.delivered_at ? 'Entrega confirmada pela transportadora' : row.representative_delivered_at ? 'Entrega registrada pelo representante' : 'Aguardando entrega'}{row.tracking ? ' · Rastreio ' + row.tracking : ''}</p>
        {row.cases.map(item => <p key={item.id}>{item.kind} · {item.state} {item.tracking}</p>)}
        <form className="saas-inline-form" onSubmit={event => {
          event.preventDefault(); const fields = new FormData(event.currentTarget);
          void action(() => write('/commerce/shipments/' + row.id + '/', { action: fields.get('action'), reason: fields.get('reason') }));
        }}><label>Atendimento<select name="action"><option value="DISPUTE">Não recebi minhas plaquinhas</option><option value="RETURN">Solicitar devolução</option><option value="REPLACEMENT">Solicitar troca ou reposição</option></select></label>
          <label>Motivo<input name="reason" required maxLength={300} /></label><button className="saas-secondary" disabled={busy}>Enviar solicitação</button>
        </form>
      </details>)}
    </article>)}
    {admin && canBuy && <>
      <button type="button" className="saas-secondary" onClick={() => setMore(!more)} aria-expanded={more}>{more ? 'Fechar novo pedido' : 'Comprar mais plaquinhas'}</button>
      {more && <PhysicalCheckout monthly={0} />}
    </>}
  </div>;
}
