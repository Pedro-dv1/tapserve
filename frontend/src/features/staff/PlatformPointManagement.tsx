import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { EmptyState, ErrorState, Icon, LoadingSkeleton } from '../../components/Interface';
import { ApiError, request } from '../../lib/api';
import type { Point } from '../../lib/api';
import { formSaveResult, requestEditorAction, requestEditorClose } from '../../lib/formChanges';
import { randomUUID } from '../../lib/uuid';
import { read, write } from '../billing/api';
import { Editor, Pagination, StatusTag } from './StaffUI';
import PlatformNfc, { copyPublicLink, plateStatus, stamp } from './PlatformNfc';
import type { PlatformPlate } from './PlatformNfc';
import PointBatchEditor from './PointBatchEditor';

type UnitPoint = Point & { label: string; plate: PlatformPlate | null; url?: string };
type Menu = { id: string; name: string };
type List = {
  count: number; next: string | null; previous: string | null; results: UnitPoint[];
  company: string; unit: string; operational: boolean; paused: boolean; development_origin: boolean;
  menus: Menu[];
  stats: Record<'tables' | 'active' | 'qr' | 'linked' | 'verified' | 'pending', number>;
};
type EditorMode = 'single' | 'batch' | 'detail';
const pointTabs = { access: 'Acesso e QR', nfc: 'Plaquinha NFC', edit: 'Editar ponto' };
type PointTab = keyof typeof pointTabs;
const kinds = { TABLE: 'Mesa', COUNTER: 'Balcão', PICKUP: 'Retirada', OTHER: 'Outro' } as const;

