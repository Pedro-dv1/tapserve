import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { test } from 'node:test';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import ts from 'typescript';

const hooks = registerHooks({ resolve(specifier, context, next) {
  if (specifier.startsWith('.') && context.parentURL?.includes('/src/')) {
    const url = new URL(specifier + '.ts', context.parentURL);
    if (existsSync(url)) return next(url.href, context);
  }
  return next(specifier, context);
}, load(url, context, next) {
  if (!url.endsWith('/GoogleButton.tsx')) return next(url, context);
  const source = readFileSync(new URL(url), 'utf8');
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.ESNext, jsx: ts.JsxEmit.ReactJSX },
  });
  return { format: 'module', source: outputText, shortCircuit: true };
} });
const { loadGoogleIdentity, prepareGoogle, submitGoogleCredential } = await import('../src/features/billing/googleIdentity.ts');
const { default: GoogleButton } = await import('../src/features/billing/GoogleButton.tsx');
hooks.deregister();

function setBrowser(t, window, document) {
  const original = { window: globalThis.window, document: globalThis.document };
  Object.assign(globalThis, { window, document });
  t.after(() => Object.assign(globalThis, original));
}

test('Google stays visible and disabled when the provider is unavailable', () => {
  const markup = renderToStaticMarkup(createElement(GoogleButton, { intent: 'login', available: false }));
  const description = markup.match(/aria-describedby="([^"]+)"/)?.[1];
  assert.ok(description);
  assert.match(markup, /<button[^>]+disabled=""[^>]*>Continuar com Google<\/button>/);
  assert.ok(markup.includes(`id="${description}"`));
  assert.match(markup, /Acesso com Google indisponível neste ambiente\./);
  const loading = renderToStaticMarkup(createElement(GoogleButton, { intent: 'signup', available: null }));
  assert.match(loading, /Verificando acesso com Google/);
});

test('Google SDK loads once from the official origin and recovers on retry', async t => {
  const scripts = [];
  const browser = { location: { protocol: 'http:' }, setTimeout, clearTimeout };
  setBrowser(t, browser, {
    createElement(tag) {
      assert.equal(tag, 'script');
      return { remove() { this.removed = true; } };
    },
    head: { append(script) { scripts.push(script); } },
  });

  const loading = loadGoogleIdentity();
  assert.equal(loading, loadGoogleIdentity());
  assert.equal(scripts.length, 1);
  assert.equal(scripts[0].src, 'https://accounts.google.com/gsi/client?hl=pt_BR');
  assert.equal(scripts[0].referrerPolicy, 'no-referrer-when-downgrade');
  scripts[0].onerror();
  await assert.rejects(loading, /carregar o Google/);
  assert.ok(scripts[0].removed);

  const retry = loadGoogleIdentity();
  const id = {};
  browser.google = { accounts: { id } };
  scripts[1].onload();
  assert.equal(await retry, id);
});

test('Google credentials travel only to the session API with CSRF and accept known local destinations', async t => {
  const navigations = [];
  const mutations = [];
  let destination = 'https://external.example/steal';
  setBrowser(t, { location: { assign: url => navigations.push(url) } });
  t.mock.method(globalThis, 'fetch', async (path, options) => {
    assert.equal(options.credentials, 'same-origin');
    if (path === '/api/v1/csrf/') return Response.json({ csrf_token: 'csrf-fixture' });
    assert.equal(options.headers['X-CSRFToken'], 'csrf-fixture');
    mutations.push([path, JSON.parse(options.body)]);
    return path.endsWith('challenge/')
      ? Response.json({ client_id: 'web-client', nonce: 'nonce-fixture' })
      : Response.json({ next: destination });
  });

  const challenge = await prepareGoogle('signup');
  await assert.rejects(submitGoogleCredential(challenge, 'credential-fixture'), /retomar o acesso/);
  assert.deepEqual(navigations, []);
  destination = '/cadastro?google=profile';
  await submitGoogleCredential(challenge, 'credential-fixture');
  assert.deepEqual(navigations, [destination]);
  assert.deepEqual(mutations, [
    ['/api/v1/auth/google/challenge/', { intent: 'signup' }],
    ['/api/v1/auth/google/credential/', { nonce: 'nonce-fixture', credential: 'credential-fixture' }],
    ['/api/v1/auth/google/credential/', { nonce: 'nonce-fixture', credential: 'credential-fixture' }],
  ]);
});

test('a 503 during credential verification explains that Google could not be verified', async t => {
  t.mock.method(globalThis, 'fetch', async path => (
    path === '/api/v1/csrf/'
      ? Response.json({ csrf_token: 'csrf-fixture' })
      : Response.json({}, { status: 503 })
  ));
  await assert.rejects(
    submitGoogleCredential({ client_id: 'web-client', nonce: 'nonce-fixture' }, 'credential-fixture'),
    /não conseguiu verificar sua conta com o Google/,
  );
});
