import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState, Icon, LoadingSkeleton } from '../../components/Interface';
import { subscriptionStatusPath } from '../../app/routes';
import { ApiError } from '../../lib/api';
import type { StaffContext } from '../../lib/api';
import { staffPages } from '../staff/navigation';
import { PageHeader, StatusTag } from '../staff/StaffUI';
import { dateLabel, money, read, syncSubscription, write } from './api';
import type { Billing, PlanList } from './api';
import GoogleLink from './GoogleLink';
import PhysicalOrders from './PhysicalOrders';
import './saas.css';

const checks = [
  ['catalog', 'Publicar o cardápio', '/admin/menu'],
  ['tables', 'Configurar mesas, QR Code e NFC', '/admin/points'],
  ['counter', 'Vincular o balcão a um cardápio', '/admin/points'],
  ['production', 'Configurar uma estação de produção e conferir o KDS', '/admin/production'],
  ['branding', 'Adicionar logotipo (opcional)', '/admin/settings'],
  ['staff', 'Cadastrar funcionários (opcional)', '/admin/staff'],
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

export default function AdminBilling({ area, context }: { area: 'resumo' | 'assinatura'; context: StaffContext }) {
  const activationCode = context.activation_code === true;
  const [billing, setBilling] = useState<Billing | null>(null);
  const [setup, setSetup] = useState<Billing['onboarding'] | undefined>(undefined);
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(false);
  const [contexts, setContexts] = useState<{ id: string; company: string; unit: string }[]>([]);
  const [targetUnit, setTargetUnit] = useState('');
  const [addUnit, setAddUnit] = useState(false);
  const [changePlan, setChangePlan] = useState(false);
  const [planTarget, setPlanTarget] = useState('');
  const [planOptions, setPlanOptions] = useState<PlanList | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        if (activationCode) {
          const progress = await read<Billing['onboarding']>('/onboarding/status/', controller.signal).catch(cause => {
            if (cause instanceof ApiError && cause.status === 404) return null;
            throw cause;
          });
          if (!controller.signal.aborted) setSetup(progress);
        } else setBilling(await read<Billing>('/billing/subscription/', controller.signal));
        if (area === 'resumo') setContexts(await read('/auth/contexts/', controller.signal));
      } catch (cause) {
        if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar os dados.');
      }
    }
    void load();
    return () => controller.abort();
  }, [activationCode, area, attempt]);

  useEffect(() => {
    if (!changePlan) return;
    const controller = new AbortController();
    void read<PlanList>('/billing/plans/', controller.signal)
      .then(value => { if (!controller.signal.aborted) setPlanOptions(value); })
      .catch(cause => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar os planos.'); });
    return () => controller.abort();
  }, [changePlan, attempt]);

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
  const onboarding = activationCode ? setup : billing?.onboarding;
  const setupInCurrentUnit = !activationCode || onboarding?.unit_id === context.unit_id;
  const awaitingActivation = sub?.digital_pilot && sub.status === 'PENDING_ACTIVATION' && Boolean(onboarding?.completed_at);
  const showSetup = Boolean(onboarding && setupInCurrentUnit);
  const requiredChecks = checks.slice(0, 3).filter(([key]) =>
    (key !== 'tables' || onboarding?.mode !== 'COUNTER') && (key !== 'counter' || onboarding?.mode !== 'TABLE'));
  const completed = requiredChecks.filter(([key]) => onboarding?.checklist[key]).length;
  const shortcuts = staffPages(context).filter(page => ['/admin/orders', '/admin/menu', '/admin/points'].includes(page.href));
  const operation = staffPages(context).find(page => page.href === '/admin/operation');
  useEffect(() => {
    if (!awaitingActivation) return;
    const id = window.setTimeout(() => setAttempt(value => value + 1), 8000);
    return () => window.clearTimeout(id);
  }, [awaitingActivation, attempt]);
  return <section className="saas-admin management-overview">
    <PageHeader title={area === 'resumo' ? 'Visão geral' : 'Assinatura'} description={context.company_name}
      action={area === 'resumo' && operation && <a className="management-link management-link-primary" href={operation.href}>Abrir mesas<Icon name="arrow" size={16} /></a>} />
    {error && <ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} />}
    {notice && <p role="status" className="saas-notice">{notice}</p>}
    {!activationCode && area === 'assinatura' && <PhysicalOrders admin />}
    {(activationCode ? setup === undefined : !billing) && !error && <LoadingSkeleton variant="staff" />}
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
      {awaitingActivation && <p role="status">A publicação foi solicitada. O acesso dos clientes será liberado após confirmar a criação da assinatura no Asaas.</p>}
      {sub.method === 'PIX_OFFER' && <p>Pix Automático · {authorization[sub.authorization ?? ''] ?? 'Autorização ainda não confirmada'}. Você pode pagar manualmente na área de assinatura.</p>}
      <div className="saas-actions">
        <a href={subscriptionStatusPath}>Ver cobranças</a>
        {area === 'assinatura' && <button type="button" className="saas-secondary" disabled={busy} onClick={() => { void save('/billing/subscription/', {}, 'Situação atualizada.'); }}>Atualizar situação</button>}
        {area === 'resumo' && <a href="/admin/assinatura">Gerenciar assinatura</a>}
        {area === 'assinatura' && billing?.financial_access && !sub.plan.internal && <button type="button" className="saas-secondary" onClick={() => setChangePlan(value => !value)} aria-expanded={changePlan}>Solicitar alteração de plano</button>}
      </div>
      {changePlan && !planOptions && !error && <LoadingSkeleton variant="staff" />}
      {changePlan && planOptions && <form className="saas-inline-form" onSubmit={event => { void save('/billing/plan-changes/', fields(event), 'Solicitação enviada para análise. Sua assinatura continua no plano atual até a confirmação.'); }}>
        <p>A equipe verificará as cobranças existentes e, se necessário, pedirá uma nova autorização de pagamento.</p>
        <label>Plano solicitado<select name="plan" required value={planTarget} onChange={event => setPlanTarget(event.target.value)}><option value="">Escolha um plano</option>{planOptions.plans.filter(plan => !plan.internal && (sub.commercial || sub.plan.code !== plan.code)).map(plan => <option key={plan.code} value={plan.code}>{plan.name}</option>)}</select></label>
        {sub.commercial && <label>Blocos de {planOptions.extra_tables} mesas · {money(planOptions.extra_cents)} por bloco ao mês<input name="extra_blocks" type="number" min={0} max={planOptions.max_extra_blocks} required defaultValue={sub.extra_blocks} /></label>}
        <label>Motivo<input name="reason" required maxLength={300} /></label><button className="saas-primary" disabled={busy}>Enviar solicitação</button>
      </form>}
    </div>}
    {area === 'resumo' && <div className="management-owner-layout">
      {(showSetup || shortcuts.length > 0) && <div className="management-stack">
        {showSetup && onboarding && <section className="management-panel management-setup">
          <div className="management-header">
            <div><h2>Configuração inicial</h2><p>{onboarding.city}, {onboarding.state}</p></div>
            {onboarding.completed_at && <StatusTag attention={awaitingActivation === true}>{awaitingActivation ? 'Ativação pendente' : 'Configuração concluída'}</StatusTag>}
          </div>
          {!onboarding.completed_at && <>
            <label htmlFor="owner-setup-progress">{completed} de {requiredChecks.length} etapas concluídas</label>
            <progress id="owner-setup-progress" max={requiredChecks.length} value={completed} />
            <ul className="saas-checklist">{requiredChecks.map(([key, label, href]) => <li key={key}>
              <span className={onboarding.checklist[key] ? 'management-step-done' : 'management-step-pending'} aria-hidden="true">
                {onboarding.checklist[key] ? <Icon name="check" size={16} /> : '○'}
              </span>
              <a href={href}>{label}</a><small>{onboarding.checklist[key] ? 'Concluída' : 'Pendente'}</small>
            </li>)}</ul>
            {activationCode || billing?.financial_access ? <button type="button" disabled={busy || !onboarding.checklist.catalog || !onboarding.checklist.tables || !onboarding.checklist.counter}
              onClick={() => { void save('/onboarding/complete/', {}, sub?.digital_pilot ? 'Publicação solicitada.' : 'Configuração concluída.'); }}>
              {activationCode || (sub?.commercial && !sub.digital_pilot) ? 'Concluir configuração' : 'Publicar estabelecimento'}
            </button> : <p>Regularize a contratação para publicar o estabelecimento.</p>}
            <details className="management-disclosure"><summary>Outros ajustes</summary><ul className="management-quick-links">
              {checks.slice(3).map(([key, label, href]) => <li key={key}><a href={href}><Icon name={onboarding.checklist[key] ? 'check' : 'edit'} size={16} />{label}<Icon name="chevron" size={16} /></a></li>)}</ul>
            </details>
          </>}
          <details className="management-disclosure" open={editing} onToggle={event => setEditing(event.currentTarget.open)}>
            <summary>Dados do estabelecimento</summary>
            <form className="saas-inline-form" onSubmit={event => { void save('/onboarding/status/', fields(event), 'Dados atualizados.', 'PATCH'); }}>
              <div className="saas-columns"><label>Estabelecimento<input name="name" defaultValue={onboarding.name} required maxLength={120} /></label><label>Primeira unidade<input name="unit_name" defaultValue={onboarding.unit_name} required maxLength={120} /></label></div>
              <div className="saas-columns"><label>Cidade<input name="city" defaultValue={onboarding.city} required maxLength={100} /></label><label>Estado (UF)<input name="state" defaultValue={onboarding.state} required maxLength={2} /></label></div>
              <div className="management-actions"><button type="submit" disabled={busy}>Salvar dados</button></div>
            </form>
          </details>
        </section>}
        {shortcuts.length > 0 && <section className="management-panel">
          <h2>Acesso rápido</h2>
          <ul className="management-list management-quick-links">{shortcuts.map(page => <li key={page.href}><a href={page.href}><Icon name={page.icon} />{page.label}<Icon name="chevron" size={16} /></a></li>)}</ul>
        </section>}
      </div>}
      <div className="management-stack">
        <section className="management-panel management-unit-picker">
          <div className="management-header"><h2>Unidades</h2><StatusTag>Unidade atual</StatusTag></div>
          <div className="management-list-name"><strong>{context.unit_name}</strong><small>{context.company_name}</small></div>
          {contexts.some(unit => unit.id !== context.staff.id) && <form className="saas-inline-form" onSubmit={event => {
            event.preventDefault();
            if (targetUnit) void save('/auth/contexts/', { id: targetUnit }, 'Unidade selecionada.');
          }}>
            <label>Trocar de unidade<select value={targetUnit} onChange={event => setTargetUnit(event.target.value)} required>
              <option value="">Escolha uma unidade</option>
              {contexts.filter(unit => unit.id !== context.staff.id).map(unit => <option key={unit.id} value={unit.id}>{unit.unit} · {unit.company}</option>)}
            </select></label>
            <div className="management-actions"><button type="submit" className="secondary" disabled={busy || !targetUnit}>Trocar unidade</button></div>
          </form>}
          {(activationCode || (sub && billing?.financial_access && billing.usage.units < sub.plan.unit_limit)) && <details
            className="management-disclosure" open={addUnit} onToggle={event => setAddUnit(event.currentTarget.open)}>
            <summary>Adicionar unidade</summary>
            <form className="saas-inline-form" onSubmit={event => { void save('/onboarding/units/', fields(event), 'Unidade cadastrada.'); }}>
              <label>Nome da unidade<input name="name" required maxLength={120} /></label>
              <div className="management-actions"><button type="submit" disabled={busy}>Criar unidade</button></div>
            </form>
          </details>}
        </section>
        <GoogleLink />
      </div>
    </div>}
  </section>;
}

