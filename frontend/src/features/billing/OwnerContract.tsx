import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ErrorState, Icon, LoadingSkeleton, QuantitySelector } from '../../components/Interface';
import { subscriptionStatusPath } from '../../app/routes';
import { ApiError } from '../../lib/api';
import { money, read, write } from './api';
import type { Billing, Checkout, Plan, PlanList } from './api';
import { Field, OwnerFrame, PrimaryAction } from './OwnerForm';
import { monthlyQuote } from './format';
import { focusField, planRequired, taxInvalid } from './validation';
import { PhysicalCheckout } from './PhysicalOrders';

const methods = [
  { code: 'CARD', name: 'Cartão de crédito', icon: 'creditCard', help: 'Renovação mensal no cartão. Informe os dados no checkout seguro do Asaas.' },
  { code: 'PIX', name: 'Pix mensal', icon: 'scan', help: 'O QR Code e o Pix Copia e Cola aparecem aqui no TapServe após confirmar a contratação.' },
  { code: 'PIX_OFFER', name: 'Pix com autorização opcional', icon: 'scan', help: 'Seu banco pode oferecer débito automático. O débito depende da sua autorização no aplicativo.' },
] as const;
const taxLength = /^(?:\d{11}|\d{14})$/;

function Summary({ plan, plans, method, blocks }: { plan?: Plan | undefined; plans: PlanList; method: string; blocks: number }) {
  if (!plan) return <aside className="saas-summary"><h2>Resumo mensal</h2><p>Selecione um plano para calcular sua mensalidade.</p></aside>;
  const quote = monthlyQuote(plan, method, blocks, plans);
  return <aside className="saas-summary">
    <h2>Resumo mensal</h2><p className="saas-summary-plan">{plan.name}</p>
    <dl>
      <div><dt>Mensalidade do plano</dt><dd>{money(quote.base)}</dd></div>
      {!plan.internal && <div><dt>{quote.quantity} {quote.quantity === 1 ? 'bloco adicional' : 'blocos adicionais'}</dt><dd>{money(quote.extra)}</dd></div>}
      <div><dt>Capacidade contratada</dt><dd>{quote.tableLimit} mesas</dd></div>
    </dl>
    {quote.addedTables > 0 && <p className="saas-hint">{plan.table_limit} incluídas + {quote.addedTables} adicionais</p>}
    <div className="saas-total" aria-live="polite" aria-atomic="true"><span>Total mensal</span><strong>{money(quote.total)}</strong></div>
  </aside>;
}

