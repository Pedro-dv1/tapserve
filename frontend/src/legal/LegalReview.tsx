import { useEffect } from 'react';
import { contact } from './contact';
import type { LegalKind } from './documents';
import './legal.css';

const titles = {
  privacidade: 'Política de Privacidade',
  termos: 'Termos de Uso',
};

export function LegalReview({ kind }: { kind: LegalKind }) {
  return <section className="legal-document">
    <header className="legal-intro">
      <h1>{titles[kind]}</h1>
      <p className="legal-lead">Este documento está em revisão.</p>
      <a href={contact.email}>Fale com o TapServe por e-mail</a>
    </header>
  </section>;
}

export default function PublicLegalPage({ kind }: { kind: LegalKind }) {
  useEffect(() => { document.title = `${titles[kind]} — em revisão | TapServe`; }, [kind]);
  return <div className="legal-standalone"><a className="legal-skip" href="#conteudo-legal">Ir para o conteúdo</a><header className="legal-app-header"><a href="/" aria-label="TapServe — início"><img src="/brand/TapServe_logo_wordmark.svg" width="180" height="60" alt="TapServe" /></a><a href="/staff/login">Acesso da equipe</a></header><main id="conteudo-legal" tabIndex={-1}><LegalReview kind={kind} /></main><footer className="legal-app-footer"><span>TapServe</span><nav aria-label="Documentos legais"><a href="/privacidade">Política de Privacidade</a><a href="/termos">Termos de Uso</a></nav></footer></div>;
}
