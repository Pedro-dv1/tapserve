import { useEffect, useState } from 'react';
import { ErrorState, LoadingSkeleton } from '../../components/Interface';
import { request } from '../../lib/api';
import { displaySettlementMoney as money } from './SessionSettlement';
import './receipt.css';

type Statement = {
  id: string; company: string; unit: string; points: string[]; timezone: string;
  opened_at: string; closed_at: string | null;
  items: { id: string; name: string; quantity: number; unit_price: string; total: string;
    options: { name: string; price: string }[] }[];
  payments: { id: string; method: string; amount: string; reversed: boolean; created_at: string }[];
  consumption: string; received: string; remaining: string;
};

export default function SessionReceipt({ sessionId }: { sessionId: string }) {
  const [statement, setStatement] = useState<Statement | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [paper, setPaper] = useState('a4');
  useEffect(() => {
    const controller = new AbortController();
    void request(`/api/v1/staff/sessions/${sessionId}/statement/`, 'GET', undefined, controller.signal)
      .then(result => { if (!controller.signal.aborted) setStatement(result as Statement); })
      .catch(cause => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível abrir a conta.'); });
    return () => controller.abort();
  }, [sessionId, attempt]);

  if (error) return <main><ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} /></main>;
  if (!statement) return <main><LoadingSkeleton variant="orders" /></main>;
  const date = (value: string) => new Date(value).toLocaleString('pt-BR', { timeZone: statement.timezone });
  return <main className={`session-receipt paper-${paper}`}>
    <div className="receipt-controls">
      <label>Papel<select value={paper} onChange={event => setPaper(event.target.value)}>
        <option value="a4">A4</option><option value="80">Térmico de 80 mm</option><option value="58">Térmico de 58 mm</option>
      </select></label>
      <button type="button" onClick={() => window.print()}>Imprimir conta</button>
    </div>
    <header>
      <h1>{statement.company}</h1>
      <p>{statement.unit} · {statement.points.join(', ')}</p>
      <p>Atendimento {statement.id}</p>
      <p>Abertura {date(statement.opened_at)}{statement.closed_at && <><br />Encerramento {date(statement.closed_at)}</>}</p>
      <strong>Demonstrativo de consumo · Documento não fiscal</strong>
    </header>
    <table>
      <thead><tr><th scope="col">Item</th><th scope="col">Qtd.</th><th scope="col">Total</th></tr></thead>
      <tbody>{statement.items.map(item => <tr key={item.id}>
        <td>{item.name}<br />{money(item.unit_price)} por unidade
          {item.options.length > 0 && <ul>{item.options.map((option, index) => <li key={index}>{option.name} (+{money(option.price)})</li>)}</ul>}
        </td><td>{item.quantity}</td><td>{money(item.total)}</td>
      </tr>)}</tbody>
    </table>
    {statement.payments.length > 0 && <section><h2>Recebimentos declarados</h2><ul>{statement.payments.map(row => <li key={row.id}>
      {date(row.created_at)} · {row.method} · {row.reversed && 'Reversão '}{money(row.amount)}
    </li>)}</ul></section>}
    <dl>
      <div><dt>Consumo</dt><dd>{money(statement.consumption)}</dd></div>
      <div><dt>Recebido</dt><dd>{money(statement.received)}</dd></div>
      <div><dt>Saldo</dt><dd>{money(statement.remaining)}</dd></div>
    </dl>
  </main>;
}
