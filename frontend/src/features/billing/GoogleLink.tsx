import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState } from '../../components/Interface';
import { read } from './api';
import type { GoogleConfig } from './api';
import { Field } from './OwnerForm';
import GoogleButton from './GoogleButton';
import { prepareGoogle } from './googleIdentity';
import type { GoogleChallenge } from './googleIdentity';

export default function GoogleLink() {
  const [config, setConfig] = useState<GoogleConfig | null>(null);
  const [returned] = useState(() => new URLSearchParams(location.search).get('google'));
  const [editing, setEditing] = useState(false);
  const [pending, setPending] = useState(false);
  const [challenge, setChallenge] = useState<GoogleChallenge | null>(null);
  const [error, setError] = useState('');
  const sending = useRef(false);
  useEffect(() => {
    const controller = new AbortController();
    void read<GoogleConfig>('/auth/google/challenge/', controller.signal).then(setConfig).catch(() => {});
    if (returned === 'linked' || returned === 'link-error') history.replaceState(null, '', location.pathname);
    return () => controller.abort();
  }, [returned]);

  async function link(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (sending.current) return;
    const data = new FormData(event.currentTarget);
    sending.current = true; setPending(true); setError('');
    try { setChallenge(await prepareGoogle('link', String(data.get('password') ?? ''))); }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Não foi possível vincular o Google.'); }
    finally { sending.current = false; setPending(false); }
  }

  if (!config?.can_link && !config?.linked && returned !== 'link-error') return null;
  return <section className="saas-card" aria-label="Acesso com Google">
    <h2>Acesso com Google</h2>
    {config?.linked && <p role={returned === 'linked' ? 'status' : undefined}>Conta Google vinculada.</p>}
    {returned === 'link-error' && <ErrorState message="Não foi possível vincular. Escolha no Google a conta com o mesmo e-mail do TapServe." />}
    {config?.can_link && <>
      <p>Confirme sua senha e escolha no Google a conta com o mesmo e-mail do TapServe.</p>
      {!editing && <button className="saas-secondary" type="button" onClick={() => setEditing(true)}>Vincular conta Google</button>}
      {editing && !challenge && <form className="saas-inline-form" onSubmit={event => { void link(event); }}>
        <Field label="Senha atual" name="password" type="password" required maxLength={256} autoComplete="current-password" disabled={pending} />
        {error && <ErrorState message={error} />}
        <button className="saas-primary" disabled={pending}>{pending ? 'Conferindo senha…' : 'Confirmar senha'}</button>
      </form>}
      {challenge && <GoogleButton intent="link" challenge={challenge} onRetry={() => setChallenge(null)} />}
    </>}
  </section>;
}

