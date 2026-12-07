import { formSaveResult, requestEditorClose } from '../../lib/formChanges';
import Toast from '../../components/Toast';
import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, request } from '../../lib/api';

import { Editor, PageHeader, Pagination, StatusTag } from './StaffUI';
import { Icon, EmptyState, LoadingSkeleton, SecretInput } from '../../components/Interface';
import '../../design-system/staff.css';
import '../../design-system/customer.css';
import '../../design-system/login.css';
import MfaChallenge, { decodeChallenge } from './MfaChallenge';
import type { Challenge } from './MfaChallenge';
import MfaSettings from './MfaSettings';
import PlatformBilling from '../billing/PlatformBilling';
import PlatformCommerce from '../billing/PlatformCommerce';
import PlatformActivationCodes from './PlatformActivationCodes';
import { PlatformPointManagement } from './PlatformPointManagement';
import './management.css';

type PlatformRole = 'ADMIN' | 'REPRESENTATIVE' | 'FINANCE' | 'INVENTORY';
type Entry = { id: string; name: string; slug: string; active: boolean; company_id?: string };
type Page = { count: number; next: string | null; previous: string | null; results: Entry[] };
const views = ['companies', 'units', 'platform-points', 'activation-codes', 'billing', 'commerce'] as const;
type View = typeof views[number];

function currentView(): View {
  return views.find(view => window.location.hash === '#' + view) ?? 'companies';
}

function decodePage(data: unknown): Page {
  if (typeof data !== 'object' || data === null || !('count' in data) || typeof data.count !== 'number' || !('results' in data) || !Array.isArray(data.results) || !('next' in data) || !('previous' in data)) throw new Error('Resposta inválida do serviço.');
  const results = data.results.map((value: unknown) => {
    if (typeof value !== 'object' || value === null || !('id' in value) || typeof value.id !== 'string' || !('name' in value) || typeof value.name !== 'string' || !('slug' in value) || typeof value.slug !== 'string' || !('active' in value) || typeof value.active !== 'boolean') throw new Error('Resposta inválida do serviço.');
    return { id: value.id, name: value.name, slug: value.slug, active: value.active, ...('company_id' in value && typeof value.company_id === 'string' ? { company_id: value.company_id } : {}) };
  });
  if ((data.next !== null && typeof data.next !== 'string') || (data.previous !== null && typeof data.previous !== 'string')) throw new Error('Resposta inválida do serviço.');
  return { count: data.count, next: data.next, previous: data.previous, results };
}

