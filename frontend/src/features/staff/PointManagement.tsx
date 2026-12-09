import { useAutoRefresh } from '../../lib/useAutoRefresh';
import { formSaveResult, requestEditorClose, requestEditorAction } from '../../lib/formChanges';
import { randomUUID } from '../../lib/uuid.ts';
import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, decodePoint, record, request, text } from '../../lib/api';
import type { Point, StaffContext } from '../../lib/api';

import { ResourceSelect } from './CatalogManagement';
import { Editor, PageHeader, Pagination, StatusTag } from './StaffUI';
import { EmptyState, Icon, LoadingSkeleton } from '../../components/Interface';
import Toast from '../../components/Toast';
import PointIdentifiers from './PointIdentifiers';
import PointBatchEditor from './PointBatchEditor';

const pointKinds: Record<string, string> = { TABLE: 'Mesa', COUNTER: 'Balcão', PICKUP: 'Retirada', OTHER: 'Outro' };

function pointLabel(point: Point) {
  const name = point.name.trim();
  if (point.type !== 'TABLE' || !point.number) return name;
  const label = `Mesa ${String(point.number).padStart(2, '0')}`;
  const prefix = /^mesa\s+(\d+)\b/i.exec(name);
  if (prefix && Number(prefix[1]) === point.number) return label + name.slice(prefix[0].length);
  return name && name !== String(point.number) ? `${label} · ${name}` : label;
}

