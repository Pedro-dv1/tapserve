import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState, LoadingSkeleton } from '../../components/Interface';
import { subscriptionStatusPath } from '../../app/routes';
import { dateLabel, money, read, syncSubscription, write } from './api';
import type { Billing } from './api';
import GoogleLink from './GoogleLink';
import PhysicalOrders from './PhysicalOrders';
import './saas.css';

const checks = [
  ['catalog', 'Publicar um cardápio com produtos disponíveis', '/admin/menu'],
  ['tables', 'Revisar as mesas, os acessos QR e os cartões NFC', '/admin/points'],
  ['counter', 'Vincular o balcão a um cardápio', '/admin/points'],
  ['staff', 'Cadastrar funcionários, se necessário', '/admin/staff'],
  ['production', 'Configurar uma estação de produção e conferir o KDS', '/admin/production'],
] as const;
const notices: Record<string, string> = {
  DUE_SOON: 'Sua próxima mensalidade vence em breve.',
  DUE_TOMORROW: 'Sua mensalidade vence amanhã.',
  DUE_TODAY: 'Sua mensalidade vence hoje.',
  OVERDUE: 'Sua mensalidade está em atraso.',
  SUSPENSION_SOON: 'Regularize sua mensalidade para evitar a suspensão.',
  SUSPENDED: 'A operação está suspensa até a regularização.',
  CONFIRMED: 'Recebemos a confirmação do pagamento.',
};
const authorization: Record<string, string> = {
  CREATED: 'Aguardando autorização do banco', ACTIVE: 'Autorização confirmada pelo banco',
  CANCELLED: 'Autorização cancelada', EXPIRED: 'Autorização expirada', REFUSED: 'Autorização recusada',
};