export default function PlatformScreen() {
  const [view, setView] = useState<View>(currentView);
  const [authenticated, setAuthenticated] = useState(false);
  const [role, setRole] = useState<PlatformRole | null>(null);
  const [activationCode, setActivationCode] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [companies, setCompanies] = useState<Page | null>(null);
  const [units, setUnits] = useState<Page | null>(null);
  const [companyPage, setCompanyPage] = useState(1);
  const [unitPage, setUnitPage] = useState(1);
  const [pointCompany, setPointCompany] = useState<Entry | null>(null);
  const [pointUnit, setPointUnit] = useState<Entry | null>(null);
  const [creating, setCreating] = useState<'company' | 'unit' | null>(null);
  const [chosenCompany, setChosenCompany] = useState<Entry | null>(null);
  const [reload, setReload] = useState(0);
  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [security, setSecurity] = useState(false);
  const creationError = useRef<HTMLParagraphElement>(null);
  const mobileMenu = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const update = () => setView(currentView());
    window.addEventListener('hashchange', update);
    return () => window.removeEventListener('hashchange', update);
  }, []);
  useEffect(() => {
    if (creating && error && !busy) creationError.current?.focus();
  }, [creating, error, busy]);
  const fail = (cause: unknown) => setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.');
  useEffect(() => {
    const controller = new AbortController();
    void request('/api/v1/platform/me/', 'GET', undefined, controller.signal).then(value => {
      const identity = value as { role: PlatformRole; activation_code?: boolean };
      setRole(identity.role); setActivationCode(identity.activation_code === true); setAuthenticated(true);
    }).catch((cause: unknown) => { if (!controller.signal.aborted && !(cause instanceof ApiError && cause.status === 401)) fail(cause); }).finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, []);
  useEffect(() => {
    if (!authenticated || role !== 'ADMIN') return;
    const controller = new AbortController();
    void request(`/api/v1/platform/companies/?page=${companyPage}`, 'GET', undefined, controller.signal).then(decodePage).then(data => { if (!controller.signal.aborted) setCompanies(data); }).catch((cause: unknown) => { if (!controller.signal.aborted) { if (cause instanceof ApiError && cause.status === 404 && companyPage > 1) setCompanyPage(1); else fail(cause); } });
    return () => controller.abort();
  }, [authenticated, role, companyPage, reload]);
  useEffect(() => {
    if (!authenticated || role !== 'ADMIN') return;
    const controller = new AbortController();
    const filters = new URLSearchParams({ page: String(unitPage), ...(pointCompany ? { company: pointCompany.id } : {}) });
    void request('/api/v1/platform/units/?' + filters, 'GET', undefined, controller.signal).then(decodePage).then(data => { if (!controller.signal.aborted) setUnits(data); }).catch((cause: unknown) => { if (!controller.signal.aborted) { if (cause instanceof ApiError && cause.status === 404 && unitPage > 1) setUnitPage(1); else fail(cause); } });
    return () => controller.abort();
  }, [authenticated, role, unitPage, reload, pointCompany]);
  function navigate(next: View) {
    setView(next);
    window.location.hash = next;
    window.scrollTo({ top: 0 });
    if (mobileMenu.current) mobileMenu.current.open = false;
  }
  function selectCompany(company: Entry | null) {
    if (company?.id !== pointCompany?.id) {
      setPointCompany(company); setPointUnit(null); setUnitPage(1); setUnits(null); setError('');
    }
    navigate('units');
  }
  async function login(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (busy) return;
    const form = event.currentTarget; const data = new FormData(form); setBusy(true); setError('');
    try { const value = await request('/api/v1/platform/login/', 'POST', { username: data.get('username'), password: data.get('password') }); form.reset(); const pending = decodeChallenge(value); if (pending) setChallenge(pending); else window.location.reload(); }
    catch (cause: unknown) { fail(cause); }
    finally { setBusy(false); }
  }
  async function create(event: FormEvent<HTMLFormElement>, unit: boolean) {
    event.preventDefault(); if (busy) return;
    const form = event.currentTarget; const data = new FormData(form); setBusy(true); setError(''); setMessage('');
    try { await request(unit ? '/api/v1/platform/units/' : '/api/v1/platform/companies/', 'POST', { name: data.get('name'), slug: data.get('slug'), ...(unit ? { company_id: data.get('company_id') } : {}) }); formSaveResult(form, true); form.reset(); setCreating(null); setChosenCompany(null); setMessage(unit ? 'Unidade cadastrada.' : 'Empresa cadastrada.'); setReload(value => value + 1); }
    catch (cause: unknown) { formSaveResult(form, false); fail(cause); }
    finally { setBusy(false); }
  }
  async function leave() {
    if (busy) return; setBusy(true); setError('');
    try { await request('/api/v1/platform/logout/', 'POST', {}); setAuthenticated(false); setCompanies(null); setUnits(null); }
    catch (cause: unknown) { fail(cause); }
    finally { setBusy(false); }
  }
  if (loading || !authenticated) return <main className="staff-login"><img className="login-logo" src="/brand/TapServe_logo_wordmark.svg" alt="TapServe" /><h1>Administração da plataforma</h1><p className="login-subtitle">Acesso individual à gestão de empresas e unidades.</p>{error && <p className="error" role="alert">{error}</p>}{loading ? <LoadingSkeleton variant="staff" /> : challenge ? <MfaChallenge challenge={challenge} realm="platform" authenticated={() => { window.location.reload(); }} cancel={() => setChallenge(null)} /> : <form onSubmit={event => { void login(event); }} aria-busy={busy}><label>Usuário<input name="username" required maxLength={150} autoComplete="username" disabled={busy} /></label><div><label htmlFor="platform-password">Senha</label><SecretInput label="senha" id="platform-password" name="password" required maxLength={256} autoComplete="current-password" disabled={busy} /></div><button className="ui-button ui-primary login-submit" disabled={busy} type="submit">{busy ? 'Entrando…' : 'Entrar na plataforma'}</button></form>}<p><a href="/staff/login">Acesso da equipe</a></p></main>;
  if (!role) return null;
  if (role !== 'ADMIN') return <main className="staff-main"><PageHeader title="TapServe" description="Acesso da plataforma" /><div className="saas-actions"><button className="secondary" onClick={() => setSecurity(true)}>Segurança da conta</button><button className="secondary" onClick={() => { void leave(); }}>Sair da plataforma</button></div>{security && <MfaSettings realm="platform" close={() => setSecurity(false)} />}{activationCode ? <p>As ferramentas comerciais estão pausadas nesta modalidade.</p> : <PlatformCommerce role={role} />}</main>;
  const pointsOpen = view === 'platform-points' && activationCode && pointUnit?.company_id;
  const directoryView = view === 'units' || pointsOpen ? 'units' : 'companies';
  const invitationsOpen = activationCode && view === 'activation-codes';
  const commercialOpen = !activationCode && (view === 'billing' || view === 'commerce');
  const directoryOpen = !invitationsOpen && !commercialOpen;
  const navLink = (destination: View, label: string, icon: 'users' | 'receipt' | 'table', selected: boolean) =>
    <a href={'#' + destination} aria-current={selected ? 'page' : undefined} onClick={event => { event.preventDefault(); navigate(destination); }}><Icon name={icon} />{label}</a>;
  const navigation = <nav className="staff-navigation" aria-label="Administração da plataforma">
    {navLink('companies', 'Estabelecimentos', 'users', directoryOpen)}
    {activationCode ? navLink('activation-codes', 'Códigos de ativação', 'receipt', invitationsOpen) : <>
      {navLink('billing', 'Faturamento', 'receipt', view === 'billing')}
      {navLink('commerce', 'Operação comercial', 'table', view === 'commerce')}
    </>}
  </nav>;
  const title = invitationsOpen ? 'Códigos de ativação' : commercialOpen ? view === 'billing' ? 'Faturamento' : 'Operação comercial'
    : pointsOpen ? 'Mesas e NFC' : directoryView === 'units' ? 'Unidades' : 'Estabelecimentos';
  const openCreation = (kind: 'company' | 'unit') => {
    setError(''); setChosenCompany(kind === 'unit' && pointCompany?.active ? pointCompany : null); setCreating(kind);
  };
  return <div className="staff-shell management-shell platform-shell">
    <a className="sr-only staff-skip" href="#platform-content">Ir para o conteúdo</a>
    <aside className="staff-sidebar">
      <a className="staff-brand" href="/platform"><img src="/brand/TapServe_logo_wordmark.svg" alt="TapServe" /></a>
      <div className="staff-unit"><strong>Platform</strong><span>Administração da plataforma</span></div>
      {navigation}
    </aside>
    <main className="staff-main" id="platform-content">
      <header className="staff-topbar management-topbar">
        <details className="management-mobile-nav" ref={mobileMenu}><summary>Menu<Icon name="chevron" size={15} /></summary>{navigation}</details>
        <div className="management-current"><strong>Platform</strong></div>
        <details className="management-account">
          <summary><Icon name="user" size={18} />Minha conta</summary>
          <div><button type="button" className="secondary" disabled={busy} onClick={() => setSecurity(true)}>Segurança da conta</button>
            <a className="management-link" href="/staff/login">Acesso da equipe</a>
            <button type="button" className="secondary" disabled={busy} onClick={() => { void leave(); }}>Sair da plataforma</button></div>
        </details>
      </header>
      {directoryOpen && directoryView === 'units' && <nav className="management-breadcrumb" aria-label="Caminho da página">
        <a href="#companies" onClick={event => { event.preventDefault(); navigate('companies'); }}>Estabelecimentos</a>
        <Icon name="chevron" size={14} />
        {pointsOpen
          ? <a href="#units" onClick={event => { event.preventDefault(); navigate('units'); }}>{pointCompany?.name ?? 'Unidades'}</a>
          : <span aria-current="page">{pointCompany?.name ?? 'Todas as unidades'}</span>}
        {pointsOpen && <><Icon name="chevron" size={14} /><span aria-current="page">{pointUnit.name}</span></>}
      </nav>}
      {!invitationsOpen && <PageHeader title={title} action={directoryOpen && !pointsOpen &&
        <button type="button" disabled={busy} onClick={() => openCreation(directoryView === 'companies' ? 'company' : 'unit')}>
          {directoryView === 'companies' ? 'Cadastrar empresa' : 'Cadastrar unidade'}
        </button>} />}
      {error && !creating && <p className="error" role="alert">{error}</p>}
      <Toast message={message} clear={setMessage} />
      {security && <MfaSettings realm="platform" close={() => setSecurity(false)} />}
      {invitationsOpen && <PlatformActivationCodes />}
      {directoryOpen && (pointsOpen
        ? <PlatformPointManagement key={pointUnit.id} companyId={pointsOpen} unitId={pointUnit.id} />
        : directoryView === 'companies' ? <Directory page={companies} number={companyPage} busy={busy} kind="company"
          select={selectCompany} paginate={value => { setCompanyPage(value); setCompanies(null); }} />
          : <Directory page={units} number={unitPage} busy={busy} kind="unit" showPoints={activationCode}
            select={row => { if (row.company_id) { setPointUnit(row); navigate('platform-points'); } }}
            paginate={value => { setUnitPage(value); setUnits(null); }} />)}
      {commercialOpen && (view === 'billing' ? <PlatformBilling /> : <PlatformCommerce role={role} />)}
    {creating && <Editor title={creating === 'company' ? 'Cadastrar empresa' : 'Cadastrar unidade'} close={() => { setCreating(null); setError(''); }} busy={busy}>{error && <p ref={creationError} tabIndex={-1} className="error" role="alert">{error}</p>}<form className="staff-form-grid" onSubmit={event => { void create(event, creating === 'unit'); }} aria-busy={busy}>{creating === 'unit' && <fieldset><legend>Empresa da unidade</legend><label>Empresa<select name="company_id" required value={chosenCompany?.id ?? ''} onChange={event => setChosenCompany(companies?.results.find(row => row.id === event.target.value) ?? null)}><option value="">Selecione uma empresa</option>{chosenCompany && !companies?.results.some(row => row.id === chosenCompany.id) && <option value={chosenCompany.id}>{chosenCompany.name}</option>}{companies?.results.filter(row => row.active).map(row => <option value={row.id} key={row.id}>{row.name}</option>)}</select></label>{companies && <Pagination page={companyPage} next={companies.next !== null} previous={companies.previous !== null} busy={busy} label="Opções de empresa" change={value => { setCompanyPage(value); setCompanies(null); }} />}</fieldset>}<label>Nome {creating === 'company' ? 'da empresa' : 'da unidade'}<input name="name" required maxLength={120} /></label><label>Código {creating === 'company' ? 'da empresa' : 'da unidade'}<input name="slug" required maxLength={80} pattern="[A-Za-z0-9_\-]+" /></label><div className="actions"><button disabled={busy} type="submit">{busy ? 'Salvando…' : creating === 'company' ? 'Cadastrar empresa' : 'Cadastrar unidade'}</button><button className="secondary" type="button" disabled={busy} onClick={requestEditorClose}>Cancelar</button></div></form></Editor>}
  </main></div>;
}

