export function customerRoute(path: string) {
  const product = /^\/customer\/products\/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\/?$/i.exec(path);
  if (product?.[1]) return { tab: 'product' as const, product: product[1] };
  if (/^\/customer\/?$/.test(path)) return { tab: 'home' as const, product: '' };
  const tab = /^\/customer\/(menu|cart|orders|table)\/?$/.exec(path)?.[1];
  if (tab === 'menu' || tab === 'cart' || tab === 'orders' || tab === 'table') return { tab, product: '' };
  return { tab: 'not-found' as const, product: '' };
}

export const subscriptionStatusPath = '/assinatura/status';

export function appRoute(path: string) {
  if (/^\/(?:admin\/faturamento|contratacao\/(?:pendente|sucesso))\/?$/.test(path)) return 'subscription-redirect';
  if (/^\/(?:cadastro|login|verificar-email|recuperar-senha|redefinir-senha|onboarding|contratar|assinatura\/status)\/?$/.test(path)) return 'owner';
  if (/^\/(privacidade|termos)\/?$/.test(path)) return 'legal';
  if (/^\/a\/[^/]+\/?$/.test(path) || customerRoute(path).tab !== 'not-found') return 'customer';
  if (/^\/staff\/receipt\/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\/?$/i.test(path)) return 'receipt';
  if (/^\/staff(?:\/(?:login|points|menu|operation|orders|calls|more|production|settings))?\/?$/.test(path)) return 'staff';
  if (/^\/admin(?:\/(?:staff|points|menu|operation|orders|calls|production|settings|assinatura|reports))?\/?$/.test(path)) return 'staff';
  if (/^\/platform\/?$/.test(path)) return 'platform';
  return path === '/' ? 'health' : 'not-found';
}