export function PlatformPointManagement({ companyId, unitId }: { companyId: string; unitId: string }) {
  const path = `/platform/companies/${companyId}/units/${unitId}/service-points/`;
  const [list, setList] = useState<List | null>(null);
  const [search, setSearch] = useState('');
  const [active, setActive] = useState('');
  const [page, setPage] = useState(1);
  const [attempt, reload] = useState(0);
  const [exporting, setExporting] = useState(false);
  const [editor, setEditor] = useState<EditorMode | null>(null);
  const [selected, setSelected] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const filters = new URLSearchParams({ search, ...(active ? { active } : {}) }).toString();

  useEffect(() => {
    const abort = new AbortController();
    const timer = window.setTimeout(() => {
      void read<List>(`${path}?page=${page}&${filters}`, abort.signal).then(data => {
        if (!abort.signal.aborted) setList(data);
      }).catch(cause => {
        if (abort.signal.aborted) return;
        if (cause instanceof ApiError && cause.status === 404 && page > 1) setPage(1);
        else setError(cause instanceof Error ? cause.message : 'Não foi possível carregar os pontos.');
      });
    }, 160);
    return () => { abort.abort(); window.clearTimeout(timer); };
  }, [path, filters, page, attempt]);

  function update(message: string) { setNotice(message); reload(value => value + 1); }
  function show(point: string) { setSelected(point); setEditor('detail'); }
  function close() { setEditor(null); setSelected(''); }
  function created(message: string) { close(); setPage(1); update(message); }
  async function exportQr() {
    if (exporting) return;
    setExporting(true); setError('');
    try {
      const response = await fetch(`/api/v1${path}qr.zip?${filters}`, { credentials: 'same-origin' });
      if (!response.ok) throw new Error(response.status === 404 ? 'Nenhum QR Code disponível neste filtro.'
        : response.status === 400 ? 'Use os filtros para exportar até 100 pontos por arquivo.'
          : 'Não foi possível baixar o ZIP.');
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement('a');
      link.href = url;
      link.download = /filename="([^"]+)"/.exec(response.headers.get('Content-Disposition') ?? '')?.[1] ?? 'tapserve-qr.zip';
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível baixar o ZIP.'); }
    finally { setExporting(false); }
  }

  return <section className="management-panel saas-admin" aria-label="Pontos de atendimento da unidade">
    {error && <ErrorState message={error} retry={() => { setError(''); reload(value => value + 1); }} />}
    {notice && <p className="saas-notice" role="status">{notice}</p>}
    {!list && !error && <LoadingSkeleton variant="staff" />}
    {list && <>
      <div className="management-header">
        <div className="management-list-name"><strong>{list.unit}</strong><small>{list.company}</small></div>
        <StatusTag attention={!list.operational || list.paused}>{list.operational ? list.paused ? 'Novos pedidos pausados' : 'Unidade ativa' : 'Operação desativada'}</StatusTag>
      </div>
      <dl className="saas-metrics management-metrics">
        <div><dt>Mesas cadastradas</dt><dd>{list.stats.tables}<small>{list.stats.active} pontos ativos</small></dd></div>
        <div><dt>QR Codes disponíveis</dt><dd>{list.stats.qr}</dd></div>
        <div><dt>Mesas com plaquinha</dt><dd>{list.stats.linked}<small>{list.stats.verified} verificadas · {list.stats.pending} pendentes</small></dd></div>
      </dl>
      {list.development_origin && <p className="management-note" role="status"><Icon name="info" size={17} />Use a origem pública HTTPS antes de imprimir QR Codes ou gravar plaquinhas definitivas.</p>}
      <div className="management-actions">
        <button type="button" disabled={!list.operational} onClick={() => setEditor('single')}><Icon name="plus" size={16} />Cadastrar ponto</button>
        <button type="button" className="secondary" disabled={!list.operational} onClick={() => setEditor('batch')}>Criar mesas em lote</button>
        <button type="button" className="secondary" disabled={exporting} onClick={() => { void exportQr(); }}>{exporting ? 'Preparando ZIP…' : 'Exportar QR Codes'}</button>
      </div>
      <div className="management-toolbar">
        <label className="management-search">Buscar ponto<input type="search" placeholder="Nome ou número" maxLength={100} value={search} onChange={event => { setSearch(event.target.value); setPage(1); setError(''); }} /></label>
        <label>Situação<select value={active} onChange={event => { setActive(event.target.value); setPage(1); setError(''); }}>
          <option value="">Todos</option><option value="true">Ativos</option><option value="false">Inativos</option>
        </select></label>
      </div>
      {list.results.length ? <ul className="management-items" aria-label="Pontos da unidade">{list.results.map(point => <li key={point.id}>
        <div className="management-list-name"><strong>{point.label}</strong><span><StatusTag attention={!point.active}>{point.active ? 'Ativo' : 'Inativo'}</StatusTag></span></div>
        <div><span className="management-item-label">QR Code</span>{point.qr_enabled
          ? <a href={`/api/v1${path}${point.id}/qr/svg/`} aria-label={`Baixar QR Code em SVG de ${point.label}`}>Baixar SVG</a> : 'Desativado'}</div>
        <div><span className="management-item-label">Plaquinha NFC</span>{point.nfc_enabled ? plateStatus(point.plate) : 'Desativada'}
          {point.plate?.checked_at && <small className="management-item-subtitle">Leitura em {stamp(point.plate.checked_at)}</small>}
        </div>
        <button type="button" className="secondary" aria-label={`Gerenciar ${point.label}`} onClick={() => show(point.id)}>Gerenciar<Icon name="chevron" size={16} /></button>
      </li>)}</ul> : <EmptyState title="Nenhum ponto encontrado" />}
      <Pagination page={page} next={Boolean(list.next)} previous={Boolean(list.previous)} change={setPage} label="Pontos da unidade" />
      {editor === 'single' && <CreatePoint path={path} list={list} close={close} created={created} />}
      {editor === 'batch' && <PointBatchEditor endpoint={`/api/v1${path}batch/`} unit={`${list.company} · ${list.unit}`}
        menu={<MenuField menus={list.menus} />} close={close} created={created} />}
      {editor === 'detail' && <PointDetail key={selected} id={selected} path={path} list={list} close={close} changed={update}
        next={list.results[list.results.findIndex(point => point.id === selected) + 1]?.id} show={show} />}
    </>}
  </section>;
}

function MenuField({ menus, selected }: { menus: Menu[]; selected?: string | null }) {
  if (!menus.length) return null;
  return <label>Cardápio (opcional)<select name="menu" defaultValue={selected ?? ''}>
    <option value="">Selecione depois</option>{menus.map(menu => <option key={menu.id} value={menu.id}>{menu.name}</option>)}
  </select></label>;
}

