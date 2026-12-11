import { useEffect, useState } from 'react';
import { ApiError, decodePublicContext, exchangePoint, request } from '../../lib/api';
import type { PublicContext } from '../../lib/api';
import { LoadingSkeleton } from '../../components/Interface';
import CustomerWorkspace from './CustomerWorkspace';

export default function CustomerScreen() {
  const [context, setContext] = useState<PublicContext | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let current = true;
    const controller = new AbortController();
    const token = window.location.pathname.startsWith('/a/') ? window.location.pathname.slice(3).replace(/\/$/, '') : null;
    const access = token ? exchangePoint(token) : request('/api/v1/public/context/', 'GET', undefined, controller.signal).then(decodePublicContext);
    void access.then(value => {
      if (!current) return;
      try { sessionStorage.removeItem('tapserve:admission'); } catch { /* Legacy storage is optional. */ }
      setContext(value); setError('');
      if (token) window.history.replaceState(null, '', '/customer');
    }).catch((cause: unknown) => {
      if (!current) return;
      setError(cause instanceof ApiError && cause.status === 404
        ? 'Este link não está disponível. Confira o identificador atual da mesa.'
        : cause instanceof Error ? cause.message : 'Não foi possível abrir o atendimento.');
    }).finally(() => { if (current) setLoading(false); });
    return () => { current = false; controller.abort(); };
  }, [attempt]);
  return <main className="customer-root">{!context && <img className="wordmark" src="/brand/TapServe_logo_wordmark.svg" alt="TapServe" />}
    {loading && <LoadingSkeleton variant="menu" />}
    {error && <section><h1>Não foi possível abrir o atendimento</h1><p className="error" role="alert">{error}</p><button disabled={loading} onClick={() => { setError(''); setLoading(true); setAttempt(value => value + 1); }}>Tentar novamente</button></section>}
    {context && <CustomerWorkspace key={context.device_id} context={context} />}
  </main>;
}
