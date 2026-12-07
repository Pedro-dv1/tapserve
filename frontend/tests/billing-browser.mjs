import assert from 'node:assert/strict';
import { chromium } from 'playwright';

const origin = process.env.TAPSERVE_BILLING_TEST_ORIGIN ?? 'http://127.0.0.1:5188';
assert.match(origin, /^http:\/\/127\.0\.0\.1:\d+$/);
const cdp = process.env.TAPSERVE_TEST_BROWSER_CDP;
if (cdp) assert.match(cdp, /^http:\/\/127\.0\.0\.1:\d+$/);
const browser = cdp ? await chromium.connectOverCDP(cdp) : await chromium.launch({
  headless: true,
  ...(process.env.TAPSERVE_TEST_BROWSER ? { executablePath: process.env.TAPSERVE_TEST_BROWSER } : {}),
});
try {
  let confirmed = false;
  let chargeVisible = false;
  let syncAttempts = 0;
  let checkoutAttempts = 0;
  let checkoutAvailable = false;
  let pixCheckoutOpen = false;
  let qrState = 'error';
  let overdue = false;
  let choosingPlan = false;
  let googleAvailable = false;
  let googleUnavailable = false;
  let googleAttempts = 0;
  let confirmedGoogle = false;
  let consultationFails = false;
  const staffContext = () => ({
    staff: { id: 'owner', name: 'Ana Silva', login_code: 'owner', role: 'OWNER', active: true, permissions: ['MANAGE_MENU'] },
    auth_strength: 'password', company_name: 'Café', unit_id: 'cafe', unit_name: 'Centro', financial_access: confirmed,
  });
  const payment = () => ({
    id: 42, cents: 15990, method: 'Pix manual', due_date: '2026-11-17',
    status: confirmed ? 'RECEIVED' : overdue ? 'OVERDUE' : 'PENDING',
    pix: !confirmed, invoice_url: '', receipt_url: '',
  });
  const payload = 'PIX-COPIA-E-COLA-COMPLETO-DA-FIXTURE-SINTETICA';
  const context = await browser.newContext({ permissions: ['clipboard-read', 'clipboard-write'] });
  await context.route('https://accounts.google.com/gsi/client**', route => {
    if (googleUnavailable) return route.abort();
    return route.fulfill({ contentType: 'application/javascript', body: `
      window.google = { accounts: { id: {
        initialize(options) { this.options = options; },
        renderButton(container, options) {
          if (options.text !== 'continue_with') throw new Error('Expected the Google continue text.');
          const button = document.createElement('button');
          button.type = 'button';
          button.textContent = 'Continuar com Google';
          button.style.width = options.width + 'px';
          button.style.height = '40px';
          button.style.minHeight = '40px';
          button.style.paddingBlock = '0';
          button.onclick = () => {
            if (window.testGoogleCredential) this.options.callback({ credential: window.testGoogleCredential });
          };
          container.append(button);
        }
      } } };
    ` });
  });
  await context.route('**/api/v1/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith('/csrf/')) {
      await route.fulfill({ json: { csrf_token: 'fixture-csrf' } });
      return;
    }
    if (path.endsWith('/auth/google/challenge/') && route.request().method() === 'GET') {
      await route.fulfill({ json: { available: googleAvailable, can_link: false, linked: false } });
      return;
    }
    if (path.endsWith('/auth/google/challenge/')) {
      await route.fulfill({ json: { client_id: 'test.apps.googleusercontent.com', nonce: 'fixture-nonce' } });
      return;
    }
    if (path.endsWith('/auth/google/credential/')) {
      googleAttempts++;
      assert.deepEqual(route.request().postDataJSON(), { nonce: 'fixture-nonce', credential: 'fixture-google-credential' });
      assert.equal(route.request().headers()['x-csrftoken'], 'fixture-csrf');
      await route.fulfill({ json: { next: '/cadastro?google=profile' } });
      return;
    }
    if (path.endsWith('/auth/google/resume/')) {
      if (route.request().method() === 'POST') {
        assert.deepEqual(route.request().postDataJSON(), { accepted: 'true' });
        confirmedGoogle = true;
        return route.fulfill({ json: { needs_company: true } });
      }
      await route.fulfill({ json: { profile: { email: 'titular@example.test', name: 'Ana Silva' } } });
      return;
    }
    if (path.endsWith('/auth/register/')) {
      if (route.request().method() === 'POST') {
        assert.deepEqual(Object.keys(route.request().postDataJSON()).sort(), ['accepted', 'confirmation', 'email', 'password']);
        return route.fulfill({ status: 202, body: '' });
      }
      await route.fulfill({ json: { available: true } });
      return;
    }
    if (path.endsWith('/onboarding/company/')) {
      if (route.request().method() === 'POST') {
        const data = route.request().postDataJSON();
        assert.equal(data.owner_name, 'Ana Editada');
        assert.equal(data.phone, '11999999999');
        assert.equal(data.tables, '2');
        choosingPlan = true;
        return route.fulfill({ json: staffContext() });
      }
      return route.fulfill({ json: { owner_name: confirmedGoogle ? 'Ana Silva' : '', phone: '' } });
    }
    if (path.endsWith('/staff/me/')) {
      if (consultationFails) return route.fulfill({ status: 503, json: {} });
      return route.fulfill({ json: staffContext() });
    }
    if (path.endsWith('/auth/login/')) return route.fulfill({ json: staffContext() });
    if (path.endsWith('/auth/contexts/')) return route.fulfill({ json: [{ id: 'owner', company: 'Café', unit: 'Centro' }] });
    if (path.endsWith('/billing/plans/')) {
      await route.fulfill({ json: {
        checkout_available: checkoutAvailable, pix_offer: true, sandbox: true, grace_days: 7,
        extra_tables: 20, extra_cents: 5990, max_extra_blocks: 1,
        plans: [
          { code: 'ESSENTIAL', name: 'Essencial', monthly_cents: 15990, card_cents: 15990, pix_cents: 15990, unit_limit: 5, table_limit: 50 },
          { code: 'PRO', name: 'Pro', monthly_cents: 22990, card_cents: 22990, pix_cents: 22990, unit_limit: 10, table_limit: 80 },
        ],
      } });
      return;
    }
    if (path.endsWith('/billing/checkouts/')) {
      checkoutAttempts++;
      assert.deepEqual(route.request().postDataJSON(), { plan: 'ESSENTIAL', method: 'PIX', extra_blocks: 0, tax_id: '12345678901' });
      choosingPlan = false;
      pixCheckoutOpen = true;
      return route.fulfill({ status: 201, json: { status: 'OPEN', url: null, retryable: false } });
    }
    if (path.endsWith('/billing/subscription/')) {
      if (route.request().method() === 'POST') {
        assert.deepEqual(route.request().postDataJSON(), {});
        assert.equal(route.request().headers()['x-csrftoken'], 'fixture-csrf');
        syncAttempts++;
        if (syncAttempts === 1) return route.fulfill({ status: 503, json: {} });
        chargeVisible = true;
        confirmed = syncAttempts === 3;
      }
      await route.fulfill({ json: {
        financial_access: confirmed,
        pix_payment: chargeVisible && !confirmed ? payment() : null,
        onboarding: { name: 'Café', unit_name: 'Centro', city: 'São Paulo', state: 'SP', tables: 1, mode: 'TABLE', checklist: {} },
        usage: { units: 1, tables: 1 },
        subscription: choosingPlan ? null : {
          plan: { name: 'Essencial', unit_limit: 5 }, monthly_cents: 15990, method: 'PIX', method_label: 'Pix mensal',
          label: confirmed ? 'Ativa' : 'Aguardando pagamento',
          status: confirmed ? 'ACTIVE' : 'PENDING_PAYMENT', checkout: { status: pixCheckoutOpen ? 'OPEN' : 'CREATING', retryable: false },
        },
      } });
      return;
    }
    if (path.endsWith('/billing/payments/')) {
      await route.fulfill({ json: { results: chargeVisible ? [payment()] : [], next: null, previous: null } });
      return;
    }
    if (path.endsWith('/billing/payments/42/pix/')) {
      if (qrState === 'error') return route.fulfill({ status: 503, json: {} });
      await route.fulfill({ json: {
        payload, expirationDate: new Date(Date.now() + (qrState === 'expired' ? -3600000 : 3600000)).toISOString(),
        encodedImage: 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8+x8AAwMCAO+aSNsAAAAASUVORK5CYII=',
      } });
      return;
    }
    await route.fulfill({ status: 404, json: {} });
  });
  const page = await context.newPage();
  async function aligned(primary, google) {
    const first = await primary.boundingBox();
    const second = await google.boundingBox();
    for (const key of ['x', 'width', 'height']) assert.ok(Math.abs(first[key] - second[key]) <= 1, key);
    assert.ok(first.y < second.y);
  }
  for (const width of [320, 360, 375, 390, 430, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: width < 431 ? 640 : 900 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.goto(origin + '/cadastro');
    await page.getByRole('heading', { name: 'Crie sua conta' }).waitFor();
    await page.getByRole('button', { name: 'Criar conta' }).waitFor();
    await page.getByText('Acesso com Google indisponível neste ambiente.').waitFor();
    assert.equal(await page.getByRole('button', { name: 'Continuar com Google' }).isDisabled(), true);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
    assert.equal(await page.locator('.saas-panel').evaluate(node => getComputedStyle(node).animationName), 'none');
    assert.equal(await page.locator('input[type=password]').count(), 2);
    assert.equal(await page.locator('input[name=confirmation]').count(), 1);
    assert.equal(await page.locator('.saas-progress [aria-current=step]').count(), 1);
    assert.equal(await page.locator('.saas-progress [aria-current=step]').evaluate(node => getComputedStyle(node).outlineStyle), 'none');
    assert.equal(await page.getByLabel('Nome completo').count(), 0);
    assert.equal(await page.getByLabel('WhatsApp ou telefone').count(), 0);
    await aligned(page.getByRole('button', { name: 'Criar conta' }), page.getByRole('button', { name: 'Continuar com Google' }));
    const checkbox = await page.getByRole('checkbox').boundingBox();
    const copy = await page.locator('.saas-consent > span').boundingBox();
    assert.ok(Math.abs(checkbox.y + checkbox.height / 2 - copy.y - copy.height / 2) <= 1);
  }
  await page.getByRole('button', { name: 'Criar conta' }).click();
  await page.getByText('Informe seu e-mail.', { exact: true }).waitFor();
  await page.getByText('Você precisa aceitar os Termos de Uso para continuar.').waitFor();
  assert.equal(await page.getByLabel('E-mail', { exact: true }).evaluate(node => node === document.activeElement), true);
  await page.getByLabel('E-mail', { exact: true }).fill('invalido');
  await page.getByText('Digite um e-mail válido.').waitFor();
  await page.getByLabel('E-mail', { exact: true }).fill('ana@example.test');
  await page.getByText('Digite um e-mail válido.').waitFor({ state: 'detached' });
  await page.getByLabel('Senha', { exact: true }).fill('Senha-ficticia-2026');
  await page.getByLabel('Confirme a senha').fill('Senha-ficticia-2026');
  const [termsTab] = await Promise.all([
    page.waitForEvent('popup'),
    page.getByRole('link', { name: 'Termos de Uso' }).click(),
  ]);
  await termsTab.close();
  await page.bringToFront();
  assert.equal(await page.getByRole('checkbox').isChecked(), false);
  await page.locator('.saas-consent > span').click({ position: { x: 3, y: 7 } });
  assert.equal(await page.getByRole('checkbox').isChecked(), true);
  await page.getByRole('button', { name: 'Criar conta' }).click();
  await page.getByText('Se o endereço puder ser confirmado', { exact: false }).waitFor();
  await page.goto(origin + '/login');
  await page.getByRole('heading', { name: 'Entre no TapServe' }).waitFor();
  await page.getByText('Acesso com Google indisponível neste ambiente.').waitFor();
  assert.equal(await page.getByRole('button', { name: 'Continuar com Google' }).isDisabled(), true);
  const loginLinks = page.getByRole('navigation', { name: 'Ajuda com a conta' }).getByRole('link');
  assert.deepEqual(await loginLinks.allTextContents(), ['Esqueci minha senha', 'Criar conta']);
  assert.equal(await page.locator('input[name=password]').getAttribute('autocomplete'), 'current-password');
  await aligned(page.getByRole('button', { name: 'Entrar', exact: true }), page.getByRole('button', { name: 'Continuar com Google' }));
  choosingPlan = true;
  await page.setViewportSize({ width: 320, height: 600 });
  await page.goto(origin + '/contratar');
  await page.getByRole('button', { name: 'Escolher forma de pagamento' }).click();
  await page.getByText('Selecione um plano para continuar.').waitFor();
  await page.getByRole('radio', { name: 'Pro', exact: true }).check();
  assert.match(await page.locator('.saas-total').innerText(), /229,90/);
  for (const width of [320, 375, 680, 899, 900, 1119, 1120, 1280, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    const layout = await page.locator('.saas-contract-form').evaluate(form => {
      const rect = element => element.getBoundingClientRect();
      const within = (outer, inner) => inner.left >= outer.left - 1 && inner.right <= outer.right + 1
        && inner.top >= outer.top - 1 && inner.bottom <= outer.bottom + 1;
      const cards = Array.from(form.querySelectorAll('.saas-plan'));
      const [first, second] = cards.map(rect);
      const summary = rect(form.querySelector('.saas-summary'));
      const action = rect(form.querySelector('.saas-primary'));
      const rows = ['.saas-plan-top', '.saas-amount', '.saas-plan-description', '.saas-plan-features', '.saas-plan-selection'];
      return {
        overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
        containsCardContent: cards.every(card => rows.every(row => {
          const content = card.querySelector(row);
          const range = document.createRange();
          range.selectNodeContents(content);
          return within(rect(card), rect(content)) && [...range.getClientRects()].every(box => within(rect(card), box));
        })),
        summaryBelowCards: summary.top >= Math.max(first.bottom, second.bottom),
        alignedAction: Math.abs(action.left - summary.left) <= 1 && Math.abs(action.width - summary.width) <= 1,
        fillsPanel: Math.abs(rect(form).width - rect(form.closest('.saas-panel')).width) <= 1,
        sideBySide: second.left > first.left && Math.abs(first.top - second.top) <= 1,
        alignedCards: Math.abs(first.bottom - second.bottom) <= 1
          && rows.every(row => Math.abs(rect(cards[0].querySelector(row)).top - rect(cards[1].querySelector(row)).top) <= 1),
        roomForTwoColumns: form.clientWidth >= 36 * parseFloat(getComputedStyle(document.documentElement).fontSize),
      };
    });
    assert.equal(layout.overflow, false, `overflow at ${width}px`);
    assert.equal(layout.containsCardContent, true, `content outside the cards at ${width}px`);
    assert.equal(layout.summaryBelowCards, true, `summary beside the cards at ${width}px`);
    assert.equal(layout.alignedAction, true, `summary and action misaligned at ${width}px`);
    assert.equal(layout.fillsPanel, true, `global form width clipped the layout at ${width}px`);
    if (width >= 1120) assert.equal(layout.sideBySide, true, `desktop plans should be side by side at ${width}px`);
    assert.equal(layout.sideBySide, layout.roomForTwoColumns, `wrong number of columns at ${width}px`);
    if (layout.sideBySide) assert.equal(layout.alignedCards, true, `card content misaligned at ${width}px`);
  }
  await page.setViewportSize({ width: 320, height: 600 });
  await page.getByRole('radio', { name: /Essencial/ }).check();
  const minus = page.getByRole('button', { name: 'Diminuir blocos de mesas' });
  const plus = page.getByRole('button', { name: 'Aumentar blocos de mesas' });
  assert.equal(await minus.isDisabled(), true);
  await plus.focus();
  await page.keyboard.press('Enter');
  await page.getByText('70 mesas', { exact: true }).waitFor();
  assert.equal(await plus.isDisabled(), true);
  assert.match(await page.locator('.saas-total').innerText(), /219,80/);
  await page.getByRole('button', { name: 'Escolher forma de pagamento' }).click();
  await page.getByRole('heading', { name: 'Forma de pagamento' }).waitFor();
  await page.getByRole('button', { name: 'Voltar aos planos' }).click();
  assert.equal(await page.getByRole('radio', { name: 'Essencial' }).isChecked(), true);
  await minus.click();
  await page.getByText('50 mesas', { exact: true }).waitFor();
  await plus.click();
  await page.getByRole('button', { name: 'Escolher forma de pagamento' }).click();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
  await page.getByRole('radio', { name: /Pix com autoriza/ }).check();
  await page.getByText('O checkout está indisponível neste ambiente.', { exact: false }).waitFor();
  assert.equal(await page.getByRole('button', { name: 'Confirmar contratação' }).isDisabled(), true);
  await page.getByRole('radio', { name: /Cartão de crédito/ }).check();
  assert.equal(await page.locator('input[name=tax_id]').count(), 0);
  choosingPlan = false;
  await page.goto(origin + '/admin');
  await page.waitForURL('**/assinatura/status');
  await page.reload();
  await page.getByRole('heading', { name: 'Aguardando pagamento' }).waitFor();
  await page.goto(origin + '/admin/menu/');
  await page.waitForURL('**/assinatura/status');
  await page.goto(origin + '/login');
  await page.getByLabel('E-mail', { exact: true }).fill('ana@example.test');
  await page.getByLabel('Senha', { exact: true }).fill('Senha-ficticia-2026');
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();
  await page.waitForURL('**/assinatura/status');
  assert.equal(await page.getByRole('link', { name: 'Abrir painel' }).count(), 0);
  consultationFails = true;
  await page.goto(origin + '/admin');
  await page.getByRole('alert').waitFor();
  assert.ok(page.url().endsWith('/admin'));
  assert.equal(await page.getByRole('heading', { name: 'Visão geral' }).count(), 0);
  consultationFails = false;
  choosingPlan = true;
  checkoutAvailable = true;
  await page.goto(origin + '/contratar');
  await page.getByRole('radio', { name: 'Essencial' }).check();
  await page.getByRole('button', { name: 'Escolher forma de pagamento' }).click();
  await page.getByLabel('CPF ou CNPJ para cobrança').fill('12345678901');
  await page.getByRole('button', { name: 'Confirmar contratação' }).click();
  await page.waitForURL('**/assinatura/status');
  await page.getByText('Não foi possível recuperar a cobrança Pix no Asaas.', { exact: false }).waitFor();
  const syncButton = page.getByRole('button', { name: 'Atualizar situação' });
  assert.equal(syncAttempts, 1);
  assert.equal(await page.getByRole('link', { name: 'Abrir painel' }).count(), 0);
  await syncButton.click();
  assert.equal(await page.getByRole('heading', { name: 'Pagamento confirmado' }).count(), 0);
  await page.getByText('Situação atualizada.').waitFor();
  await page.getByText('Não foi possível carregar o Pix do Asaas.', { exact: false }).waitFor();
  const refreshQr = page.getByRole('button', { name: 'Atualizar QR Code' });
  qrState = 'expired';
  await refreshQr.click();
  await page.getByText('O QR Code expirou.', { exact: false }).waitFor();
  assert.equal(await page.getByRole('button', { name: 'Copiar código' }).count(), 0);
  qrState = 'valid';
  await refreshQr.click();
  assert.equal(await page.getByLabel('Pix Copia e Cola').inputValue(), payload);
  await page.getByText('QR Code válido até', { exact: false }).waitFor();
  await page.getByRole('button', { name: 'Copiar código' }).click();
  await page.getByText('Código Pix copiado.').waitFor();
  assert.equal(await page.evaluate(() => navigator.clipboard.readText()), payload);
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), true, `Pix overflow at ${width}px`);
  }
  overdue = true;
  await page.reload();
  await page.getByRole('heading', { name: 'Pagamento em atraso' }).waitFor();
  assert.equal(await page.getByLabel('Pix Copia e Cola').inputValue(), payload);
  assert.equal(checkoutAttempts, 1);
  assert.equal(syncAttempts, 2);
  await syncButton.click();
  await page.getByRole('heading', { name: 'Pagamento confirmado' }).waitFor();
  await page.getByText('Recebido', { exact: true }).waitFor();
  assert.equal(syncAttempts, 3);
  assert.equal(await page.getByLabel('Pix Copia e Cola').count(), 0);
  assert.equal(await page.getByRole('link', { name: 'Abrir painel' }).getAttribute('href'), '/admin');
  await page.getByRole('link', { name: 'Abrir painel' }).click();
  await page.getByRole('heading', { name: 'Visão geral' }).waitFor();
  assert.equal(await page.getByRole('link', { name: 'Faturamento', exact: true }).count(), 0);
  await page.goto(origin + '/admin/faturamento');
  await page.waitForURL('**/assinatura/status');
  await page.goto(origin + '/contratacao/sucesso');
  await page.waitForURL('**/assinatura/status');
  googleAvailable = true;
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 640 });
    await page.goto(origin + '/cadastro');
    const googleButton = page.getByRole('button', { name: 'Continuar com Google' });
    await googleButton.click();
    await aligned(page.getByRole('button', { name: 'Criar conta' }), googleButton);
    assert.equal(await googleButton.isEnabled(), true);
    assert.equal(googleAttempts, 0);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
  }
  await page.goto(origin + '/login');
  await page.evaluate(() => { window.testGoogleCredential = 'fixture-google-credential'; });
  await page.getByRole('button', { name: 'Continuar com Google' }).click();
  await page.getByRole('heading', { name: 'Complete seu cadastro' }).waitFor();
  assert.equal(await page.getByLabel('Nome completo').count(), 0);
  assert.equal(await page.getByLabel('Senha', { exact: true }).count(), 0);
  assert.equal(googleAttempts, 1);
  assert.equal(await page.evaluate(() => Object.values(sessionStorage).concat(Object.values(localStorage)).includes('fixture-google-credential')), false);
  confirmed = false;
  await page.getByRole('checkbox').check();
  await page.getByRole('button', { name: 'Criar conta' }).click();
  await page.getByRole('heading', { name: 'Seu estabelecimento' }).waitFor();
  assert.equal(await page.getByLabel('Nome completo').inputValue(), 'Ana Silva');
  await page.getByLabel('Nome completo').fill('Ana Editada');
  const phone = page.getByLabel('WhatsApp ou telefone');
  await phone.fill('20999999999');
  await page.getByRole('button', { name: 'Preparar unidade' }).click();
  await page.getByText('Digite um telefone brasileiro válido com DDD.').waitFor();
  await phone.fill('11999999999');
  assert.equal(await phone.inputValue(), '(11) 99999-9999');
  await page.getByLabel('Nome do estabelecimento').fill('Café');
  await page.getByLabel('Nome da primeira unidade').fill('Centro');
  await page.getByLabel('Cidade').fill('Curitiba');
  await page.getByLabel('Estado').selectOption('PR');
  await page.getByLabel('Quantidade inicial de mesas').fill('2');
  await page.getByLabel('Como você atende?').selectOption('COUNTER');
  await page.getByLabel('Como você atende?').selectOption('BOTH');
  assert.equal(await page.getByLabel('Quantidade inicial de mesas').inputValue(), '2');
  await page.getByRole('button', { name: 'Preparar unidade' }).click();
  await page.waitForURL('**/contratar');
  googleUnavailable = true;
  await page.goto(origin + '/login');
  await page.getByRole('alert').filter({ hasText: 'Não foi possível carregar o Google' }).waitFor();
  assert.equal(await page.getByLabel('E-mail', { exact: true }).isEnabled(), true);
  googleUnavailable = false;
  await page.getByRole('button', { name: 'Tentar novamente' }).click();
  await page.getByRole('button', { name: 'Continuar com Google' }).waitFor();
  console.log('PASS: signup, login links, keyboard navigation, reduced motion, plan selection, Pix and pending/confirmed UI.');
} finally {
  await browser.close();
}

