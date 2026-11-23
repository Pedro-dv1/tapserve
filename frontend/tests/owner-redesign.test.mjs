import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
import { test } from 'node:test';
import { focusObscured, keyboardGeometry } from '../src/lib/mobileKeyboard.ts';
import { monthlyQuote, phoneDisplay, phoneValue, validPhone } from '../src/features/billing/format.ts';

const hook = registerHooks({
  resolve(specifier, context, next) {
    return next(specifier === '../../lib/api' && context.parentURL?.endsWith('/billing/api.ts')
      ? specifier + '.ts' : specifier, context);
  },
});
const { syncSubscription } = await import('../src/features/billing/api.ts');
hook.deregister();

test('subscription update posts with CSRF and preserves the authorization returned by the server', async t => {
  const original = globalThis.fetch;
  t.after(() => { globalThis.fetch = original; });
  let status = 503;
  const calls = [];
  globalThis.fetch = async (path, options) => {
    if (path.endsWith('/csrf/')) return Response.json({ csrf_token: 'test-csrf' });
    calls.push([path, options.method, options.headers['X-CSRFToken'], options.body]);
    return Response.json({ financial_access: false, subscription: { status: 'ACTIVE' } }, { status });
  };
  await assert.rejects(syncSubscription(), error => error.status === 503);
  status = 200;
  assert.equal((await syncSubscription()).financial_access, false);
  assert.deepEqual(calls, Array.from({ length: 2 }, () => [
    '/api/v1/billing/subscription/', 'POST', 'test-csrf', '{}',
  ]));
});

test('Brazilian phone formatting preserves mobile, landline and international input', () => {
  assert.equal(phoneDisplay('11999999999'), '(11) 99999-9999');
  assert.equal(phoneDisplay('1133332222'), '(11) 3333-2222');
  assert.equal(phoneDisplay('+55 (11) 99999 9999'), '+55 (11) 99999-9999');
  assert.equal(phoneDisplay('+1 555 010 2020'), '+1 555 010 2020');
  assert.equal(phoneValue('+55 (11) 99999-9999'), '+5511999999999');
  assert.equal(validPhone('+55 (11) 99999-9999'), true);
  assert.equal(validPhone('(11) 3333-2222'), true);
  assert.equal(validPhone('(20) 99999-9999'), false);
  assert.equal(validPhone('(11) 89999-9999'), false);
});

test('checkout quote follows method-specific server prices and addon limits', () => {
  const plan = { card_cents: 15990, pix_cents: 16000, table_limit: 50, internal: false };
  const limits = { max_extra_blocks: 50, extra_cents: 5990, extra_tables: 20 };
  assert.deepEqual(monthlyQuote(plan, 'CARD', 2, limits), {
    quantity: 2, base: 15990, extra: 11980, addedTables: 40, total: 27970, tableLimit: 90,
  });
  assert.equal(monthlyQuote(plan, 'PIX_OFFER', 0, limits).total, 16000);
  assert.equal(monthlyQuote(plan, 'PIX', 51, limits).quantity, 50);
  assert.equal(monthlyQuote(plan, 'PIX', -1, limits).quantity, 0);
  assert.equal(monthlyQuote({ ...plan, internal: true }, 'CARD', 3, limits).extra, 0);
});

test('keyboard geometry distinguishes iOS visual overlap and Android content resize', () => {
  assert.deepEqual(keyboardGeometry(800, 800, 25, 460), { obscured: 315, contracted: 340 });
  assert.deepEqual(keyboardGeometry(460, 800, 0, 460), { obscured: 0, contracted: 340 });
  assert.deepEqual(keyboardGeometry(800, 800, 0, 800), { obscured: 0, contracted: 0 });
  assert.equal(focusObscured({ top: 90, bottom: 500 }, 25, 460), true);
  assert.equal(focusObscured({ top: 90, bottom: 320 }, 25, 460), false);
});

