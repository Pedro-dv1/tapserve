import { useEffect, useState } from 'react';
import { ErrorState, LoadingSkeleton } from '../../components/Interface';
import { request } from '../../lib/api';
import { displaySettlementMoney as money } from './SessionSettlement';
import { PageHeader } from './StaffUI';

type Group = { name: string; total: string };
type Report = {
  unit: string; start: string; end: string; sales: string; received: string; consumption: string;
  closed: number; orders: number; average: string; canceled: number; pending: string;
  products: (Group & { product_id: string; quantity: number })[];
  categories: Group[]; methods: Group[];
};

const periods = { today: 'Hoje', yesterday: 'Ontem', week: 'Esta semana', month: 'Este mês', year: 'Este ano', custom: 'Personalizado' };
const dateLabel = (value: string) => value.split('-').reverse().join('/');

export default function SalesReport() {
  const [period, setPeriod] = useState('today');
  const [filters, setFilters] = useState('period=today');
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    void request(`/api/v1/admin/reports/sales/?${filters}`, 'GET', undefined, controller.signal)
      .then(result => { if (!controller.signal.aborted) setReport(result as Report); })
      .catch(cause => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar o relatório.'); });
    return () => controller.abort();
  }, [filters, attempt]);

  return <section>
    <PageHeader title="Relatório de vendas" description="Consulte o consumo, as contas fechadas e os recebimentos da unidade atual." />
    <form className="actions" onSubmit={event => {
      event.preventDefault();
      const data = new FormData(event.currentTarget);
      const query = new URLSearchParams({ period });
      if (period === 'custom') {
        query.set('start', String(data.get('start')));
        query.set('end', String(data.get('end')));
      }
      setReport(null); setError(''); setFilters(query.toString()); setAttempt(value => value + 1);
    }}>
      <label>Período<select value={period} onChange={event => setPeriod(event.target.value)}>
        {Object.entries(periods).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></label>
      {period === 'custom' && <><label>Data inicial<input name="start" type="date" required /></label><label>Data final<input name="end" type="date" required /></label></>}
      <button type="submit">Aplicar filtro</button>
    </form>
    {error && <ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} />}
    {!report ? !error && <LoadingSkeleton variant="orders" /> : <>
      <p>{report.unit} · {dateLabel(report.start)} a {dateLabel(report.end)}</p>
      <dl className="saas-metrics">
        <div><dt>Vendas em contas fechadas</dt><dd>{money(report.sales)}</dd></div>
        <div><dt>Consumo nos pedidos do período</dt><dd>{money(report.consumption)}</dd></div>
        <div><dt>Recebimentos declarados no período</dt><dd>{money(report.received)}</dd></div>
        <div><dt>Saldo das contas abertas no período</dt><dd>{money(report.pending)}</dd></div>
        <div><dt>Ticket médio por conta fechada</dt><dd>{money(report.average)}</dd></div>
        <div><dt>Contas fechadas</dt><dd>{report.closed}</dd></div>
        <div><dt>Pedidos registrados</dt><dd>{report.orders}</dd></div>
        <div><dt>Itens cancelados ou rejeitados</dt><dd>{report.canceled}</dd></div>
      </dl>
      <h2>Produtos mais vendidos em contas fechadas</h2>
      {report.products.length ? <ul className="staff-list">{report.products.map(row => <li key={`${row.product_id}:${row.name}`}>
        <span>{row.name} · {row.quantity} un.</span><strong>{money(row.total)}</strong>
      </li>)}</ul> : <p>Nenhum produto nas contas fechadas do período.</p>}
      {([['Vendas por categoria', report.categories], ['Recebimentos por forma de pagamento', report.methods]] as const).map(([label, rows]) => <section key={label}>
        <h2>{label}</h2>{rows.length ? <ul className="staff-list">{rows.map(row => <li key={row.name}><span>{row.name}</span><strong>{money(row.total)}</strong></li>)}</ul> : <p>Sem registros no período.</p>}
      </section>)}
    </>}
  </section>;
}
