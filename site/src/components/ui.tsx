import { useEffect, useId, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { contact } from '../config/contact';
import { loginUrl, registrationUrl } from '../config/registration';

export function Icon({ name, size = 22 }: { name: 'arrow' | 'mail' | 'message' | 'nfc' | 'check' | 'plus' | 'close' | 'menu'; size?: number }) {
  const paths = {
    arrow: 'M5 12h14m-6-6 6 6-6 6', mail: 'M3 5h18v14H3zM3 5l9 8 9-8', message: 'M21 11a9 9 0 0 1-13 8l-5 2 1-6A9 9 0 1 1 21 11Z',
    nfc: 'M9 7a7 7 0 0 1 0 10M13 4a11 11 0 0 1 0 16M5 10a3 3 0 0 1 0 4',
    check: 'm5 12 4 4L19 6', plus: 'M12 5v14M5 12h14', close: 'm6 6 12 12M6 18 18 6', menu: 'M4 6h16M4 12h16M4 18h16',
  };
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]} /></svg>;
}
export function LinkButton({ href = '/contato', children, secondary = false }: { href?: string; children: ReactNode; secondary?: boolean }) {
  return <a className={`button${secondary ? ' secondary' : ''}`} href={href}>{children}</a>;
}
export function ContactButtons({ support = false }: { support?: boolean }) {
  return <div className="contact-buttons"><a className="button" href={support ? contact.support : contact.commercial} target="_blank" rel="noopener noreferrer" aria-label="Enviar mensagem pelo WhatsApp, em aplicativo externo"><Icon name="message" />Enviar mensagem</a><a className="button secondary" href={contact.email} aria-label="Enviar e-mail pelo aplicativo de e-mail"><Icon name="mail" />Enviar e-mail</a></div>;
}
export function Photo({ id, alt, priority = false, className = '' }: { id: string; alt: string; priority?: boolean; className?: string }) {
  return <img className={`photo ${className}`} src={`/assets/photography/${id}.webp`} srcSet={`/assets/photography/${id}-640.webp 640w, /assets/photography/${id}-1280.webp 1280w`} sizes="(max-width: 767px) 100vw, 60vw" width="1280" height="960" loading={priority ? 'eager' : 'lazy'} fetchPriority={priority ? 'high' : 'auto'} decoding="async" alt={alt} />;
}
export function Heading({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="section-heading reveal"><h2>{title}</h2>{children && <p>{children}</p>}</div>;
}
export function PageIntro({ title, children }: { title: string; children?: ReactNode }) {
  return <header className="page-intro wrap"><h1>{title}</h1>{children && <p>{children}</p>}</header>;
}
export function Tabs({ labels, children, active, change, name }: { labels: string[]; children: ReactNode; active: number; change: (index: number) => void; name: string }) {
  const id = useId();
  return <><div className="tabs" role="tablist" aria-label={name}>{labels.map((label, index) => <button key={label} id={`${id}-tab-${index}`} role="tab" aria-selected={active === index} aria-controls={`${id}-panel`} tabIndex={active === index ? 0 : -1} onClick={() => change(index)} onKeyDown={event => {
    const next = event.key === 'ArrowRight' ? (index + 1) % labels.length : event.key === 'ArrowLeft' ? (index + labels.length - 1) % labels.length : event.key === 'Home' ? 0 : event.key === 'End' ? labels.length - 1 : null;
    if (next !== null) { event.preventDefault(); change(next); document.getElementById(`${id}-tab-${next}`)?.focus(); }
  }}>{label}</button>)}</div><div id={`${id}-panel`} role="tabpanel" aria-labelledby={`${id}-tab-${active}`} tabIndex={0} className="tab-panel" key={active}>{children}</div></>;
}
export function Accordion({ items }: { items: { id: string; question: string; answer: string }[] }) {
  return <div className="accordion">{items.map(item => <details id={item.id} key={item.id}><summary>{item.question}<span aria-hidden="true">+</span></summary><p>{item.answer}</p></details>)}</div>;
}
export function FinalCTA() { return <section className="final-cta"><div className="wrap reveal"><h2>Comece a usar o TapServe.</h2><div className="contact-buttons">{registrationUrl && <LinkButton href={registrationUrl}>Criar conta</LinkButton>}<LinkButton secondary={Boolean(registrationUrl)}>Solicitar demonstração</LinkButton></div></div></section>; }
export function MobileMenu({ path }: { path: string | undefined }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const desktop = window.matchMedia('(min-width: 1024px)');
    const closeOnDesktop = () => { if (desktop.matches) dialog.current?.close(); };
    desktop.addEventListener('change', closeOnDesktop);
    return () => desktop.removeEventListener('change', closeOnDesktop);
  }, []);

  return <div className="mobile-menu">
    <button className="icon-button" aria-label="Abrir menu" aria-expanded={open} aria-haspopup="dialog" aria-controls="mobile-nav" onClick={() => { dialog.current?.showModal(); setOpen(true); }}><Icon name="menu" /></button>
    <dialog className="mobile-menu-panel" id="mobile-nav" ref={dialog} aria-label="Menu" onClose={() => setOpen(false)}>
      <div className="mobile-menu-top"><a className="brand" href="/" aria-label="TapServe — início"><img src="/assets/brand/B01-logo-wordmark-black.svg" width="180" height="60" alt="TapServe" /></a><button className="icon-button" aria-label="Fechar menu" onClick={() => dialog.current?.close()}><Icon name="close" /></button></div>
      <nav aria-label="Navegação mobile">
        {[...navLinks, ['Para quem', '/para-quem'], ['Contato', '/contato'], ['Suporte', '/suporte']].map(([label, href]) => <a key={href} href={href} aria-current={path === href ? 'page' : undefined}>{label}</a>)}
        {loginUrl && <a href={loginUrl}>Entrar</a>}
        <LinkButton>Solicitar demo</LinkButton>
      </nav>
    </dialog>
  </div>;
}
export const navLinks = [['Como funciona', '/como-funciona'], ['Funcionalidades', '/funcionalidades'], ['Acesso NFC', '/nfc'], ['Demonstração', '/demonstracao']] as const;
