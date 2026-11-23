import { useEffect, useRef, useState } from 'react';
import { ErrorState } from '../../components/Interface';
import { ApiError } from '../../lib/api';
import { dateLabel, money, read } from './api';
import type { Payment } from './api';

const statusNames: Record<string, string> = {
  CONFIRMED: 'Confirmado', RECEIVED: 'Recebido', PENDING: 'Pendente', OVERDUE: 'Vencido',
  AUTHORIZED: 'Autorizado', REFUNDED: 'Estornado', REFUND_REQUESTED: 'Estorno solicitado',
  CHARGEBACK_REQUESTED: 'Em contestação', CHARGEBACK_DISPUTE: 'Em contestação',
  DELETED: 'Cancelado', AMOUNT_MISMATCH: 'Em conciliação', AWAITING_RISK_ANALYSIS: 'Em análise',
};
type Pix = { encodedImage: string; payload: string; expirationDate: string | null };
const expirationLabel = new Intl.DateTimeFormat('pt-BR', {
  dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Sao_Paulo',
});

export default function PaymentDetails({ payment, planName }: { payment: Payment; planName?: string }) {
  const featured = planName !== undefined;
  const [pix, setPix] = useState<Pix | null>(null);
  const [attempt, setAttempt] = useState<number | null>(featured ? 0 : null);
  const [busy, setBusy] = useState(featured);
  const [error, setError] = useState('');
  const [copyNote, setCopyNote] = useState('');
  const [expired, setExpired] = useState(false);
  const payloadField = useRef<HTMLTextAreaElement>(null);
  const expiresAt = pix?.expirationDate ? Date.parse(pix.expirationDate) : NaN;
  const usable = payment.pix && !expired && !(expiresAt <= Date.now()) ? pix : null;

  useEffect(() => {
    if (attempt === null || !payment.pix) return;
    const controller = new AbortController();
    setBusy(true); setPix(null); setError(''); setCopyNote(''); setExpired(false);
    void read<Pix>('/billing/payments/' + payment.id + '/pix/', controller.signal).then(value => {
      if (!controller.signal.aborted) setPix(value);
    }).catch(cause => {
      if (controller.signal.aborted) return;
      setError(cause instanceof ApiError && cause.status === 404
        ? 'Esta cobrança mudou. Atualize a situação da assinatura e confira o pagamento.'
        : 'Não foi possível carregar o Pix do Asaas. Tente buscar o QR Code novamente.');
    }).finally(() => {
      if (!controller.signal.aborted) setBusy(false);
    });
    return () => controller.abort();
  }, [attempt, payment.id, payment.pix]);

  useEffect(() => {
    const remaining = expiresAt - Date.now();
    if (remaining > 0 && remaining < 2_147_483_647) {
      const timer = window.setTimeout(() => setExpired(true), remaining);
      return () => window.clearTimeout(timer);
    }
  }, [expiresAt]);

  function showPix() {
    if (!busy) { setBusy(true); setAttempt(value => (value ?? -1) + 1); }
  }
  async function copy() {
    if (!usable || expiresAt <= Date.now()) { setExpired(true); return; }
    try { await navigator.clipboard.writeText(usable.payload); setCopyNote('Código Pix copiado.'); }
    catch {
      payloadField.current?.focus();
      payloadField.current?.select();
      setCopyNote('Código selecionado. Use o comando Copiar do seu dispositivo.');
    }
  }
  return <article className={featured ? 'saas-payment saas-payment-featured' : 'saas-payment'} aria-label={featured ? 'Pagamento Pix' : undefined}>
    <div className="saas-payment-meta">
      <div>
        {featured && <h2>Pagar com Pix</h2>}
        <strong>{money(payment.cents)}</strong>
        <p>{featured ? planName : payment.method} · Vence em {dateLabel(payment.due_date)}</p>
      </div>
      <span>{payment.status === 'PENDING' && featured ? 'Aguardando pagamento' : statusNames[payment.status] ?? 'Em processamento'}</span>
    </div>
    {(payment.instruction_status === 'REFUSED' || payment.instruction_status === 'CANCELLED') && <p>O débito automático não foi realizado. Pague esta cobrança via Pix.</p>}
    {payment.pix && busy && <p className="saas-pix-loading" role="status"><span className="saas-spinner" aria-hidden="true" />Buscando QR Code no Asaas…</p>}
    {payment.pix && pix && !usable && <p role="status">O QR Code expirou. Atualize o código para pagar a mesma cobrança.</p>}
    {usable && <div className="saas-pix">
      <img src={'data:image/png;base64,' + usable.encodedImage} width="208" height="208" alt="QR Code Pix da mensalidade" />
      <div>
        <p>Escaneie o QR Code no app do seu banco ou copie o código completo.</p>
        <label>Pix Copia e Cola<textarea ref={payloadField} readOnly rows={3} value={usable.payload} onFocus={event => event.currentTarget.select()} /></label>
        <button type="button" className="saas-primary" onClick={() => { void copy(); }}>Copiar código</button>
        {Number.isFinite(expiresAt) && <p className="saas-hint">QR Code válido até {expirationLabel.format(expiresAt)} (horário de Brasília).</p>}
        {copyNote && <p role="status">{copyNote}</p>}
      </div>
    </div>}
    {payment.pix && error && <ErrorState message={error} />}
    <div className="saas-actions">
      {payment.pix && !busy && <button type="button" className="saas-secondary" onClick={showPix}>{pix || featured ? 'Atualizar QR Code' : 'Ver QR Code Pix'}</button>}
      {payment.invoice_url && <a href={payment.invoice_url} target="_blank" rel="noreferrer">Abrir fatura no Asaas</a>}
      {payment.receipt_url && <a href={payment.receipt_url} target="_blank" rel="noreferrer">Abrir comprovante do Asaas</a>}
    </div>
  </article>;
}