function CreatePoint({ path, list, close, created }: {
  path: string; list: List; close: () => void; created: (notice: string) => void;
}) {
  const key = useRef('');
  const saving = useRef(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [kind, setKind] = useState<keyof typeof kinds>('TABLE');
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving.current) return;
    const form = event.currentTarget;
    const input = new FormData(form);
    key.current ||= randomUUID();
    saving.current = true; setBusy(true); setError('');
    const body = {
      idempotency_key: key.current, qr_enabled: input.has('qr'), ...(input.get('menu') ? { menu: input.get('menu') } : {}),
      type: kind, name: String(input.get('name') ?? ''), active: input.has('active'),
      nfc_enabled: input.has('nfc'), ...(input.get('number') ? { number: Number(input.get('number')) } : {}),
    };
    try {
      await write(path, body);
      formSaveResult(form, true);
      created('Ponto cadastrado.');
    } catch (cause) { formSaveResult(form, false); setError(cause instanceof Error ? cause.message : 'Não foi possível cadastrar.'); }
    finally { saving.current = false; setBusy(false); }
  }

  return <Editor title="Cadastrar ponto" close={close} busy={busy} className="management-editor">
    <p className="management-note">{list.company} · {list.unit}</p>
    {error && <ErrorState message={error} />}
    <form className="staff-form-grid" onChange={() => { key.current = ''; }} onSubmit={event => { void save(event); }}>
      <fieldset disabled={busy} className="staff-form-grid">
          <label>Tipo<select value={kind} onChange={event => setKind(event.target.value as keyof typeof kinds)}>{Object.entries(kinds).map(([value, name]) => <option key={value} value={value}>{name}</option>)}</select></label>
          <label>Identificação<input name="name" maxLength={100} required={kind !== 'TABLE'} /></label>
          <label>Número<input name="number" type="number" min={1} max={999999} required={kind === 'TABLE'} /></label>
          <label className="check"><input type="checkbox" name="active" defaultChecked />Ponto ativo</label>
          <label className="check"><input type="checkbox" name="nfc" defaultChecked />Habilitar preparação de placa NFC</label>
        <MenuField menus={list.menus} />
        <label className="check"><input type="checkbox" name="qr" defaultChecked />Disponibilizar QR para impressão</label>
        <div className="management-actions"><button type="submit">Cadastrar ponto</button><button type="button" className="secondary" onClick={requestEditorClose}>Cancelar</button></div>
      </fieldset>
    </form>
  </Editor>;
}

