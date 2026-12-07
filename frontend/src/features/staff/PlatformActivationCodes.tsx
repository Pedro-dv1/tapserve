import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { EmptyState, ErrorState, Icon, LoadingSkeleton } from '../../components/Interface';
import { read, write } from '../billing/api';
import { Editor, PageHeader, Pagination, StatusTag } from './StaffUI';

const labels = { AVAILABLE: 'Disponíveis', USED: 'Utilizados', EXPIRED: 'Expirados', REVOKED: 'Revogados' };
const states = { AVAILABLE: 'Disponível', USED: 'Utilizado', EXPIRED: 'Expirado', REVOKED: 'Revogado' };
type State = keyof typeof labels;
type Entry = {
  id: string; masked: string; status: State; created_at: string; expires_at: string | null;
  used_at: string | null; revoked_at: string | null; company: string | null;
  used_by: string | null; created_by: string; notes: string;
};
type List = { counts: Record<State | 'total', number>; results: Entry[]; next: string | null; previous: string | null };
type Generated = { id: string; code: string };
const path = '/platform/activation-codes/';
const dateFormat = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
const date = (value: string | null) => value ? dateFormat.format(new Date(value)) : '—';

export default function PlatformActivationCodes() {
  const [filter, setFilter] = useState<State | ''>('');
  const [page, setPage] = useState(1);
  const [version, reload] = useState(0);
  const [list, setList] = useState<List | null>(null);
  const [loadError, setLoadError] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [creating, setCreating] = useState(false);
  const [detail, setDetail] = useState<Entry | null>(null);
  const [generated, setGenerated] = useState<Generated[]>([]);
  const [busy, setBusy] = useState(false);
  const saving = useRef(false);

  useEffect(() => {
    const controller = new AbortController();
    const query = new URLSearchParams({ page: String(page), ...(filter ? { status: filter } : {}) });
    void read<List>(path + '?' + query, controller.signal).then(data => {
      if (!controller.signal.aborted) setList(data);
    }).catch(cause => {
      if (!controller.signal.aborted) setLoadError(cause instanceof Error ? cause.message : 'Não foi possível consultar os códigos.');
    });
    return () => controller.abort();
  }, [filter, page, version]);

  function refresh() {
    setLoadError('');
    setList(null);
    reload(value => value + 1);
  }

  async function save(work: () => Promise<void>) {
    if (saving.current) return;
    saving.current = true;
    setBusy(true); setError(''); setNotice('');
    try { await work(); }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.'); }
    finally { saving.current = false; setBusy(false); }
  }

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const expiry = String(fields.get('expires_at') || '');
    await save(async () => {
      const result = await write<{ codes: Generated[] }>(path, {
        quantity: Number(fields.get('quantity')), notes: fields.get('notes'),
        expires_at: expiry ? new Date(expiry).toISOString() : null,
      });
      setGenerated(result.codes);
      setPage(1); refresh();
    });
  }

  async function copy(value: string, input?: HTMLInputElement) {
    setError(''); setNotice('');
    try {
      await navigator.clipboard.writeText(value);
      setNotice('Copiado para a área de transferência.');
    } catch {
      input?.select();
      setError('Selecione o texto e copie usando o teclado ou o menu do navegador.');
    }
  }

  function close() { setCreating(false); setDetail(null); setGenerated([]); setError(''); setNotice(''); }

  return <section id="activation-codes" className="saas-admin management-invitations">
    <PageHeader title="Códigos de ativação" description="Gerencie os convites para cadastro de restaurantes." action={
      <button type="button" onClick={() => { setNotice(''); setCreating(true); }}><Icon name="plus" size={17} />Gerar código</button>
    } />
    {notice && !creating && <p className="saas-notice" role="status">{notice}</p>}
    <div className="management-panel">
      {list && <dl className="saas-metrics management-metrics"><div><dt>Total gerado</dt><dd>{list.counts.total}</dd></div>
        {Object.entries(labels).map(([key, label]) => <div key={key}><dt>{label}</dt><dd>{list.counts[key as State]}</dd></div>)}
      </dl>}
      <div className="management-toolbar"><label>Status<select value={filter} onChange={event => { setFilter(event.target.value as State | ''); setPage(1); refresh(); }}>
        <option value="">Todos</option>{Object.entries(labels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
      </select></label></div>
      {loadError && <ErrorState message={loadError} retry={() => { setPage(1); refresh(); }} />}
      {!list && !loadError && <LoadingSkeleton variant="staff" />}
      {list && <>
        {list.results.length ? <ul className="management-items" aria-label="Códigos de ativação">{list.results.map(row => <li key={row.id}>
          <div className="management-list-name"><strong>{row.masked}</strong><span><StatusTag attention={row.status === 'REVOKED' || row.status === 'EXPIRED'}>{states[row.status]}</StatusTag></span></div>
          <div><span className="management-item-label">Validade</span>{row.expires_at ? date(row.expires_at) : 'Sem prazo'}</div>
          <div><span className="management-item-label">{row.used_at ? 'Utilizado por' : 'Criado em'}</span>{row.used_at ? row.company ?? row.used_by ?? '—' : date(row.created_at)}
            {row.used_at && <small className="management-item-subtitle">{date(row.used_at)}</small>}</div>
          <button type="button" className="secondary" aria-label={`Detalhes de ${row.masked}`} onClick={() => { setNotice(''); setDetail(row); }}>Detalhes<Icon name="chevron" size={16} /></button>
        </li>)}</ul> : <EmptyState title="Nenhum código neste filtro" />}
        <Pagination page={page} next={Boolean(list.next)} previous={Boolean(list.previous)} label="Códigos" change={value => { setPage(value); refresh(); }} />
      </>}
    </div>
    {creating && <Editor title={generated.length ? 'Copiar códigos gerados' : 'Gerar códigos'} close={close} busy={busy} guardChanges={false} className="management-editor">
      {error && <p role="alert" className="error">{error}</p>}
      {notice && <p role="status" className="saas-notice">{notice}</p>}
      {generated.length ? <div className="management-stack">
        <p className="management-note">Copie os códigos antes de fechar a janela.</p>
        <div className="management-actions"><button type="button" onClick={() => { void copy(generated.map(row => row.code).join('\n')); }}>Copiar todos</button>
          <button type="button" className="secondary" onClick={close}>Concluir</button></div>
        {generated.map((row, index) => <div className="management-copy" key={row.id}><label>Código {index + 1}
          <input readOnly value={row.code} onFocus={event => event.currentTarget.select()} autoComplete="off" /></label>
          <button type="button" className="secondary" aria-label={`Copiar código ${index + 1}`} onClick={event => { void copy(row.code, event.currentTarget.parentElement?.querySelector('input') ?? undefined); }}>Copiar</button>
        </div>)}
        {error && <label>Lote para copiar<textarea readOnly value={generated.map(row => row.code).join('\n')} onFocus={event => event.currentTarget.select()} /></label>}
      </div> : <form className="staff-form-grid" aria-busy={busy} onSubmit={event => { void create(event); }}>
        <label>Quantidade<input type="number" name="quantity" min={1} max={50} required defaultValue={1} disabled={busy} /></label>
        <label>Expira em (opcional)<input type="datetime-local" name="expires_at" disabled={busy} /></label>
        <label className="management-wide">Observação interna (opcional)<textarea name="notes" maxLength={300} disabled={busy} /></label>
        <div className="management-actions"><button type="submit" disabled={busy}>{busy ? 'Gerando…' : 'Gerar códigos'}</button><button type="button" className="secondary" disabled={busy} onClick={close}>Cancelar</button></div>
      </form>}
    </Editor>}
    {detail && <Editor title={detail.masked} close={close} busy={busy} guardChanges={false} className="management-editor">
      {error && <p role="alert" className="error">{error}</p>}
      <dl className="saas-metrics">
        <div><dt>Status</dt><dd>{states[detail.status]}</dd></div><div><dt>Criado em</dt><dd>{date(detail.created_at)}</dd></div>
        <div><dt>Gerado por</dt><dd>{detail.created_by}</dd></div><div><dt>Validade</dt><dd>{date(detail.expires_at)}</dd></div>
        <div><dt>Utilizado em</dt><dd>{date(detail.used_at)}</dd></div><div><dt>Revogado em</dt><dd>{date(detail.revoked_at)}</dd></div>
        <div><dt>Empresa</dt><dd>{detail.company ?? '—'}</dd></div><div><dt>Usuário</dt><dd>{detail.used_by ?? '—'}</dd></div>
      </dl>
      {detail.notes && <p>{detail.notes}</p>}
      {(detail.status === 'AVAILABLE' || detail.status === 'EXPIRED') && <button type="button" className="secondary" disabled={busy} onClick={() => {
        if (!window.confirm('Revogar este código? Ele não poderá mais ser utilizado.')) return;
        void save(async () => { await write(path + detail.id + '/revoke/', {}); close(); setNotice('Código revogado.'); setPage(1); refresh(); });
      }}>Revogar código</button>}
    </Editor>}
  </section>;
}