export default function AdminBilling({ area }: { area: 'resumo' | 'assinatura' }) {
  const [billing, setBilling] = useState<Billing | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(false);
  const [contexts, setContexts] = useState<{ id: string; company: string; unit: string }[]>([]);
  const [addUnit, setAddUnit] = useState(false);
  const [changePlan, setChangePlan] = useState(false);
  const [planTarget, setPlanTarget] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        setBilling(await read<Billing>('/billing/subscription/', controller.signal));
        if (area === 'resumo') setContexts(await read('/auth/contexts/', controller.signal));
      } catch (cause) {
        if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar os dados.');
      }
    }
    void load();
    return () => controller.abort();
  }, [area, attempt]);

  async function save(path: string, body: object, success: string, method: 'POST' | 'PATCH' = 'POST') {
    if (busy) return;
    setBusy(true); setError(''); setNotice('');
    try {
      if (path === '/billing/subscription/') setBilling(await syncSubscription());
      else await write(path, body, method);
      setEditing(false); setAddUnit(false); setChangePlan(false); setNotice(success);
      if (path === '/auth/contexts/') { window.location.replace('/admin'); return; }
      setAttempt(value => value + 1);
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível salvar.'); }
    finally { setBusy(false); }
  }
  const fields = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    return Object.fromEntries(new FormData(event.currentTarget).entries());
  };
  const sub = billing?.subscription;
  const onboarding = billing?.onboarding;
  return <section className="saas-admin">
    <header><p>Gestão do estabelecimento</p><h1>{area === 'resumo' ? 'Visão geral' : 'Assinatura'}</h1></header>
    {error && <ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} />}
    {notice && <p role="status" className="saas-notice">{notice}</p>}
    {area === 'resumo' && <GoogleLink />}
    {area === 'assinatura' && <PhysicalOrders admin />}
    {!billing && !error && <LoadingSkeleton variant="staff" />}
    {billing && !sub && <div className="saas-card"><h2>Assinatura</h2>{onboarding ? <><p>Escolha um plano para ativar sua assinatura.</p><a href="/contratar">Comparar planos</a></> : <p>Esta empresa não tem uma assinatura self-service.</p>}</div>}
    {sub && <div className="saas-card">
      <div className="saas-payment-meta"><div><h2>{sub.plan.name}</h2><p>{money(sub.monthly_cents)} por mês · {sub.method_label}</p></div><span>{sub.label}</span></div>
      <dl className="saas-metrics">
        <div><dt>Próximo vencimento</dt><dd>{dateLabel(sub.next_due_date)}</dd></div>
        <div><dt>Período pago até</dt><dd>{dateLabel(sub.paid_until)}</dd></div>
        <div><dt>Unidades</dt><dd>{billing?.usage.units} de {sub.plan.unit_limit}</dd></div>
        <div><dt>Mesas</dt><dd>{billing?.usage.tables} de {sub.table_limit}</dd></div>
      </dl>
      {billing?.notice && notices[billing.notice] && <p className="saas-notice">{notices[billing.notice]}</p>}
      {sub.method === 'PIX_OFFER' && <p>Pix Automático · {authorization[sub.authorization ?? ''] ?? 'Autorização ainda não confirmada'}. Você pode pagar manualmente na área de assinatura.</p>}
      <div className="saas-actions">
        <a href={subscriptionStatusPath}>Ver cobranças</a>
        {area === 'assinatura' && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void save('/billing/subscription/', {}, 'Situação atualizada.'); }}>Atualizar situação</button>}
        {area === 'resumo' && <a href="/admin/assinatura">Gerenciar assinatura</a>}
        {area === 'assinatura' && billing?.financial_access && !sub.plan.internal && <button type="button" className="saas-secondary" onClick={() => setChangePlan(value => !value)} aria-expanded={changePlan}>Solicitar alteração de plano</button>}
      </div>
      {changePlan && <form className="saas-inline-form" onSubmit={event => { void save('/billing/plan-changes/', fields(event), 'Solicitação enviada para análise. Sua assinatura continua no plano atual até a confirmação.'); }}>
        <p>A equipe verificará as cobranças existentes e, se necessário, pedirá uma nova autorização de pagamento.</p>
        <label>Plano solicitado<select name="plan" required value={planTarget} onChange={event => setPlanTarget(event.target.value)}><option value="">Escolha um plano</option>{(sub.commercial ? [['INITIAL', 'Inicial'], ['COMMERCIAL', 'Comercial'], ['PROFESSIONAL', 'Profissional']] : [['ESSENTIAL', 'Essencial'], ['PRO', 'Pro']]).filter(([code]) => sub.commercial || sub.plan.code !== code).map(([code, name]) => <option key={code} value={code}>{name}</option>)}</select></label>
        {sub.commercial && <label>Blocos de 20 mesas · {money(5990)} por bloco ao mês<input name="extra_blocks" type="number" min={0} max={50} required defaultValue={sub.extra_blocks} /></label>}
        <label>Motivo<input name="reason" required maxLength={300} /></label><button className="saas-primary" disabled={busy}>Enviar solicitação</button>
      </form>}
    </div>}
    {area === 'resumo' && <div className="saas-card">
      <h2>Unidades</h2>
      <div className="saas-actions">{contexts.map(context => <button className="saas-secondary" type="button" disabled={busy} key={context.id} onClick={() => { void save('/auth/contexts/', { id: context.id }, 'Unidade selecionada.'); }}>{context.unit} · {context.company}</button>)}
      {sub && billing?.financial_access && billing.usage.units < sub.plan.unit_limit && <button className="saas-secondary" type="button" onClick={() => setAddUnit(value => !value)} aria-expanded={addUnit}>Adicionar unidade</button>}</div>
      {addUnit && <form className="saas-inline-form" onSubmit={event => { void save('/onboarding/units/', fields(event), 'Unidade cadastrada.'); }}><label>Nome da unidade<input name="name" required maxLength={120} /></label><button className="saas-primary" disabled={busy}>Criar unidade</button></form>}
    </div>}
    {onboarding && area === 'resumo' && <div className="saas-card">
      <div className="saas-payment-meta"><div><h2>Configuração inicial</h2><p>{onboarding.unit_name} · {onboarding.city}, {onboarding.state}</p></div>{onboarding.completed_at && <span>Concluída</span>}</div>
      <button className="saas-secondary" type="button" onClick={() => setEditing(value => !value)} aria-expanded={editing}>Revisar dados do comércio</button>
      {editing && <form className="saas-inline-form" onSubmit={event => { void save('/onboarding/status/', fields(event), 'Dados atualizados.', 'PATCH'); }}>
        <div className="saas-columns"><label>Estabelecimento<input name="name" defaultValue={onboarding.name} required maxLength={120} /></label><label>Primeira unidade<input name="unit_name" defaultValue={onboarding.unit_name} required maxLength={120} /></label></div>
        <div className="saas-columns"><label>Cidade<input name="city" defaultValue={onboarding.city} required maxLength={100} /></label><label>Estado (UF)<input name="state" defaultValue={onboarding.state} required maxLength={2} /></label></div>
        <button className="saas-primary" disabled={busy}>Salvar dados</button>
      </form>}
      {!onboarding.completed_at && <><ul className="saas-checklist">{checks.filter(([key]) => (key !== 'tables' || onboarding.mode !== 'COUNTER') && (key !== 'counter' || onboarding.mode !== 'TABLE')).map(([key, label, href]) => <li key={key}><span aria-label={onboarding.checklist[key] ? 'Concluído' : 'Pendente'}>{onboarding.checklist[key] ? '✓' : '○'}</span><a href={href}>{label}</a></li>)}</ul>
      {billing?.financial_access ? <button className="saas-primary" type="button" disabled={busy || !onboarding.checklist.catalog || !onboarding.checklist.tables || !onboarding.checklist.counter} onClick={() => { void save('/onboarding/complete/', {}, 'Configuração concluída.'); }}>Concluir configuração</button> : <p>O início da operação depende da confirmação do pagamento.</p>}</>}
    </div>}
  </section>;
}

