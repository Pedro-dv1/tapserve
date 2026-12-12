import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';

const orderId = '11111111-1111-4111-8111-111111111111';
const otherId = '22222222-2222-4222-8222-222222222222';
const created = '2026-06-01T12:00:00Z';
const longNote = 'semcebola'.repeat(30);
const item = {
  id: 'item-a', order_id: orderId, session_id: 'session-a', product_id: 'product-a',
  version: 1, quantity: 2, status: 'NEW', fulfillment_mode: 'TAKEAWAY', line_total: '10.00',
  participant_name: 'Cliente A', delivered_by_id: null, sector_id: 'sector-a',
  snapshot: { name: 'Lanche selecionado', sector_name: 'Cozinha', options: [{ id: 'extra', name: 'Cheddar' }] },
  point_names: ['Retirada 07'], notes: longNote, can_customer_change: false, created_at: created, editable_until: created,
};
const batches = [
  { id: otherId, point_names: ['Outra mesa'], created_at: created, items: [{ ...item, id: 'item-b', order_id: otherId, point_names: ['Outra mesa'], snapshot: { ...item.snapshot, name: 'Item alheio' } }] },
  { id: orderId, point_names: item.point_names, created_at: created, notes: 'Observação geral', items: [
    item, { ...item, id: 'item-c', status: 'READY', snapshot: { ...item.snapshot, name: 'Suco do mesmo pedido' } },
  ] },
];
const frame = (kind, event_id, payload) => JSON.stringify({ type: 'refresh', kind, event_id, payload });
const ready = frame('ORDER_READY_FOR_DELIVERY', '50', { order_id: orderId, point_label: 'Retirada 07' });

