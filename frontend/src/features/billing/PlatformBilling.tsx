import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState, LoadingSkeleton } from '../../components/Interface';
import { dateLabel, money, read, write } from './api';
import type { Page, Subscription } from './api';
import './saas.css';

const sections = [
  ['companies', 'Clientes'], ['subscriptions', 'Assinaturas'], ['payments', 'Cobranças'],
  ['webhooks', 'Webhooks'], ['test', 'Homologação'], ['changes', 'Alterações'], ['audit', 'Auditoria'],
] as const;
type Row = {
  id?: number | string; name?: string; company?: string; owner?: string | null; usage?: { units: number; tables: number };
  subscription?: Subscription | null; onboarding?: string | null; internal?: boolean;
  status?: string; label?: string; plan?: Subscription['plan']; monthly_cents?: number; next_due_date?: string;
  external_id?: string; cents?: number; due_date?: string; event?: string; resource?: string;
  attempts?: number; processed_at?: string | null; error?: string; retry_at?: string;
  action?: string; reason?: string; resolution?: string; resource_id?: string; operator_id?: number; created_at?: string; received_at?: string;
  requested_cents?: number | null; requested_blocks?: number | null; effective_due?: string | null; applying?: boolean;
};
export default function PlatformBilling() {
  const [section, setSection] = useState<(typeof sections)[number][0]>('companies');
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState('');
  const [pending, setPending] = useState(false);
  const [rows, setRows] = useState<Page<Row> | null>(null);
  const [reload, setReload] = useState(0);
  const [target, setTarget] = useState<{ path: string; label: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    const query = new URLSearchParams({ page: String(page), ...(status ? { status } : {}), ...(pending ? { pending: '1' } : {}) });
    void read<Page<Row>>('/platform/billing/' + section + '/?' + query, controller.signal).then(data => {
      if (!controller.signal.aborted) setRows(data);
    }).catch(cause => {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar os registros.');
    });
    return () => controller.abort();
  }, [section, page, status, pending, reload]);
  async function action(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!target || busy) return;
    setBusy(true); setError(''); setNotice('');
    try {
      await write(target.path, { reason: new FormData(event.currentTarget).get('reason') });
      setTarget(null); setNotice('Solicitação registrada.'); setReload(value => value + 1);
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível registrar.'); }
    finally { setBusy(false); }
  }
  return <section className="saas-admin" id="billing">
    <header><p>Administração da plataforma</p><h2>Clientes e faturamento</h2></header>
    <nav className="saas-actions" aria-label="Seções de faturamento">{sections.map(([key, label]) => <button className={section === key ? 'saas-primary' : 'saas-secondary'} type="button" aria-pressed={section === key} key={key} onClick={() => {
      if (section !== key) { setSection(key); setPage(1); setStatus(''); setPending(false); setRows(null); setError(''); setTarget(null); }
    }}>{label}</button>)}</nav>
    {section === 'subscriptions' && <label>Filtrar por situação<select value={status} onChange={event => { setStatus(event.target.value); setPage(1); setRows(null); }}><option value="">Todas</option><option value="PENDING_PAYMENT">Aguardando pagamento</option><option value="ACTIVE">Ativas</option><option value="PAST_DUE">Em atraso</option><option value="SUSPENDED">Suspensas</option><option value="CANCEL_SCHEDULED">Cancelamento programado</option><option value="CANCELED">Canceladas</option></select></label>}
    {section === 'webhooks' && <label className="saas-consent"><input type="checkbox" checked={pending} onChange={event => { setPending(event.target.checked); setPage(1); setRows(null); }} />Apenas eventos pendentes</label>}
    {error && <ErrorState message={error} retry={() => { setError(''); setReload(value => value + 1); }} />}
    {notice && <p className="saas-notice" role="status">{notice}</p>}
    {target && <form className="saas-card saas-inline-form" onSubmit={event => { void action(event); }}><h3>{target.label}</h3><label>Justificativa<input name="reason" required maxLength={300} /></label><div className="saas-actions"><button className="saas-primary" disabled={busy}>Confirmar</button><button type="button" className="saas-secondary" disabled={busy} onClick={() => setTarget(null)}>Voltar</button></div></form>}
    {!rows ? !error && <LoadingSkeleton variant="staff" /> : <>
      {!rows.results.length && <p>Nenhum registro nesta seção.</p>}
      {rows.results.map((row, index) => <article className="saas-card" key={row.id ?? row.external_id ?? index}>
        <div className="saas-payment-meta"><div><h3>{row.name ?? row.company ?? row.event ?? row.action}</h3>
        {section === 'companies' && <p>{row.owner ?? 'Empresa provisionada pela plataforma'} · {row.usage?.units} unidades · {row.usage?.tables} mesas · {row.onboarding ? 'Configuração concluída' : 'Configuração pendente'}</p>}
        {row.plan && <p>{row.plan.name}{row.monthly_cents !== undefined && ' · ' + money(row.monthly_cents)}{row.next_due_date && ' · vence em ' + dateLabel(row.next_due_date)}</p>}
        {row.cents !== undefined && <p>{money(row.cents)} · {dateLabel(row.due_date ?? null)}</p>}
        {row.external_id && <p className="saas-reference">{row.external_id}</p>}
        {row.action && <p>Operador {row.operator_id} · {dateLabel(row.created_at ?? null)} · {row.resource_id}</p>}
        {row.reason && <p>{row.reason}</p>}
        {row.resolution && <p>{row.resolution}</p>}
        {row.event && <p>{row.attempts} tentativa(s) · {dateLabel(row.received_at ?? null)} · {row.error || 'Sem erro registrado'}</p>}
        </div>{(row.label || row.status || row.subscription || row.event) && <span>{row.label || row.status || row.subscription?.label || (row.processed_at ? 'Processado' : 'Pendente')}</span>}</div>
        {section === 'companies' && row.owner && !row.subscription && !row.internal && <button type="button" className="saas-secondary" onClick={() => setTarget({ path: '/platform/billing/test/' + row.id + '/', label: 'Autorizar homologação para ' + row.name })}>Autorizar teste Sandbox</button>}
        {row.internal && <p>Homologação interna autorizada</p>}
        {section === 'changes' && row.requested_cents != null && <p>{money(row.requested_cents)} mensais · {row.requested_blocks} blocos{row.effective_due && ' · ciclo de ' + dateLabel(row.effective_due)}</p>}
        {section === 'changes' && !row.processed_at && <div className="saas-actions">
          {row.requested_cents != null && <button type="button" className="saas-secondary" onClick={() => setTarget({ path: '/platform/billing/changes/' + row.id + '/apply/', label: 'Aplicar no próximo ciclo de ' + row.company })}>{row.applying ? 'Conciliar alteração' : 'Aprovar alteração'}</button>}
          {!row.applying && <button type="button" className="saas-secondary" onClick={() => setTarget({ path: '/platform/billing/changes/' + row.id + '/close/', label: 'Encerrar solicitação de ' + row.company })}>Encerrar sem alterar cobrança</button>}
        </div>}
        {section === 'webhooks' && <button type="button" className="saas-secondary" onClick={() => setTarget({ path: '/platform/billing/webhooks/' + row.id + '/retry/', label: 'Reenfileirar ' + row.event })}>Reenfileirar evento</button>}
      </article>)}
      <nav className="saas-actions" aria-label="Páginas da plataforma"><button type="button" className="saas-secondary" disabled={!rows.previous} onClick={() => { setRows(null); setPage(value => value - 1); }}>Anterior</button><span>Página {page}</span><button type="button" className="saas-secondary" disabled={!rows.next} onClick={() => { setRows(null); setPage(value => value + 1); }}>Próxima</button></nav>
    </>}
  </section>;
}

