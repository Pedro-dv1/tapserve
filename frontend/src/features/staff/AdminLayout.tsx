import { OrderAttention } from './OrderAttention';
import type { ReactNode } from 'react';
import type { StaffContext } from '../../lib/api';
import { Icon } from '../../components/Interface';
import AccountMenu from './AccountMenu';
import type { StaffPage } from './navigation';
import { staffHome } from './navigation';
import './management.css';

export default function AdminLayout({ context, pages, current, busy, leave, children }: { context: StaffContext; pages: StaffPage[]; current: StaffPage | undefined; busy: boolean; leave: () => void; children: ReactNode }) {
  const overview = pages.find(page => page.href === '/admin');
  const home = overview?.href ?? staffHome(context);
  const link = (page: StaffPage) => <a href={page.href} key={page.href} aria-current={current?.href === page.href ? 'page' : undefined}>
    <span className="navigation-icon"><Icon name={page.icon} /><OrderAttention href={page.href} /></span>{page.label}
  </a>;
  const navigationLinks = <>
    {overview && link(overview)}
    {['Expediente', 'Gestão'].map(group => {
      const items = pages.filter(page => page !== overview && page.group === group);
      return items.length > 0 && <div key={group}><h2>{group}</h2>{items.map(link)}</div>;
    })}
    {context.auth_strength !== 'password' && <a href="/staff/login">Entrar com senha para gestão</a>}
  </>;
  return <div className="staff-shell admin-shell management-shell">
    <a className="sr-only staff-skip" href="#staff-content">Ir para o conteúdo</a>
    <aside className="staff-sidebar">
      <a className="staff-brand" href={home}><img src="/brand/TapServe_logo_wordmark.svg" alt="TapServe" /></a>
      <div className="staff-unit"><strong>{context.unit_name}</strong><span>{context.company_name}</span></div>
      <nav className="staff-navigation" aria-label="Administração da unidade">{navigationLinks}</nav>
    </aside>
    <main className="staff-main" id="staff-content">
      <header className="staff-topbar management-topbar admin-topbar">
        <details className="management-mobile-nav">
          <summary aria-label="Menu"><Icon name="menu" size={22} /></summary>
          <nav className="staff-navigation" aria-label="Administração da unidade">
            {navigationLinks}
            <button type="button" className="secondary admin-mobile-logout" disabled={busy} onClick={leave}>{busy ? 'Saindo…' : 'Sair'}</button>
          </nav>
        </details>
        <div className="management-current">
          <strong>{context.unit_name}</strong><span>{current?.label ?? 'Administração'}</span>
        </div>
        {context.company_slug && context.unit_slug && <div className="management-login-codes">
          <span><b>{context.company_slug}</b> · Empresa</span>
          <span><b>{context.unit_slug}</b> · Unidade</span>
        </div>}
        <AccountMenu context={context} busy={busy} leave={leave} />
      </header>
      {children}
    </main>
  </div>;
}
