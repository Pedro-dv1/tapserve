import { useEffect, useId, useRef, useState } from 'react';
import { loadGoogleIdentity, prepareGoogle, submitGoogleCredential } from './googleIdentity';
import type { GoogleChallenge } from './googleIdentity';

type Props = {
  available?: boolean | null;
  disabled?: boolean;
  onAuthenticating?: (value: boolean) => void;
} & (
  | { intent: 'login' | 'signup'; challenge?: never; onRetry?: never }
  | { intent: 'link'; challenge: GoogleChallenge; onRetry: () => void }
);

export default function GoogleButton({ available = true, intent, challenge, onRetry, disabled, onAuthenticating }: Props) {
  const availabilityId = useId();
  const container = useRef<HTMLDivElement>(null);
  const blocked = useRef(false);
  const submitting = useRef(false);
  const preparation = useRef<{ attempt: number; intent: Props['intent']; request: Promise<GoogleChallenge> } | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [status, setStatus] = useState<'loading' | 'ready' | 'validating' | 'error'>('loading');
  const [error, setError] = useState('');
  useEffect(() => { blocked.current = Boolean(disabled); }, [disabled]);

  useEffect(() => {
    const element = container.current;
    if (!available || !element) return;
    let active = true;
    let observer: ResizeObserver | undefined;

    function fail(cause: unknown) {
      if (!active) return;
      setError(cause instanceof Error ? cause.message : 'Não foi possível continuar com o Google.');
      setStatus('error');
    }

    async function initialize() {
      if (!challenge && (preparation.current?.attempt !== attempt || preparation.current.intent !== intent)) {
        preparation.current = { attempt, intent, request: prepareGoogle(intent) };
      }
      const [sdk, session] = await Promise.all([
        loadGoogleIdentity(),
        challenge ?? preparation.current?.request,
      ]);
      if (!session) throw new Error('Não foi possível iniciar o acesso pelo Google.');
      if (!active || !element) return;
      sdk.initialize({
        client_id: session.client_id,
        nonce: session.nonce,
        ux_mode: 'popup',
        callback(result) {
          // The button only returns a credential on success. Closing the popup leaves it usable.
          if (!active || blocked.current || submitting.current || !result.credential) return;
          submitting.current = true;
          setStatus('validating');
          onAuthenticating?.(true);
          void submitGoogleCredential(session, result.credential).catch(cause => {
            submitting.current = false;
            if (active) onAuthenticating?.(false);
            fail(cause);
          });
        },
      });
      let lastWidth = 0;
      function render() {
        if (!active || !element) return;
        const width = Math.min(400, Math.floor(element.clientWidth));
        if (width <= 0 || width === lastWidth) return;
        lastWidth = width;
        element.replaceChildren();
        try {
          sdk.renderButton(element, { type: 'standard', theme: 'outline', size: 'large', text: 'continue_with', width: String(width), locale: 'pt_BR' });
          setStatus(current => current === 'loading' ? 'ready' : current);
        } catch (cause) {
          fail(cause);
        }
      }
      render();
      observer = new ResizeObserver(render);
      observer.observe(element);
    }

    void initialize().catch(fail);
    return () => { active = false; observer?.disconnect(); element.replaceChildren(); };
  }, [attempt, available, challenge, intent, onAuthenticating]);

  function retry() {
    if (onRetry) { onRetry(); return; }
    setError('');
    setStatus('loading');
    setAttempt(value => value + 1);
  }

  if (!available) return <div className="saas-google-unavailable" aria-busy={available === null}>
    <button className="saas-secondary saas-google-action" type="button" disabled aria-describedby={availabilityId}>
      {available === null && <span className="saas-spinner" aria-hidden="true" />}Continuar com Google
    </button>
    <p id={availabilityId} className={available === null ? 'sr-only' : 'saas-hint'} role="status">
      {available === null ? 'Verificando acesso com Google…' : 'Acesso com Google indisponível neste ambiente.'}
    </p>
  </div>;

  const busy = status === 'loading' || status === 'validating';
  return <div className="saas-google" aria-busy={busy}>
    <div className="saas-google-slot">
      <div ref={container} className="saas-google-widget" inert={disabled || status !== 'ready'} />
      {(busy || (disabled && status === 'ready')) && <button className="saas-secondary saas-google-action" type="button" disabled>
        {busy && <span className="saas-spinner" aria-hidden="true" />}
        <span role={busy ? 'status' : undefined}>{status === 'validating' ? 'Validando acesso com Google…' : 'Continuar com Google'}</span>
      </button>}
      {status === 'error' && <button className="saas-secondary saas-google-action" type="button" onClick={retry} disabled={disabled}>Tentar novamente</button>}
    </div>
    {status === 'error' && <p className="saas-google-error" role="alert">{error}</p>}
  </div>;
}