export async function testOrderAlerts(browser, baseURL) {
  async function open(hasVibration, run) {
    const context = await browser.newContext({ baseURL, reducedMotion: 'reduce' });
    const sockets = [];
    const errors = [];
    let resolveSocket;
    let resolveAck;
    await context.addInitScript(supported => {
      window.testTones = 0;
      window.testVibrations = [];
      window.testPrints = 0;
      const oscillator = AudioContext.prototype.createOscillator;
      AudioContext.prototype.createOscillator = function () {
        window.testTones++;
        return oscillator.call(this);
      };
      Object.defineProperty(navigator, 'vibrate', {
        value: supported ? (pattern) => { window.testVibrations.push(pattern); return true; } : undefined,
      });
      const open = window.open.bind(window);
      window.open = (...args) => {
        const popup = open(...args);
        if (popup) popup.print = () => { window.testPrints++; };
        return popup;
      };
    }, hasVibration);
    await context.routeWebSocket('**/ws/v1/staff/', socket => {
      sockets.push(socket);
      socket.onMessage(message => {
        if (JSON.parse(message).type === 'heartbeat_ack') resolveAck?.();
      });
      socket.send(frame('SNAPSHOT_REQUIRED', null));
      resolveSocket?.(socket);
    });
    await context.route('**/api/**', route => {
      const path = new URL(route.request().url()).pathname;
      const page = results => ({ count: results.length, next: null, previous: null, results });
      if (path.endsWith('/staff/me/')) return route.fulfill({ json: {
        staff: { id: 'employee', name: 'Funcionário QA', login_code: 'qa', role: 'WAITER', active: true,
          permissions: ['VIEW_OPERATION', 'VIEW_ALL_TABLES', 'UPDATE_PRODUCTION_STATUS', 'CLAIM_DELIVERY', 'COMPLETE_DELIVERY'] },
        auth_strength: 'pin', financial_access: true, company_name: 'QA', unit_id: 'unit', unit_name: 'QA',
      } });
      if (path.endsWith('/staff/orders/')) return route.fulfill({ json: page(batches) });
      if (path.endsWith('/production/items/')) return route.fulfill({ json: page(batches.flatMap(batch => batch.items)) });
      if (path.endsWith('/staff/deliveries/')) return route.fulfill({ json: page([]) });
      if (path.endsWith('/unit-logo/')) return route.fulfill({ json: { logo_url: null } });
      const ticket = batches.find(batch => path.endsWith(`/staff/orders/${batch.id}/print/`));
      if (ticket) return route.fulfill({ json: ticket });
      throw new Error(`Unexpected order fixture request: ${path}`);
    });
    try {
      const page = await context.newPage();
      page.on('pageerror', error => errors.push(error.message));
      await page.goto('/staff/orders');
      await page.getByRole('heading', { name: 'Retirada 07' }).waitFor();
      const deadline = description => delay(10_000, undefined, { ref: false }).then(() => { throw new Error(description); });
      const waitForSocket = (index) => sockets[index] ?? Promise.race([
        new Promise(resolve => { resolveSocket = resolve; }), deadline('Socket did not connect'),
      ]);
      const send = async (socket, ...messages) => {
        const acknowledged = new Promise(resolve => { resolveAck = resolve; });
        for (const message of messages) socket.send(message);
        socket.send(JSON.stringify({ type: 'heartbeat' }));
        await Promise.race([acknowledged, deadline('Socket did not acknowledge the test heartbeat')]);
      };
      await run(page, waitForSocket, send);
      assert.deepEqual(errors, []);
    } finally {
      await context.close();
    }
  }

  await open(true, async (page, waitForSocket, send) => {
    let socket = await waitForSocket(0);
    const tones = () => page.evaluate(() => window.testTones);
    await page.getByRole('button', { name: 'Ativar som' }).click();
    await page.getByRole('button', { name: 'Silenciar som' }).waitFor();
    const creation = frame('ORDER_CREATED', '1');
    await send(socket, frame('SNAPSHOT_REQUIRED', null), frame('ITEM_STATUS_CHANGED', '2'));
    assert.equal(await tones(), 0);
    await send(socket, creation, creation);
    assert.equal(await tones(), 1);
    await socket.close({ code: 1013 });
    socket = await waitForSocket(1);
    await send(socket, creation);
    assert.equal(await tones(), 1);
    await send(socket, frame('ORDER_CREATED', '3'));
    assert.equal(await tones(), 2);

    await page.reload();
    socket = await waitForSocket(2);
    await page.getByRole('button', { name: 'Silenciar som' }).waitFor();
    await page.getByRole('heading', { name: 'Pedidos', exact: true }).click();
    await page.getByText('O som será liberado na próxima interação com a página.').waitFor({ state: 'hidden' });
    assert.equal(await tones(), 0);
    await send(socket, frame('ORDER_CREATED', '4'));
    assert.equal(await tones(), 1);
    await page.getByRole('button', { name: 'Silenciar som' }).click();
    await send(socket, frame('ORDER_CREATED', '5'));
    assert.equal(await tones(), 1);

    await page.reload();
    socket = await waitForSocket(3);
    await page.getByRole('button', { name: 'Ativar som' }).waitFor();
    await page.getByRole('heading', { name: 'Pedidos', exact: true }).click();
    await send(socket, frame('ORDER_CREATED', '6'));
    assert.equal(await tones(), 0);

    await send(socket, ready, ready);
    await page.getByText('Pedido #11111111 pronto para entrega').waitFor();
    assert.deepEqual(await page.evaluate(() => window.testVibrations), [250]);
    assert.equal(await page.locator('.delivery-notice').count(), 1);

    async function print(button, times) {
      const [popup] = await Promise.all([page.waitForEvent('popup'), button.click()]);
      await page.waitForFunction(expected => window.testPrints === expected, times);
      assert.equal(popup.url(), 'about:blank');
      assert.equal(await page.locator('.kitchen-ticket').count(), 0);
      const ticket = popup.locator('.kitchen-ticket');
      const rule = await popup.locator('head style[media="print"]').textContent();
      const size = /@page \{ size: 80mm (\d+)mm; margin: 0; \}/.exec(rule);
      assert.ok(size && Number(size[1]) > 5 && Number(size[1]) < 297, '80 mm paper with content-sized length and no header/footer margins');
      await popup.emulateMedia({ media: 'print' });
      assert.equal(await popup.locator('#root').count(), 0);
      assert.equal(await ticket.isVisible(), true);
      const printed = await ticket.innerText();
      for (const text of ['Pedido #11111111', 'Retirada 07', '2 × Lanche selecionado', 'Suco do mesmo pedido', 'Cheddar', 'Cliente A', 'Para levar', 'Observação geral', longNote]) assert.ok(printed.includes(text), text);
      assert.doesNotMatch(printed, /Outra mesa|Item alheio/);
      assert.equal(await ticket.evaluate(node => node.scrollWidth <= node.clientWidth), true);
      await Promise.all([
        popup.waitForEvent('close'),
        popup.evaluate(() => { setTimeout(() => window.dispatchEvent(new Event('afterprint')), 0); }),
      ]);
    }

    const printInOrders = page.locator('article.session-stack').filter({ hasText: 'Pedido #11111111' }).getByRole('button', { name: 'Imprimir' });
    await print(printInOrders, 1);
    await print(printInOrders, 2);
    await page.goto('/staff/production');
    const printInProduction = page.getByRole('region', { name: 'Pedido #11111111' }).getByRole('button', { name: 'Imprimir' });
    await printInProduction.waitFor();
    assert.equal(await printInProduction.count(), 1);
    await print(printInProduction, 1);
  });

  await open(false, async (page, waitForSocket, send) => {
    await send(await waitForSocket(0), ready);
    await page.getByText('Pedido #11111111 pronto para entrega').waitFor();
    assert.match(await page.locator('.delivery-notice').innerText(), /Retirada 07/);
    assert.deepEqual(await page.evaluate(() => window.testVibrations), []);
  });
  console.log('PASS: selected ticket in Orders and Production, reprint, sound deduplication/reconnect/mute, ready notice with and without vibration.');
}
