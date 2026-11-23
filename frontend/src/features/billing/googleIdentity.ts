import { ApiError } from '../../lib/api';
import { write } from './api';

type GoogleSdk = {
  initialize(options: { client_id: string; nonce: string; ux_mode: 'popup'; callback: (result: { credential?: string }) => void }): void;
  renderButton(element: HTMLElement, options: { type: 'standard'; theme: 'outline'; size: 'large'; text: 'continue_with'; width: string; locale: string }): void;
};

declare global {
  interface Window {
    google?: { accounts?: { id?: GoogleSdk } };
  }
}

export type GoogleChallenge = { client_id: string; nonce: string };

let loading: Promise<GoogleSdk> | undefined;

export function loadGoogleIdentity() {
  const sdk = window.google?.accounts?.id;
  if (sdk) return Promise.resolve(sdk);
  loading ??= new Promise<GoogleSdk>((resolve, reject) => {
    const script = document.createElement('script');
    const fail = () => {
      window.clearTimeout(timer);
      script.remove();
      reject(new Error('Não foi possível carregar o Google. Tente novamente ou continue com seu e-mail.'));
    };
    const timer = window.setTimeout(fail, 12000);
    script.src = 'https://accounts.google.com/gsi/client?hl=pt_BR';
    script.async = true;
    script.referrerPolicy = window.location.protocol === 'http:' ? 'no-referrer-when-downgrade' : 'strict-origin-when-cross-origin';
    script.onerror = fail;
    script.onload = () => {
      window.clearTimeout(timer);
      const identity = window.google?.accounts?.id;
      if (identity) resolve(identity);
      else fail();
    };
    document.head.append(script);
  }).catch(error => {
    loading = undefined;
    throw error;
  });
  return loading;
}

export function prepareGoogle(intent: 'signup' | 'login' | 'link', password?: string) {
  return write<GoogleChallenge>('/auth/google/challenge/', { intent, ...(password ? { password } : {}) });
}

const destinations = new Set([
  '/login?google=resume', '/login?google=account', '/login?google=error',
  '/cadastro?google=profile', '/cadastro?google=email-first', '/cadastro?google=error',
  '/verificar-email?google=mail', '/admin?google=linked', '/admin?google=link-error',
]);

export async function submitGoogleCredential(challenge: GoogleChallenge, credential: string) {
  const { next } = await write<{ next: string }>('/auth/google/credential/', {
    nonce: challenge.nonce,
    credential,
  }).catch((error: unknown) => {
    if (error instanceof ApiError && error.status === 503) {
      throw new Error('O TapServe não conseguiu verificar sua conta com o Google. Tente novamente ou continue com e-mail.');
    }
    throw error;
  });
  if (!destinations.has(next)) throw new Error('Não foi possível retomar o acesso pelo Google.');
  window.location.assign(next);
}
