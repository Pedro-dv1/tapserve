import { useEffect, useState } from 'react';
import { Button, ErrorState, LoadingSkeleton } from '../../components/Interface';
import { request } from '../../lib/api';
import { displaySettlementMoney as money } from './SessionSettlement';
import { PageHeader } from './StaffUI';
import './sales-report.css';

type Group = { name: string; total: string };
type Report = {
  unit: string; start: string; end: string; sales: string; received: string; consumption: string;
  closed: number; orders: number; average: string; canceled: number; pending: string;
  products: (Group & { product_id: string; quantity: number })[];
  categories: Group[]; methods: Group[];
};

const periods = { today: 'Hoje', yesterday: 'Ontem', week: 'Esta semana', month: 'Este mês', year: 'Este ano', custom: 'Personalizado' };
const dateLabel = (value: string) => value.split('-').reverse().join('/');
const count = new Intl.NumberFormat('pt-BR');

function ReportBreakdown({ title, rows }: { title: string; rows: Group[] }) {
  const ranked = rows.map(row => ({ ...row, amount: Number(row.total) })).sort((a, b) => b.amount - a.amount);
  const maxAmount = ranked.reduce((max, row) => Math.max(max, Math.abs(row.amount)), 0);
  return <section className="management-panel sales-report-panel">
    <h2>{title}</h2>
    {ranked.length ? <ul className="sales-report-bars">{ranked.map(row => <li key={row.name}>
      <div><span>{row.name}</span><strong>{money(row.total)}</strong></div>
      <div className="sales-report-track" aria-hidden="true">
        <span data-negative={row.amount < 0} style={{ inlineSize: `${maxAmount ? Math.abs(row.amount) / maxAmount * 100 : 0}%` }} />
      </div>
    </li>)}</ul> : <p className="sales-report-empty">Sem registros no período.</p>}
  </section>;
}

export function SalesReportResults({ report }: { report: Report }) {
  return <div className="sales-report-results">
    <section aria-labelledby="sales-report-summary">
      <header className="sales-report-summary">
        <h2 id="sales-report-summary">Resumo do período</h2>
        <p role="status">{report.unit} · <time dateTime={report.start}>{dateLabel(report.start)}</time>
          {report.end !== report.start && <> a <time dateTime={report.end}>{dateLabel(report.end)}</time></>}
        </p>
      </header>
      <dl className="sales-report-totals">
        <div><dt>Vendas em contas fechadas</dt><dd>{money(report.sales)}</dd></div>
        <div><dt>Recebimentos declarados</dt><dd>{money(report.received)}</dd></div>
        <div><dt>Saldo das contas abertas</dt><dd>{money(report.pending)}</dd></div>
      </dl>
      <dl className="sales-report-activity">
        <div><dt>Consumo nos pedidos</dt><dd>{money(report.consumption)}</dd></div>
        <div><dt>Ticket médio por conta fechada</dt><dd>{money(report.average)}</dd></div>
        <div><dt>Contas fechadas</dt><dd>{count.format(report.closed)}</dd></div>
        <div><dt>Pedidos registrados</dt><dd>{count.format(report.orders)}</dd></div>
        <div><dt>Itens cancelados ou rejeitados</dt><dd>{count.format(report.canceled)}</dd></div>
      </dl>
    </section>
    <div className="sales-report-analysis">
      <section className="management-panel sales-report-panel" aria-labelledby="sales-report-products">
        <h2 id="sales-report-products">Produtos mais vendidos</h2>
        {report.products.length ? <>
          <p>Ordenados pela quantidade vendida em contas fechadas.</p>
          <div className="sales-report-table" role="region" aria-label="Detalhamento por produto" tabIndex={0}>
            <table>
              <thead><tr><th scope="col">Produto</th><th scope="col">Quantidade</th><th scope="col">Valor</th></tr></thead>
              <tbody>{report.products.map(row => <tr key={`${row.product_id}:${row.name}`}>
                <th scope="row">{row.name}</th><td>{count.format(row.quantity)}</td><td>{money(row.total)}</td>
              </tr>)}</tbody>
            </table>
          </div>
        </> : <p className="sales-report-empty">Nenhum produto em contas fechadas no período.</p>}
      </section>
      <div className="sales-report-breakdowns">
        <ReportBreakdown title="Vendas por categoria" rows={report.categories} />
        <ReportBreakdown title="Recebimentos por forma de pagamento" rows={report.methods} />
      </div>
    </div>
  </div>;
}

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

  return <section className="sales-report">
    <PageHeader title="Relatório de vendas" />
    <form className="management-panel sales-report-filters" aria-label="Filtros do relatório" data-custom={period === 'custom'} onSubmit={event => {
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
      <Button type="submit">Aplicar filtro</Button>
    </form>
    {error && <ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} />}
    {report ? <SalesReportResults report={report} /> : !error && <LoadingSkeleton variant="orders" />}
  </section>;
}