function PointDetail({ id, path, list, close, changed, next, show }: {
  id: string; path: string; list: List; close: () => void; changed: (notice: string) => void;
  next: string | undefined; show: (id: string) => void;
}) {
  const endpoint = path + id + '/';
  const qr = '/api/v1' + endpoint + 'qr/';
  const [point, setPoint] = useState<UnitPoint | null>(null);
  const [tab, setTab] = useState<PointTab>('access');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [attempt, retry] = useState(0);
  const link = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const controller = new AbortController();
    void read<UnitPoint>(endpoint, controller.signal).then(data => { if (!controller.signal.aborted) setPoint(data); }).catch(cause => {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível carregar o ponto.');
    });
    return () => controller.abort();
  }, [endpoint, attempt]);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!point || busy) return;
    const form = event.currentTarget;
    const data = new FormData(form);
    if (point.active && !data.has('active') && !window.confirm('Desativar o ponto e encerrar seus acessos públicos atuais?')) return;
    setBusy(true); setError(''); setNotice('');
    try {
      const updated = await request('/api/v1' + endpoint, 'PATCH', {
        name: data.get('name'), ...(data.get('number') ? { number: Number(data.get('number')) } : {}),
        ...(data.get('menu') && data.get('menu') !== point.menu ? { menu: data.get('menu') } : {}),
        active: data.has('active'), access_enabled: data.has('access'), nfc_enabled: data.has('nfc'),
        qr_enabled: data.has('qr'), reason: String(data.get('reason') ?? ''),
      }) as Point;
      formSaveResult(form, true);
      setPoint({ ...point, ...updated });
      setNotice('Ponto atualizado.'); changed('Ponto atualizado.'); retry(value => value + 1);
    } catch (cause) {
      formSaveResult(form, false);
      setError(cause instanceof Error ? cause.message : 'Não foi possível atualizar.');
    } finally { setBusy(false); }
  }

  return <Editor title={point?.label ?? 'Ponto de atendimento'} close={close} busy={busy} className="management-editor">
    <p className="management-note">{list.company} · {list.unit}{point ? ` · ${point.active ? 'Ativo' : 'Inativo'}` : ''}</p>
    {error && <ErrorState message={error} {...(!point ? { retry: () => { setError(''); retry(value => value + 1); } } : {})} />}
    {notice && <p role="status" className="saas-notice">{notice}</p>}
    {!point && !error && <LoadingSkeleton variant="staff" />}
    {point && <>
      <div className="staff-tabs" role="group" aria-label="Seções do ponto">{Object.entries(pointTabs).map(([key, label]) => <button
        type="button" key={key} aria-pressed={tab === key} disabled={busy}
        onClick={event => requestEditorAction(event.currentTarget, () => { setError(''); setNotice(''); setTab(key as PointTab); })}>{label}</button>)}</div>
      {list.development_origin && tab !== 'edit' && <p className="management-note" role="status">Use a origem pública HTTPS para placas e impressões definitivas.</p>}
      {tab === 'access' && <div className="management-stack">
        {point.url && <div className="management-stack">
          <div className="management-copy">
            <label>URL pública<input ref={link} readOnly value={point.url} onFocus={event => event.currentTarget.select()} /></label>
            <button type="button" className="secondary" onClick={() => { void copyPublicLink(point.url!, link.current).then(setNotice); }}>Copiar URL</button>
          </div>
          <div className="management-actions"><a className="management-link" href={point.url} target="_blank" rel="noreferrer">Abrir acesso público</a></div>
        </div>}
        {point.qr_enabled ? <div className="management-qr">
          <img className="point-qr-preview" src={qr + 'svg/'} alt={`QR Code · ${point.label}`} />
          <div className="management-stack"><strong>QR Code do ponto</strong>
            <div className="management-actions"><a className="management-link" href={qr + 'svg/'}>Baixar SVG</a><a className="management-link" href={qr + 'png/'}>Baixar PNG</a>
              <a className="management-link" href={qr + 'print/'} target="_blank" rel="noreferrer">Versão para impressão</a></div>
          </div>
        </div> : <p className="management-note">A emissão de QR está indisponível. Para disponibilizá-la, abra Editar ponto.</p>}
      </div>}
      {tab === 'edit' && <>
        <form className="staff-form-grid" onSubmit={event => { void save(event); }}>
          <fieldset disabled={busy || !list.operational} className="staff-form-grid">
            <label>Identificação<input name="name" defaultValue={point.name} maxLength={100} required={point.type !== 'TABLE'} /></label>
            <label>Número<input name="number" type="number" min={1} max={999999} defaultValue={point.number ?? ''} required={point.type === 'TABLE'} /></label>
            <MenuField menus={list.menus} selected={point.menu ?? null} />
            <label className="check"><input type="checkbox" name="active" defaultChecked={point.active} />Ponto ativo</label>
            <label className="check"><input type="checkbox" name="access" defaultChecked={point.access_enabled} />Link público ativo</label>
            <label className="check"><input type="checkbox" name="qr" defaultChecked={point.qr_enabled} />Disponibilizar QR para impressão</label>
            <label className="check"><input type="checkbox" name="nfc" defaultChecked={point.nfc_enabled} />Habilitar preparação de placa NFC</label>
            <label>Motivo (opcional)<input name="reason" maxLength={300} /></label><button type="submit">Salvar alterações</button>
          </fieldset>
        </form>
        <p className="management-note">Identificador do ponto · {point.id}</p>
      </>}
      {tab === 'nfc' && <PlatformNfc plate={point.plate} endpoint={'/api/v1' + endpoint + 'nfc/'}
        listUrl={path + 'plates/'} allowed={list.operational && point.active && point.access_enabled && point.nfc_enabled}
        changed={plate => { setPoint(current => current && { ...current, plate }); changed('Dados NFC atualizados.'); }} />}
      {next && <div className="management-actions"><button type="button" className="secondary" disabled={busy}
        onClick={event => requestEditorAction(event.currentTarget, () => show(next))}>Próximo ponto<Icon name="arrow" size={16} /></button></div>}
    </>}
  </Editor>;
}
