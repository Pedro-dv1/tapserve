const appOrigin = import.meta.env.VITE_TAPSERVE_APP_ORIGIN?.replace(/\/$/, '') ?? (import.meta.env.DEV ? 'http://127.0.0.1:5173' : '');

export const registrationUrl = appOrigin + '/cadastro';