function Directory({ page, number, busy, kind, showPoints = false, select, paginate }: {
  page: Page | null; number: number; busy: boolean; kind: 'company' | 'unit'; showPoints?: boolean;
  select: (entry: Entry) => void; paginate: (page: number) => void;
}) {
  if (!page) return <LoadingSkeleton variant="staff" />;
  const label = kind === 'company' ? 'Estabelecimentos' : 'Unidades';
  return <section className="management-panel" aria-label={label}>
    {page.results.length ? <ul className="management-list">{page.results.map(row => <li key={row.id}>
      <div className="management-list-name"><strong>{row.name}</strong><small>{row.slug}</small></div>
      <StatusTag>{row.active ? 'Ativa' : 'Desativada'}</StatusTag>
      {(kind === 'company' || (showPoints && row.company_id)) && <button type="button" className="secondary" onClick={() => select(row)}>
        {kind === 'company' ? 'Ver unidades' : 'Mesas e NFC'}<Icon name="chevron" size={16} />
      </button>}
    </li>)}</ul> : <EmptyState title={kind === 'company' ? 'Nenhum estabelecimento cadastrado' : 'Nenhuma unidade cadastrada'} />}
    <Pagination page={number} next={Boolean(page.next)} previous={Boolean(page.previous)} busy={busy} label={label} change={paginate} />
  </section>;
}
