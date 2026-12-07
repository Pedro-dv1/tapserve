const configured = import.meta.env.VITE_TAPSERVE_APP_ORIGIN?.trim();
const appOrigin = configured ? new URL(configured) : import.meta.env.DEV ? new URL('http://127.0.0.1:5173') : null;
if (appOrigin && (appOrigin.href !== `${appOrigin.origin}/` ||
  (appOrigin.protocol !== 'https:' && !(appOrigin.protocol === 'http:' && ['localhost', '127.0.0.1'].includes(appOrigin.hostname))))) {
  throw new Error('VITE_TAPSERVE_APP_ORIGIN deve ser uma origem HTTPS ou HTTP em loopback.');
}

export const registrationUrl = appOrigin && `${appOrigin.origin}/cadastro`;
export const loginUrl = appOrigin && `${appOrigin.origin}/login`;