export default function PointManagement({ context }: { context: StaffContext }) {
  const saving = useRef(false);
  const [access, setAccess] = useState(false);
  const [editorVersion, setEditorVersion] = useState(0);
  const [type, setType] = useState('TABLE');
  const changeForm = useRef<HTMLFormElement | null>(null);
  const [confirmation, setConfirmation] = useState<Record<string, unknown> | null>(null);
  const [points, setPoints] = useState<Point[]>([]);
  const [page, setPage] = useState(1);
  const [next, setNext] = useState(false);
  const [reload, setReload] = useState(0);
  useAutoRefresh(() => setReload(value => value + 1));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [selected, setSelected] = useState<Point | null>(null);
  const [url, setUrl] = useState('');
  const [connected, setConnected] = useState<number | null>(null);
  const [presenceError, setPresenceError] = useState('');
  const [creating, setCreating] = useState<'single' | 'batch' | null>(null);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState('');
  const [activeFilter, setActiveFilter] = useState('');
  useEffect(() => { const timer = window.setTimeout(() => { setSearch(query); setPage(1); }, 250); return () => window.clearTimeout(timer); }, [query]);
  const key = useRef(randomUUID());
  useEffect(() => {
    const controller = new AbortController(); setLoading(true);
    void request(`/api/v1/admin/service-points/?page=${page}&search=${encodeURIComponent(search)}${activeFilter ? `&active=${activeFilter}` : ''}`, 'GET', undefined, controller.signal).then(record).then(row => {
      if (!Array.isArray(row.results)) throw new Error('Resposta inválida do serviço.');
      setPoints(row.results.map(decodePoint)); setNext(typeof row.next === 'string');
    }).catch((cause: unknown) => { if (!controller.signal.aborted) { if (cause instanceof ApiError && cause.status === 404 && page > 1) setPage(1); else setError(cause instanceof Error ? cause.message : 'Não foi possível carregar.'); } }).finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [page, reload, search, activeFilter]);
  useEffect(() => {
    if (!selected || !access) return;
    const controller = new AbortController(); const id = selected.id; let inFlight = false;
    setUrl(''); setConnected(null);
    void request(`/api/v1/admin/service-points/${id}/url/`, 'GET', undefined, controller.signal).then(record).then(row => { if (!controller.signal.aborted) setUrl(text(row.url)); }).catch((cause: unknown) => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Link indisponível.'); });
    async function presence() {
      if (inFlight) return; inFlight = true;
      try { const row = record(await request(`/api/v1/admin/service-points/${id}/presence/`, 'GET', undefined, controller.signal)); if (typeof row.connected_devices !== 'number' || !Number.isSafeInteger(row.connected_devices) || row.connected_devices < 0) throw new Error('Resposta de presença inválida.'); if (!controller.signal.aborted) { setConnected(row.connected_devices); setPresenceError(''); } }
      catch { if (!controller.signal.aborted) { setConnected(null); setPresenceError('Presença indisponível. Tentaremos atualizar novamente.'); } }
      finally { inFlight = false; }
    }
    void presence(); const timer = window.setInterval(() => { void presence(); }, 10_000);
    return () => { controller.abort(); window.clearInterval(timer); };
  }, [selected?.id, selected?.token_version, access]);
  async function inspect(point: Point) {
    if (busy) return;
    setCreating(null); setAccess(false); setUrl(''); setConfirmation(null); setError(''); setMessage(''); setSelected(point);
  }
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (saving.current) return;
    saving.current = true;
    const form = event.currentTarget; const data = new FormData(form); setBusy(true); setError(''); setMessage('');
    const payload = {
      ...(data.get('number') ? { number: Number(data.get('number')) } : {}),
      ...(data.get('menu') ? { menu: data.get('menu') } : {}),
      name: data.get('name'), type: data.get('type'), nfc_enabled: data.has('nfc'),
      qr_enabled: data.has('qr'), idempotency_key: key.current,
    };
    try { decodePoint(await request('/api/v1/admin/service-points/', 'POST', payload)); formSaveResult(form, true); key.current = randomUUID(); form.reset(); setCreating(null); setReload(value => value + 1); setMessage('Ponto cadastrado.'); }
    catch (cause: unknown) { formSaveResult(form, false); setError(cause instanceof Error ? cause.message : 'Não foi possível cadastrar.'); }
    finally { saving.current = false; setBusy(false); }
  }
  async function change(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!selected || busy) return;
    changeForm.current = event.currentTarget;
    const data = new FormData(event.currentTarget);
    const body = { ...(data.get('number') ? { number: Number(data.get('number')) } : {}), name: data.get('name'), active: data.get('active') === 'on', access_enabled: data.get('access_enabled') === 'on', nfc_enabled: data.get('nfc') === 'on', qr_enabled: data.get('qr') === 'on', ...(data.get('menu') ? { menu: data.get('menu') } : {}), block_new_devices: data.get('block') === 'on', reason: data.get('reason') };
    if (selected.active && !body.active || selected.access_enabled && !body.access_enabled) { setConfirmation(body); return; }
    await applyChange(body);
  }
  async function applyChange(body: Record<string, unknown>) {
    if (!selected || saving.current) return;
    saving.current = true; setBusy(true); setError('');
    try { const updated = decodePoint(await request(`/api/v1/admin/service-points/${selected.id}/`, 'PATCH', body)); setReload(value => value + 1); setMessage('Ponto de atendimento atualizado com sucesso.'); if (changeForm.current) formSaveResult(changeForm.current, true); setSelected(changeForm.current?.dataset.savingBeforeLeave === 'true' ? updated : null); setConfirmation(null); }
    catch (cause: unknown) { if (changeForm.current) formSaveResult(changeForm.current, false); setError(cause instanceof ApiError && Object.keys(cause.fields).length ? Object.values(cause.fields).join(' ') : cause instanceof Error ? cause.message : 'Não foi possível atualizar.'); }
    finally { saving.current = false; setBusy(false); }
  }

  return <section>
    <PageHeader title="Pontos de atendimento" action={<div className="management-actions">
      <button type="button" disabled={busy} onClick={() => { setType('TABLE'); setCreating('single'); setError(''); }}><Icon name="plus" size={17} />Cadastrar ponto</button>
      <button type="button" className="secondary" disabled={busy} onClick={() => { setCreating('batch'); setError(''); }}>Criar mesas em lote</button>
    </div>} />
    {error && !selected && !creating && <p className="error" role="alert">{error}</p>}
    <Toast message={message} clear={setMessage} />
    <div className="management-panel" aria-busy={loading}>
      <div className="management-toolbar">
        <label className="management-search">Buscar ponto<input type="search" value={query} maxLength={100} placeholder="Nome ou número" onChange={event => setQuery(event.target.value)} /></label>
        <label>Situação<select value={activeFilter} onChange={event => { setActiveFilter(event.target.value); setPage(1); }}><option value="">Todos</option><option value="true">Ativos</option><option value="false">Desativados</option></select></label>
      </div>
      {points.length > 0 ? <ul className="management-items" aria-label="Pontos da unidade">{points.map(point => <li key={point.id}>
        <div className="management-list-name"><strong>{pointLabel(point)}</strong>{point.type !== 'TABLE' && <small>{pointKinds[point.type] ?? 'Ponto'}</small>}</div>
        <div><StatusTag attention={!point.active}>{point.active ? 'Ativo' : 'Desativado'}</StatusTag>
          {point.block_new_devices && <small className="management-item-subtitle">Novos dispositivos bloqueados</small>}</div>
        <div><span className="management-item-label">Canais</span>{point.qr_enabled ? 'QR Code' : 'QR indisponível para emissão'} · {point.nfc_enabled ? 'NFC' : 'Preparo NFC indisponível'}</div>
        <button type="button" className="secondary" disabled={busy} aria-label={`Gerenciar ${pointLabel(point)}`} onClick={() => { void inspect(point); }}>Gerenciar<Icon name="chevron" size={16} /></button>
      </li>)}</ul> : loading ? <LoadingSkeleton variant="points" /> : !error && <EmptyState title="Nenhum ponto encontrado">Revise a busca ou cadastre um ponto de atendimento.</EmptyState>}
      <Pagination page={page} next={next} busy={busy || loading} label="Pontos de atendimento" change={setPage} />
    </div>
    {creating === 'batch' && <PointBatchEditor endpoint="/api/v1/admin/service-points/batch/" unit={context.unit_name} close={() => setCreating(null)}
      menu={<ResourceSelect name="menu" label="Cardápio das mesas (opcional)" kind="service-points/menu-options" initial="" required={false} />}
      created={notice => { setCreating(null); setQuery(''); setSearch(''); setActiveFilter(''); setPage(1); setReload(value => value + 1); setMessage(notice); }} />}
    {creating === 'single' && <Editor title="Cadastrar ponto" close={() => setCreating(null)} busy={busy} className="management-editor">
      {error && <p className="error" role="alert">{error}</p>}
      <form className="staff-form-grid" onSubmit={event => { void create(event); }} onChange={() => { key.current = randomUUID(); }}>
        <label>Tipo<select name="type" value={type} onChange={event => setType(event.target.value)} disabled={busy}>{Object.entries(pointKinds).map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select></label>
        <label>Número<input name="number" type="number" min={1} max={999999} step={1} required={type === 'TABLE'} disabled={busy} /></label>
        <label>Nome{type === 'TABLE' ? ' (opcional)' : ''}<input name="name" required={type !== 'TABLE'} maxLength={100} disabled={busy} /></label>
        <ResourceSelect name="menu" label="Cardápio deste ponto (opcional)" kind="service-points/menu-options" initial="" disabled={busy} required={false} />
        <label className="check"><input name="qr" type="checkbox" disabled={busy} defaultChecked />Disponibilizar QR para impressão</label>
        <label className="check"><input name="nfc" type="checkbox" disabled={busy} defaultChecked />Habilitar preparação de placa NFC</label>
        <div className="management-actions"><button disabled={busy} type="submit">{busy ? 'Cadastrando…' : 'Cadastrar ponto'}</button>
          <button className="secondary" type="button" disabled={busy} onClick={requestEditorClose}>Cancelar</button></div>
      </form>
    </Editor>}
    {selected && <Editor key={editorVersion} title={pointLabel(selected)} close={() => setSelected(null)} busy={busy} className="management-editor">
      {error && <p className="error" role="alert">{error}</p>}
      <div className="staff-tabs" role="group" aria-label="Seções do ponto">{[false, true].map(open => <button type="button" key={String(open)} aria-pressed={access === open} disabled={busy}
        onClick={event => { if (access !== open) requestEditorAction(event.currentTarget, () => { setAccess(open); setEditorVersion(value => value + 1); setError(''); }); }}>
        {open ? 'QR Code e NFC' : 'Dados do ponto'}</button>)}</div>
      {access && (url
        ? <PointIdentifiers permissions={context.staff.permissions} point={selected} url={url} changed={point => { setSelected(current => current?.id === point.id ? point : current); setReload(value => value + 1); }} />
        : !error && <LoadingSkeleton variant="staff" />)}
      <form key={selected.id} className="staff-form-grid" onSubmit={event => { void change(event); }}>
        <div className="management-wide staff-form-grid" hidden={access}>
          <label>Número<input name="number" type="number" required={selected.type === 'TABLE'} min={1} max={999999} step={1} defaultValue={selected.number ?? ''} disabled={busy} /></label>
          <label>Nome<input name="name" maxLength={100} defaultValue={selected.name} disabled={busy} /></label>
          <ResourceSelect name="menu" label="Cardápio deste ponto" kind="service-points/menu-options" initial={selected.menu ?? ''} disabled={busy} required={false} />
          <label className="check"><input name="active" type="checkbox" disabled={busy} defaultChecked={selected.active} />Ponto ativo</label>
        </div>
        <fieldset className="staff-form-grid" hidden={!access}>
          <legend>Disponibilidade do acesso</legend>
          <label className="check"><input name="access_enabled" type="checkbox" disabled={busy} defaultChecked={selected.access_enabled} />Link público ativo</label>
          <label className="check"><input name="qr" type="checkbox" disabled={busy} defaultChecked={selected.qr_enabled} />Disponibilizar QR para impressão</label>
          <label className="check"><input name="nfc" type="checkbox" disabled={busy} defaultChecked={selected.nfc_enabled} />Habilitar preparação de placa NFC</label>
          <label className="check"><input name="block" type="checkbox" disabled={busy} defaultChecked={selected.block_new_devices} />Bloquear novos dispositivos</label>
        </fieldset>
        <label className="management-wide">Motivo (opcional)<input name="reason" disabled={busy} maxLength={300} /></label>
        <div className="management-actions"><button disabled={busy} type="submit">{busy ? 'Atualizando…' : 'Salvar alterações'}</button>
          <button className="secondary" type="button" disabled={busy} onClick={requestEditorClose}>Cancelar</button></div>
      </form>
      {access && <details className="management-disclosure">
        <summary>Dispositivos conectados: {connected === null ? 'indisponível' : connected}</summary>
        {presenceError && <p role="status">{presenceError}</p>}
        <p>O contador é atualizado a cada 10 segundos e mostra as conexões em tempo real do atendimento.</p>
      </details>}
      {confirmation && <div className="discard-changes" role="alert"><p>Confirmar a desativação? Novos acessos serão bloqueados e, ao desativar o ponto, os dispositivos autorizados serão revogados.</p>
        <div className="management-actions"><button type="button" className="secondary" disabled={busy} onClick={() => { setConfirmation(null); if (changeForm.current) formSaveResult(changeForm.current, false); }}>Voltar</button>
          <button type="button" className="ui-danger" disabled={busy} onClick={() => { void applyChange(confirmation); }}>Confirmar desativação</button></div></div>}
    </Editor>}
  </section>;
}
