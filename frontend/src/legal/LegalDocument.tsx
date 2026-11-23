import { useEffect } from 'react';
import { legalDocuments, legalSources, legalVersion } from './documents';
import type { LegalKind } from './documents';
import './legal.css';

export function LegalDocument({ kind }: { kind: LegalKind }) {
  const document = legalDocuments[kind];
  return <div className="legal-document">
    <header className="legal-intro" id="documento">
      <nav className="legal-tabs" aria-label="Documentos legais"><a href="/privacidade" aria-current={kind === 'privacidade' ? 'page' : undefined}>Privacidade</a><a href="/termos" aria-current={kind === 'termos' ? 'page' : undefined}>Termos de Uso</a></nav>
      <h1>{document.title}</h1><p className="legal-lead">{document.introduction}</p>
      <p className="legal-meta">Última atualização: <time dateTime={legalVersion}>14 de novembro de 2026</time><span aria-hidden="true"> · </span>Versão {legalVersion}</p>
      <aside className="legal-pending" aria-label="Informações pendentes de preenchimento"><strong>Informações a completar antes da publicação</strong><p>O conteúdo integral está disponível abaixo. Os campos entre colchetes identificam dados empresariais, definições operacionais e condições ainda pendentes de confirmação. Vigência: [PREENCHER ANTES DA PUBLICAÇÃO].</p></aside>
    </header>
    <div className="legal-layout">
      <nav className="legal-index" aria-label={`Índice — ${document.title}`}><h2>Neste documento</h2><ol>{document.sections.map((section, index) => <li key={section.id}><a href={`#${section.id}`}><span aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>{section.title}</a></li>)}</ol><a className="legal-source-link" href="#fontes-oficiais">Fontes oficiais consultadas</a></nav>
      <article className="legal-body" aria-label={document.title}>
        {document.sections.map((section, index) => <section key={section.id} id={section.id} aria-labelledby={`titulo-${section.id}`} tabIndex={-1}><h2 id={`titulo-${section.id}`}><span className="legal-section-number" aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>{section.title}</h2>{section.content}<a className="legal-back" href="#documento">Voltar ao início do documento ↑</a></section>)}
        <section id="fontes-oficiais" aria-labelledby="titulo-fontes" tabIndex={-1}><h2 id="titulo-fontes">Fontes oficiais consultadas</h2><p>Referências consultadas em 14 de novembro de 2026. Foram utilizados textos oficiais atualizados da Câmara dos Deputados quando o acesso ao Planalto apresentou bloqueio. As referências orientam este conteúdo e não representam certificação ou declaração de conformidade integral do serviço.</p><ul className="legal-sources">{legalSources.map(([label, href]) => <li key={href}><a href={href}>{label}</a></li>)}</ul><a className="legal-back" href="#documento">Voltar ao início do documento ↑</a></section>
      </article>
    </div>
  </div>;
}

export default function PublicLegalPage({ kind }: { kind: LegalKind }) {
  useEffect(() => { document.title = `${legalDocuments[kind].title} | TapServe`; }, [kind]);
  return <div className="legal-standalone"><a className="legal-skip" href="#conteudo-legal">Ir para o conteúdo</a><header className="legal-app-header"><a href="/" aria-label="TapServe — início"><img src="/brand/TapServe_logo_wordmark.svg" width="180" height="60" alt="TapServe" /></a><a href="/staff/login">Acesso da equipe</a></header><main id="conteudo-legal" tabIndex={-1}><LegalDocument kind={kind} /></main><footer className="legal-app-footer"><span>TapServe</span><nav aria-label="Documentos legais"><a href="/privacidade">Política de Privacidade</a><a href="/termos">Termos de Uso</a></nav></footer></div>;
}
