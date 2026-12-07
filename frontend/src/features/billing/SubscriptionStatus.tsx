import { useEffect, useRef, useState } from 'react';
import { ErrorState, LoadingSkeleton } from '../../components/Interface';
import { ApiError, decodeContext } from '../../lib/api';
import type { StaffContext } from '../../lib/api';
import { clearManualDrafts } from '../../lib/manualDrafts';
import { contact } from '../../legal/contact';
import { staffHome } from '../staff/navigation';
import { dateLabel, money, read, syncSubscription, write } from './api';
import type { Billing, Page, Payment } from './api';
import { Field, OwnerFrame } from './OwnerForm';
import PaymentDetails from './PaymentDetails';
import PhysicalOrders from './PhysicalOrders';
import { focusField } from './validation';

export default function SubscriptionStatus() {
  const [staff, setStaff] = useState<StaffContext | null>(null);
  const [billing, setBilling] = useState<Billing | null>(null);
  const [payments, setPayments] = useState<Page<Payment> | null>(null);
  const [latest, setLatest] = useState<Payment | undefined>();
  const [page, setPage] = useState(1);
  const [attempt, retry] = useState(0);
  const [error, setError] = useState('');
  const [syncError, setSyncError] = useState('');
  const [updated, setUpdated] = useState(false);
  const [recoveringPix, setRecoveringPix] = useState(false);
  const [pending, setPending] = useState<'sync' | 'logout' | 'cancel' | null>(null);
  const [cancel, setCancel] = useState(false);
  const [reasonError, setReasonError] = useState('');
  const [cancellationRequested, setCancellationRequested] = useState(false);
  const changing = useRef(false);
  const identity = useRef('');
  const pixRecovery = useRef('');
  const busy = pending !== null;

  useEffect(() => {
    if (busy) return;
    setRecoveringPix(false);
    const controller = new AbortController();
    let loading = false;
    let waitingForPayment = false;
    async function load() {
      if (loading || controller.signal.aborted) return;
      loading = true;
      try {
        const context = decodeContext(await read('/staff/me/', controller.signal));
        if (controller.signal.aborted) return;
        const key = context.staff.id + ':' + context.unit_id;
        if (key !== identity.current) {
          identity.current = key;
          setBilling(null); setPayments(null); setLatest(undefined);
          setCancellationRequested(false); setCancel(false); setReasonError('');
        }
        setStaff(context);
        if (context.staff.role === 'OWNER' && context.auth_strength === 'password') {
          let value = await read<Billing>('/billing/subscription/', controller.signal);
          if (controller.signal.aborted) return;
          setBilling(value);
          const current = value.subscription;
          if (
            current?.status === 'PENDING_PAYMENT' && current.method !== 'CARD' &&
            current.checkout?.status === 'OPEN' && !value.pix_payment && pixRecovery.current !== key
          ) {
            pixRecovery.current = key;
            setRecoveringPix(true);
            try {
              value = await syncSubscription(controller.signal);
              if (controller.signal.aborted) return;
              setBilling(value);
            } catch (cause) {
              if (controller.signal.aborted) return;
              if (cause instanceof ApiError && [401, 403].includes(cause.status)) throw cause;
              if (!(cause instanceof ApiError && cause.status === 429)) {
                setSyncError('Não foi possível recuperar a cobrança Pix no Asaas. Tente atualizar a situação.');
              }
            } finally {
              if (!controller.signal.aborted) setRecoveringPix(false);
            }
          }
          if (value.pix_payment || value.financial_access) setSyncError('');
          waitingForPayment = value.subscription?.status === 'PENDING_PAYMENT' || Boolean(value.pix_payment);
          if (value.subscription) {
            const charges = await read<Page<Payment>>('/billing/payments/?page=' + page, controller.signal);
            if (controller.signal.aborted) return;
            setPayments(charges);
            if (page === 1) setLatest(charges.results[0]);
          }
        } else {
          waitingForPayment = false;
          setBilling(null); setPayments(null); setLatest(undefined);
        }
        setError('');
      } catch (cause) {
        if (controller.signal.aborted) return;
        if (cause instanceof ApiError && [401, 403].includes(cause.status)) {
          setBilling(null); setPayments(null); setLatest(undefined);
          if (cause.status === 401) { window.location.replace('/login'); return; }
        }
        setError(cause instanceof Error ? cause.message : 'Não foi possível consultar a assinatura.');
      } finally { loading = false; }
    }
    function refreshVisible() { if (!document.hidden) void load(); }
    void load();
    const timer = window.setInterval(() => { if (waitingForPayment) refreshVisible(); }, 12000);
    document.addEventListener('visibilitychange', refreshVisible);
    return () => {
      controller.abort();
      window.clearInterval(timer);
      document.removeEventListener('visibilitychange', refreshVisible);
    };
  }, [attempt, busy, page]);

  async function run(action: NonNullable<typeof pending>, reason?: string) {
    if (changing.current) return;
    changing.current = true;
    setPending(action); setSyncError(''); setUpdated(false);
    try {
      if (action === 'logout') {
        await write('/staff/logout/', {});
        try { clearManualDrafts(sessionStorage); } catch { /* The session has already ended. */ }
        window.location.replace('/login');
      } else if (action === 'cancel') {
        await write('/billing/cancel/', { reason });
        setCancel(false); setCancellationRequested(true);
      } else {
        setBilling(await syncSubscription());
        setPage(1);
        setUpdated(true);
      }
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 401) { window.location.replace('/login'); return; }
      setSyncError(cause instanceof ApiError && cause.status === 503
        ? 'Não foi possível consultar o Asaas agora. Tente novamente em instantes.'
        : cause instanceof Error ? cause.message : 'Não foi possível concluir a ação.');
    } finally { changing.current = false; setPending(null); }
  }

  const owner = staff?.staff.role === 'OWNER' && staff.auth_strength === 'password';
  const sub = billing?.subscription;
  const pixPayment = billing?.pix_payment;
  const history = payments?.results.filter(payment => payment.id !== pixPayment?.id);
  const allowed = !error && (owner ? billing?.financial_access === true : staff?.financial_access === true);
  const retryable = sub?.status === 'PENDING_PAYMENT' && sub.checkout?.retryable;
  const processing = sub?.status === 'PENDING_PAYMENT' && (sub.checkout?.status === 'REVIEW' ||
    sub.checkout?.status === 'PAID' || ['AUTHORIZED', 'AWAITING_RISK_ANALYSIS', 'AMOUNT_MISMATCH'].includes(latest?.status ?? ''));
  const overdue = sub?.status === 'PAST_DUE' || (pixPayment ?? latest)?.status === 'OVERDUE';
  let title = 'Situação da assinatura';
  let description = '';
  if (sub?.status === 'CANCELED' || (sub?.status === 'CANCEL_SCHEDULED' && !allowed && !error)) {
    title = 'Assinatura cancelada';
    description = 'Fale com o suporte para verificar as opções de reativação.';
  } else if (sub?.status === 'SUSPENDED') {
    title = 'Assinatura suspensa';
    description = 'Verifique as cobranças pendentes abaixo ou fale com o suporte para regularizar o acesso.';
  } else if (retryable) {
    title = 'Contratação não concluída';
    description = 'Você pode voltar aos planos e tentar a contratação novamente.';
  } else if (processing) {
    title = 'Pagamento em processamento';
    description = 'Estamos aguardando a confirmação financeira. Consulte novamente em instantes.';
  } else if (overdue) {
    title = 'Pagamento em atraso';
    description = allowed ? 'Seu acesso segue disponível durante o período de tolerância.' : 'Consulte a cobrança existente para regularizar o acesso.';
  } else if (pixPayment && allowed) {
    title = 'Mensalidade em aberto';
    description = 'Pague a cobrança Pix abaixo para manter a assinatura em dia.';
  } else if (allowed) {
    title = sub?.digital_pilot && sub.status === 'PENDING_ACTIVATION' ? 'Ativação digital pendente' : sub?.status === 'ACTIVE' ? 'Pagamento confirmado' : 'Acesso disponível';
    description = sub?.digital_pilot && sub.status === 'PENDING_ACTIVATION'
      ? 'Abra o painel para revisar a configuração e acompanhar a publicação.'
      : 'Seu acesso ao painel está liberado.';
  } else if (sub) {
    title = 'Aguardando pagamento';
    description = 'O painel será liberado quando o pagamento for confirmado.';
  } else if (!error && staff) {
    description = owner ? (billing ? 'Escolha um plano para ativar o acesso ao painel.' : '') : 'Peça ao responsável pela assinatura da empresa para verificar a situação. Somente o titular pode consultar as cobranças.';
  }

  return <OwnerFrame>
    <h1>{title}</h1>
    {description && <p role="status">{description}</p>}
    {error && <ErrorState message={error} retry={() => retry(value => value + 1)} />}
    {syncError && <ErrorState message={syncError} />}
    {updated && <p role="status" className="saas-notice">Situação atualizada.</p>}
    {(!staff || (owner && !billing)) && !error && <LoadingSkeleton variant="staff" />}
    {sub && <section className="saas-card" aria-label="Plano contratado">
      <div className="saas-payment-meta"><div><h2>{sub.plan.name}</h2><p>{money(sub.monthly_cents)} por mês · {sub.method_label}</p></div><span>{sub.label}</span></div>
      {sub.next_due_date && <p>Vencimento em {dateLabel(sub.next_due_date)}</p>}
      {sub.paid_until && <p>Período pago até {dateLabel(sub.paid_until)}</p>}
      {sub.status === 'PENDING_PAYMENT' && sub.method === 'PIX_OFFER' && <p>Se o banco oferecer Pix Automático, confirme a autorização no aplicativo. Você também pode pagar só esta mensalidade.</p>}
      {sub.status === 'PENDING_PAYMENT' && sub.checkout?.url && <a href={sub.checkout.url}>Continuar no checkout do Asaas</a>}
    </section>}
    {!error && sub && pixPayment && <PaymentDetails key={pixPayment.id} payment={pixPayment} planName={sub.plan.name} />}
    {!error && !pixPayment && sub?.status === 'PENDING_PAYMENT' && sub.method !== 'CARD' && sub.checkout?.status === 'OPEN' &&
      <p className="saas-notice" role="status">{recoveringPix ? 'Buscando a cobrança Pix no Asaas…' : 'A cobrança Pix vai aparecer aqui assim que for disponibilizada pelo Asaas. Você pode atualizar a situação.'}</p>}
    <div className="saas-actions">
      {allowed && staff && <a className="saas-primary" href={owner ? '/admin' : staffHome(staff)}>Abrir painel</a>}
      {allowed && owner && sub && <a href="/admin/assinatura">Gerenciar assinatura</a>}
      {!error && billing && ((!sub && !allowed) || retryable) && <a className="saas-primary" href="/contratar">{retryable ? 'Tentar contratação novamente' : 'Escolher plano'}</a>}
      {staff && <button className="saas-secondary" type="button" disabled={busy || recoveringPix} onClick={() => {
        if (sub) void run('sync');
        else retry(value => value + 1);
      }}>{pending === 'sync' ? 'Consultando…' : 'Atualizar situação'}</button>}
      {!error && sub?.can_cancel && !cancellationRequested && <button className="saas-secondary" type="button" disabled={busy} onClick={() => setCancel(value => !value)} aria-expanded={cancel}>Cancelar renovação</button>}
    </div>
    {cancellationRequested && <p className="saas-notice" role="status">Solicitação registrada. Acompanhe a confirmação do Asaas nesta página.</p>}
    {cancel && sub?.can_cancel && <form className="saas-card" noValidate onSubmit={event => {
      event.preventDefault();
      const source = event.currentTarget;
      const reason = String(new FormData(source).get('reason') ?? '').trim();
      if (reason) void run('cancel', reason);
      else { setReasonError('Informe o motivo do cancelamento.'); focusField(source, 'reason'); }
    }}>
      <p>{sub.digital_pilot ? 'O cancelamento interrompe novos atendimentos por QR Code. Acompanhe a situação financeira nesta página.' : sub.commercial ? 'O cancelamento interrompe novos atendimentos por QR Code e NFC. As plaquinhas já adquiridas ficam com você. Acompanhe a confirmação financeira nesta página.' : 'Após a confirmação do Asaas, a renovação e as cobranças em aberto serão canceladas. O acesso segue disponível durante o período pago autorizado.'}</p>
      <Field label="Motivo do cancelamento" name="reason" required maxLength={300} error={reasonError} onChange={event => {
        if (event.target.value.trim()) setReasonError('');
      }} />
      <button className="saas-primary" disabled={busy}>{pending === 'cancel' ? 'Enviando…' : 'Confirmar cancelamento'}</button>
    </form>}
    {payments && history && (history.length > 0 || !pixPayment || payments.previous || payments.next) && <section className="saas-status-charges" aria-label="Cobranças">
      <h2>Cobranças</h2>
      {history.length === 0 && !pixPayment ? <p>Nenhuma cobrança registrada.</p> : history.map(payment => <PaymentDetails key={payment.id} payment={payment} />)}
      {(payments.previous || payments.next) && <nav className="saas-actions" aria-label="Páginas de cobranças">
        <button className="saas-secondary" type="button" disabled={busy || !payments.previous} onClick={() => { setPayments(null); setPage(value => value - 1); }}>Anterior</button>
        <span>Página {page}</span>
        <button className="saas-secondary" type="button" disabled={busy || !payments.next} onClick={() => { setPayments(null); setPage(value => value + 1); }}>Próxima</button>
      </nav>}
    </section>}
    <nav className="saas-actions saas-status-footer" aria-label="Ajuda com a assinatura">
      <a href={contact.support} target="_blank" rel="noreferrer">Falar com o suporte</a>
      {staff && <button className="saas-secondary" type="button" disabled={busy} onClick={() => { void run('logout'); }}>Sair</button>}
    </nav>
    {owner && <PhysicalOrders />}
  </OwnerFrame>;
}
