import { useEffect, useRef, useState } from 'react';
import { createPortal, flushSync } from 'react-dom';
import { request } from '../../lib/api';
import { decodeBatches } from '../customer/orderData';
import type { Batch } from '../customer/orderData';

const ticketStyles = `
  html, body { margin: 0; background: white; }
  .kitchen-ticket {
    display: flow-root;
    width: 72mm;
    max-width: 100%;
    margin-inline: auto;
    padding-block: 2mm;
    color: black;
    font: 11pt/1.3 monospace;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
  }
  .kitchen-ticket h1 { margin: 0 0 2mm; font: bold 14pt/1.2 monospace; }
  .kitchen-ticket p { margin: 1mm 0; }
  .kitchen-ticket ul { padding: 0; margin: 2mm 0; list-style: none; }
  .kitchen-ticket li { break-inside: avoid; border-top: 1px dashed black; padding: 2mm 0; }
  @page { size: 80mm 297mm; margin: 0; }
`;

export default function PrintOrder({ id }: { id: string }) {
  const pending = useRef<AbortController | null>(null);
  const preview = useRef<Window | null>(null);
  const ticketElement = useRef<HTMLElement>(null);
  const paperRule = useRef<HTMLStyleElement>(null);
  const [ticket, setTicket] = useState<{ batch: Batch; page: Document } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  useEffect(() => () => {
    pending.current?.abort();
    const popup = preview.current;
    preview.current = null;
    popup?.close();
  }, []);

  async function print() {
    if (pending.current) return;
    preview.current?.close();
    // Print preview uses the top-level URL for its automatic footer.
    const popup = window.open('', '_blank');
    if (!popup) {
      setError('Permita abrir a janela de impressão para imprimir a comanda.');
      return;
    }
    preview.current = popup;
    const page = popup.document;
    page.title = 'Comanda';
    page.documentElement.lang = 'pt-BR';
    const controller = new AbortController();
    pending.current = controller;
    setError('');
    setBusy(true);
    const close = () => {
      if (preview.current !== popup) return;
      preview.current = null;
      setTicket(null);
      popup.close();
    };
    try {
      const result = await request(`/api/v1/staff/orders/${id}/print/`, 'GET', undefined, controller.signal);
      const [batch] = decodeBatches({ results: [result] }).results;
      if (batch?.id !== id) throw new Error('Pedido inválido para impressão.');
      if (!controller.signal.aborted && !popup.closed) {
        flushSync(() => setTicket({ batch, page }));
        if (ticketElement.current && paperRule.current) {
          const height = Math.ceil(ticketElement.current.getBoundingClientRect().height * 25.4 / 96);
          // Keep a rounding allowance and let long tickets continue on another page.
          paperRule.current.textContent = `@page { size: 80mm ${Math.min(height + 1, 297)}mm; margin: 0; }`;
        }
        popup.addEventListener('afterprint', close, { once: true });
        popup.focus();
        popup.print();
      }
    } catch (cause) {
      if (!controller.signal.aborted && !popup.closed) {
        close();
        setError(cause instanceof Error ? cause.message : 'Não foi possível imprimir o pedido.');
      }
    } finally {
      pending.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <div>
    <button type="button" className="secondary" disabled={busy} onClick={() => { void print(); }}>{busy ? 'Abrindo impressão…' : 'Imprimir'}</button>
    {error && <p role="alert" className="error">{error}</p>}
    {ticket && createPortal(<><style>{ticketStyles}</style><style ref={paperRule} media="print" /></>, ticket.page.head)}
    {ticket && createPortal(<article className="kitchen-ticket" ref={ticketElement}>
      <h1>Pedido #{ticket.batch.id.slice(0, 8)}</h1>
      <p><strong>{ticket.batch.point_names?.join(' + ') || 'Atendimento da unidade'}</strong></p>
      {ticket.batch.notes && <p>Observações do pedido: {ticket.batch.notes}</p>}
      <ul>{ticket.batch.items.map(item => <li key={item.id}>
        <strong>{item.quantity} × {item.name}</strong>
        {item.status === 'CANCELLED' && <strong> · Cancelado</strong>}
        {item.status === 'REJECTED' && <strong> · Recusado</strong>}
        {item.fulfillment_mode === 'TAKEAWAY' && <p>Para levar</p>}
        {item.participant_name && <p>Para {item.participant_name}</p>}
        {item.option_names.length > 0 && <p>Adicionais: {item.option_names.join(', ')}</p>}
        {item.notes && <p>Observações: {item.notes}</p>}
      </li>)}</ul>
    </article>, ticket.page.body)}
  </div>;
}