export default function Contract() {
  const [planList, setPlans] = useState<PlanList | null>(null);
  const [planCode, setPlan] = useState('');
  const [method, setMethod] = useState('PIX');
  const [blocks, setBlocks] = useState(0);
  const [payStep, setPayStep] = useState(false);
  const [onlineOnly, setOnlineOnly] = useState(false);
  const [busy, setBusy] = useState(false);
  const submitting = useRef(false);
  const heading = useRef<HTMLHeadingElement>(null);
  const [error, setError] = useState('');
  const [taxError, setTaxError] = useState('');
  const [methodError, setMethodError] = useState('');
  const [taxId, setTaxId] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [planError, setPlanError] = useState('');

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const value = await read<Billing>('/billing/subscription/', controller.signal);
        if (controller.signal.aborted) return;
        if (value.subscription && (value.subscription.status !== 'PENDING_PAYMENT' || !value.subscription.checkout?.retryable)) {
          window.location.replace(subscriptionStatusPath);
          return;
        }
        setPlans(await read<PlanList>('/billing/plans/', controller.signal));
        setError('');
      } catch (cause) {
        if (controller.signal.aborted) return;
        if (cause instanceof ApiError && cause.status === 401) { window.location.replace('/login'); return; }
        setError(cause instanceof Error ? cause.message : 'Não foi possível consultar a contratação.');
      }
    }
    void load();
    return () => controller.abort();
  }, [attempt]);

  function changeStep(next: boolean) {
    setPayStep(next); setError(''); setTaxError(''); setMethodError('');
    requestAnimationFrame(() => heading.current?.focus());
  }

  async function checkout(event: FormEvent<HTMLFormElement>, plan: Plan, plans: PlanList, digital: boolean) {
    event.preventDefault();
    if (submitting.current || !plans.checkout_available) return;
    const source = event.currentTarget;
    const tax = taxId.replace(/\D/g, '');
    const payment = digital ? 'PIX' : method;
    if (payment !== 'CARD' && !taxLength.test(tax)) {
      setTaxError(tax ? taxInvalid : 'Informe o CPF ou CNPJ para pagar com Pix.');
      focusField(source, 'tax_id');
      return;
    }
    const quote = monthlyQuote(plan, payment, blocks, plans);
    submitting.current = true; setBusy(true); setError(''); setTaxError(''); setMethodError('');
    try {
      const result = await write<Checkout>('/billing/checkouts/', {
        plan: plan.code, method: payment, extra_blocks: quote.quantity,
        ...(payment === 'CARD' ? {} : { tax_id: tax }),
        ...(digital ? { digital: true, accepted: new FormData(source).has('accepted') } : {}),
      });
      window.location.assign(digital ? '/admin' : result.url ?? subscriptionStatusPath);
    } catch (cause) {
      if (cause instanceof ApiError && cause.fields.tax_id) {
        setTaxError(cause.fields.tax_id);
        focusField(source, 'tax_id');
      } else if (cause instanceof ApiError && (cause.fields.plan || cause.fields.extra_blocks)) {
        changeStep(false);
        setPlanError(cause.fields.plan ?? cause.fields.extra_blocks ?? '');
      } else if (cause instanceof ApiError && cause.fields.method) {
        setMethodError(cause.fields.method);
        focusField(source, 'method');
      } else if (cause instanceof ApiError && cause.status === 503) setError('O Asaas não respondeu. Tente novamente em instantes.');
      else setError(cause instanceof Error ? cause.message : 'Não foi possível iniciar a assinatura.');
    } finally { submitting.current = false; setBusy(false); }
  }

  const selected = planList?.plans.find(plan => plan.code === planCode);
  const digital = Boolean(selected && !selected.internal && planList?.digital_pilot && (onlineOnly || !planList.physical_checkout));
  return <OwnerFrame step={payStep ? 3 : 2} wide>
    <h1 ref={heading} tabIndex={-1}>{payStep ? 'Forma de pagamento' : 'Escolha seu plano'}</h1>
    <p>{payStep ? 'Escolha como pagar a mensalidade do TapServe.' : 'A capacidade é compartilhada por todas as unidades da sua empresa.'}</p>
    {error && <ErrorState message={error} {...(!planList ? { retry: () => setAttempt(value => value + 1) } : {})} />}
    {payStep && selected && !selected.internal && planList?.digital_pilot && planList.physical_checkout && <label>
      <input type="checkbox" checked={onlineOnly} disabled={busy} onChange={event => { setOnlineOnly(event.target.checked); setError(''); }} /> Participar do piloto por QR Code
    </label>}
    {!planList ? !error && <LoadingSkeleton variant="staff" /> : planList.plans.length === 0 ? <p role="status">A contratação está temporariamente indisponível.</p> : !payStep ? <form className="saas-contract-form" noValidate onSubmit={event => {
      event.preventDefault();
      if (selected) changeStep(true);
      else { setPlanError(planRequired); focusField(event.currentTarget, 'plan'); }
    }}>
      <fieldset className="saas-plan-options">
        <legend className="sr-only">Planos disponíveis</legend>
        <div className="saas-plan-grid">
          {planList.plans.map(plan => <label key={plan.code} className="saas-plan">
            <span className="saas-plan-top">
              <strong>{plan.name}{plan.featured && <small className="saas-featured">Mais usado</small>}</strong>
              <input type="radio" name="plan" aria-label={plan.name} required aria-invalid={planError ? true : undefined} aria-describedby={planError ? 'plan-error' : undefined} checked={planCode === plan.code} onChange={() => { setPlan(plan.code); setPlanError(''); }} />
            </span>
            <span className="saas-amount"><strong>{money(plan.monthly_cents)}</strong><small>por mês</small></span>
            <span className="saas-plan-description">{plan.internal ? 'Acesso para teste de pagamento no Sandbox.' : plan.code === 'PRO' ? 'Mais capacidade para operações com várias unidades.' : 'Pedidos e atendimento em um só lugar.'}</span>
            <span className="saas-plan-features">
              <span className="saas-benefit"><Icon name="check" size={16} /><span>Até {plan.unit_limit} {plan.unit_limit === 1 ? 'unidade' : 'unidades'}</span></span>
              <span className="saas-benefit"><Icon name="check" size={16} /><span>{plan.table_limit} mesas no total</span></span>
              {!plan.internal && <>
                <span className="saas-benefit"><Icon name="check" size={16} /><span>Cardápio digital com QR Code e NFC</span></span>
                <span className="saas-benefit"><Icon name="check" size={16} /><span>Gestão de pedidos e produção</span></span>
              </>}
            </span>
            <span className="saas-plan-selection" aria-hidden="true">{planCode === plan.code ? 'Selecionado' : 'Selecionar plano'}</span>
          </label>)}
        </div>
        {planError && <p className="saas-field-error" id="plan-error">{planError}</p>}
      </fieldset>
      <div className="saas-plan-details">
        <div className="saas-contract-content">
          {selected && !selected.internal && <section className="saas-extras" aria-label="Blocos adicionais de mesas">
            <div><h2>Mesas extras</h2><p>{planList.extra_tables} mesas por bloco · {money(planList.extra_cents)} por bloco ao mês</p></div>
            <QuantitySelector quantity={blocks} min={0} max={planList.max_extra_blocks} change={value => { setBlocks(value); setPlanError(''); }} disabled={false} name="blocos de mesas" />
          </section>}
          <p className="saas-hint">Renovação mensal. Você pode cancelar na área de assinatura. Cobranças em atraso têm {planList.grace_days} dias de tolerância após o vencimento.</p>
        </div>
        <div className="saas-contract-side"><Summary plan={selected} plans={planList} method={method} blocks={blocks} />
          <PrimaryAction>Escolher forma de pagamento <Icon name="arrow" size={18} /></PrimaryAction>
        </div>
      </div>
    </form> : selected && planList.physical_checkout && !selected.internal && !digital ? <>
      <PhysicalCheckout plan={selected.code} blocks={blocks} monthly={monthlyQuote(selected, 'PIX', blocks, planList).total} limit={selected.unit_limit} />
      <button className="saas-secondary" type="button" onClick={() => changeStep(false)}>Voltar aos planos</button>
    </> : selected && <form className="saas-contract-form" noValidate={!digital} onSubmit={event => { void checkout(event, selected, planList, digital); }} aria-busy={busy}>
      <div className="saas-contract-grid">
        <div className="saas-contract-content">
          {planList.sandbox && <p className="saas-notice">Ambiente de homologação do Asaas.</p>}
          {digital ? <><p>Pix mensal. A primeira mensalidade vence um mês após a ativação da primeira unidade.</p><label>
            <input type="checkbox" name="accepted" required /> Aceito a assinatura e a cobrança mensal nestas condições.
          </label></> : <fieldset className="saas-methods"><legend className="sr-only">Métodos disponíveis</legend>
            {methods.filter(item => item.code !== 'PIX_OFFER' || planList.pix_offer).map(item => <label key={item.code}>
              <span className="saas-method-icon"><Icon name={item.icon} size={22} /></span>
              <span className="saas-method-description"><strong>{item.name}</strong>{item.help}</span>
              <input type="radio" name="method" checked={method === item.code} disabled={busy} aria-invalid={methodError ? true : undefined} aria-describedby={methodError ? 'method-error' : undefined} onChange={() => { setMethod(item.code); setTaxError(''); setMethodError(''); }} />
            </label>)}
            {methodError && <p className="saas-field-error" id="method-error">{methodError}</p>}
          </fieldset>}
          {(digital || method !== 'CARD') && <Field label="CPF ou CNPJ para cobrança" name="tax_id" inputMode="numeric" placeholder="Digite o CPF ou CNPJ" maxLength={18} required error={taxError} disabled={busy} value={taxId} onChange={event => {
            setTaxId(event.target.value);
            if (taxLength.test(event.target.value.replace(/\D/g, ''))) setTaxError('');
          }} />}
        </div>
        <div className="saas-contract-side"><Summary plan={selected} plans={planList} method={digital ? 'PIX' : method} blocks={blocks} />
          {!planList.checkout_available && <p role="status" className="saas-notice">O checkout está indisponível neste ambiente. Você pode revisar o plano e os valores.</p>}
          <PrimaryAction pending={busy} disabled={!planList.checkout_available}>{busy ? 'Preparando…' : 'Confirmar contratação'}<Icon name="arrow" size={18} /></PrimaryAction>
          <button className="saas-secondary" type="button" onClick={() => changeStep(false)} disabled={busy}><Icon name="back" size={16} />Voltar aos planos</button>
        </div>
      </div>
    </form>}
  </OwnerFrame>;
}

