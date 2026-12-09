import { useCallback, useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { subscriptionStatusPath } from '../../app/routes';
import { ApiError, decodeContext } from '../../lib/api';
import { ErrorState, Icon, LoadingSkeleton } from '../../components/Interface';
import MfaChallenge, { decodeChallenge } from '../staff/MfaChallenge';
import type { Challenge } from '../staff/MfaChallenge';
import { read, write } from './api';
import type { Billing, GoogleConfig } from './api';
import { Field, OwnerFrame, PrimaryAction, SelectField, Terms } from './OwnerForm';
import { phoneDisplay, phoneValue } from './format';
import Contract from './OwnerContract';
import GoogleButton from './GoogleButton';
import SubscriptionStatus from './SubscriptionStatus';
import { fieldMessage, focusField } from './validation';
import './saas.css';

export const states = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PE PI PR RJ RN RS RO RR SC SP SE TO'.split(' ');
type Membership = { id: string; company: string; unit: string };
type GoogleProfile = { email: string; name: string };
type OwnerContact = { owner_name: string; phone: string };
const googleMessages: Record<string, string> = {
  error: 'Não foi possível continuar com o Google. Tente novamente.',
  account: 'Este e-mail já tem uma conta. Entre com sua senha e vincule o Google no painel.',
  'email-first': 'Crie sua conta por e-mail e confirme o endereço. Depois você pode vincular o Google no painel.',
  mail: 'Confirme seu e-mail do TapServe para acessar essa conta.',
};
const form = (event: FormEvent<HTMLFormElement>) => Object.fromEntries(new FormData(event.currentTarget).entries());
const activationSteps = ['Sua conta', 'Ativação e estabelecimento'];

async function destination() {
  const context = decodeContext(await read('/staff/me/'));
  if (context.continuation_only) {
    window.location.replace('/admin/operation');
    return;
  }
  if (context.activation_code) {
    window.location.replace('/admin');
    return;
  }
  const billing = await read<Billing>('/billing/subscription/');
  const href = billing.financial_access === true ? '/admin' :
    billing.onboarding && !billing.subscription ? '/contratar' : subscriptionStatusPath;
  window.location.replace(href);
}

export default function OwnerScreen() {
  const path = window.location.pathname.replace(/\/$/, '');
  const [googleReturn] = useState(() => new URLSearchParams(location.search).get('google') ?? '');
  const [pending, setPending] = useState('');
  const submitting = useRef(false);
  const [googleAuthenticating, setGoogleAuthenticating] = useState(false);
  const busy = pending !== '' || googleAuthenticating;
  const [error, setError] = useState('');
  const [fields, setFields] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState('');
  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [contexts, setContexts] = useState<Membership[]>([]);
  const [mode, setMode] = useState('TABLE');
  const [tables, setTables] = useState('');
  const [ownerContact, setOwnerContact] = useState<OwnerContact | null>(null);
  const [contactAttempt, retryContact] = useState(0);
  const [signup, setSignup] = useState<boolean | null>(null);
  const [activationCode, setActivationCode] = useState<boolean | null>(null);
  const [registerDetails, setRegisterDetails] = useState(false);
  const [google, setGoogle] = useState<boolean | null>(null);
  const [googleProfile, setGoogleProfile] = useState<GoogleProfile | null>(null);
  const [googleResolving, setGoogleResolving] = useState(['resume', 'profile'].includes(googleReturn));
  const [passwordRequired, setPasswordRequired] = useState(path === '/redefinir-senha');
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get('token') ?? '');
  const newPassword = path === '/cadastro' || passwordRequired;
  const commercialPath = path === '/contratar' || path === subscriptionStatusPath || path === '/onboarding';

  const finishLogin = useCallback(async () => {
    setChallenge(null);
    const list = await read<Membership[]>('/auth/contexts/');
    if (list.length > 1) setContexts(list);
    else await destination();
  }, []);
  const acceptSession = useCallback(async (value: unknown) => {
    if (value && typeof value === 'object' && 'needs_activation_code' in value) {
      window.location.replace('/cadastro');
      return;
    }
    if (value && typeof value === 'object' && 'needs_verification' in value && value.needs_verification === true) {
      window.location.replace('/verificar-email');
      return;
    }
    if (value && typeof value === 'object' && 'needs_company' in value && value.needs_company === true) {
      window.location.assign('/onboarding');
      return;
    }
    const next = decodeChallenge(value);
    if (next) setChallenge(next);
    else {
      decodeContext(value);
      await finishLogin();
    }
  }, [finishLogin]);

  useEffect(() => {
    if (token || googleReturn) window.history.replaceState(null, '', window.location.pathname);
    const controller = new AbortController();
    if (path === '/cadastro' || commercialPath) {
      void read<{ available: boolean; activation_code?: boolean }>('/auth/register/', controller.signal).then(value => {
        if (controller.signal.aborted) return;
        setSignup(value.available);
        setActivationCode(value.activation_code === true);
        if (commercialPath && value.activation_code) window.location.replace(path === '/onboarding' ? '/cadastro' : '/login');
      }).catch(cause => {
        if (!controller.signal.aborted) { setSignup(false); setError(cause instanceof Error ? cause.message : 'O cadastro está indisponível.'); }
      });
    }
    if (path === '/login' || path === '/cadastro') {
      void read<GoogleConfig>('/auth/google/challenge/', controller.signal).then(value => {
        if (!controller.signal.aborted) setGoogle(value.available === true);
      }).catch(() => { if (!controller.signal.aborted) setGoogle(false); });
    }
    if (googleReturn === 'resume' || googleReturn === 'profile') {
      void read<{ profile?: GoogleProfile }>('/auth/google/resume/', controller.signal).then(async value => {
        if (controller.signal.aborted) return;
        if (value.profile) setGoogleProfile(value.profile);
        else await acceptSession(value);
      }).catch(() => {
        if (!controller.signal.aborted) setError('A sessão com o Google expirou. Tente novamente.');
      }).finally(() => { if (!controller.signal.aborted) setGoogleResolving(false); });
    }
    return () => controller.abort();
  }, [path, token, googleReturn, acceptSession, commercialPath]);

  useEffect(() => {
    if (path !== '/onboarding' || activationCode !== false) return;
    const controller = new AbortController();
    void read<OwnerContact>('/onboarding/company/', controller.signal).then(value => {
      if (!controller.signal.aborted) setOwnerContact(value);
    }).catch(cause => {
      if (controller.signal.aborted) return;
      if (cause instanceof ApiError && [401, 403].includes(cause.status)) { window.location.replace('/login'); return; }
      setError('Não foi possível carregar os dados do responsável.');
    });
    return () => controller.abort();
  }, [path, contactAttempt, activationCode]);

  function validate(source: HTMLFormElement) {
    if (submitting.current || googleAuthenticating) return false;
    const errors: Record<string, string> = {};
    for (const control of source.elements) {
      if (!(control instanceof HTMLInputElement || control instanceof HTMLSelectElement)) continue;
      const message = fieldMessage(control, newPassword);
      if (message) errors[control.name] = message;
    }
    setFields(errors); setError('');
    const first = Object.keys(errors)[0];
    if (first) focusField(source, first);
    return !first;
  }

  function clearField(event: FormEvent<HTMLFormElement>) {
    const control = event.target;
    if (!(control instanceof HTMLInputElement || control instanceof HTMLSelectElement)) return;
    const name = control.name;
    const message = fieldMessage(control, newPassword);
    const confirmation = event.currentTarget.elements.namedItem('confirmation');
    const confirmationMessage = confirmation instanceof HTMLInputElement ? fieldMessage(confirmation, newPassword) : '';
    setFields(current => {
      const next = { ...current };
      if (current[name]) {
        if (message) next[name] = message;
        else delete next[name];
      }
      if (name === 'password' && current.confirmation && !confirmationMessage) delete next.confirmation;
      return next;
    });
  }

  async function action(kind: string, work: () => Promise<void>, source?: HTMLFormElement) {
    if (submitting.current || googleAuthenticating) return;
    submitting.current = true; setPending(kind); setError(''); setNotice(''); setFields({});
    try { await work(); }
    catch (cause) {
      if (cause instanceof ApiError && source) {
        const inline = Object.fromEntries(Object.entries(cause.fields).filter(([key]) => source.elements.namedItem(key)));
        setFields(inline);
        const first = Array.from(source.elements).find(control => (control instanceof HTMLInputElement || control instanceof HTMLSelectElement) && inline[control.name]);
        if (first instanceof HTMLInputElement || first instanceof HTMLSelectElement) {
          if (activationCode && path === '/cadastro' && ['email', 'password', 'confirmation'].includes(first.name)) setRegisterDetails(false);
          focusField(source, first.name);
        }
        const other = Object.entries(cause.fields).filter(([key]) => !inline[key]).map(([, message]) => message);
        if (other.length) { setError(other.join(' ')); return; }
        if (Object.keys(inline).length) return;
      }
      setError(cause instanceof Error ? cause.message : 'Não foi possível concluir.');
    }
    finally { submitting.current = false; setPending(''); }
  }

  async function submit(event: FormEvent<HTMLFormElement>, endpoint: string) {
    event.preventDefault();
    const source = event.currentTarget;
    if (!validate(source)) return;
    const data = form(event);
    if (endpoint === '/onboarding/company/') data.phone = phoneValue(String(data.phone));
    if (endpoint === '/auth/register/' || endpoint === '/auth/google/resume/') {
      data.accepted = String(data.accepted === 'on');
    }
    await action('form', async () => {
      const registeringWithCode = activationCode && ['/auth/register/', '/auth/google/resume/'].includes(endpoint);
      const { activation_code, email, password, confirmation, accepted, ...company } = data;
      const value = await write(endpoint, registeringWithCode ? {
        activation_code: String(activation_code).trim().toUpperCase(),
        ...(endpoint === '/auth/register/' ? { email, password, confirmation } : {}), accepted,
        company: { ...company, phone: phoneValue(String(company.phone)) },
      } : data);
      if (registeringWithCode || ['/auth/login/', '/onboarding/company/', '/auth/google/resume/'].includes(endpoint)) {
        await acceptSession(value);
        return;
      }
      setNotice(endpoint === '/auth/password/recovery/' ? 'Se o e-mail estiver cadastrado, você receberá um link para redefinir a senha.' : 'Se o endereço puder ser confirmado, você receberá um link por e-mail.');
    }, source);
  }

  async function confirm(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const source = event.currentTarget;
    if (!validate(source)) return;
    const data = form(event);
    await action('form', async () => {
      try {
        await write(path === '/redefinir-senha' ? '/auth/password/reset/' : '/auth/verify-email/', { token, ...(passwordRequired ? { password: data.password } : {}) });
        setNotice(path === '/redefinir-senha' ? 'Senha atualizada.' : 'E-mail confirmado.');
      } catch (cause) {
        if (!passwordRequired && cause instanceof ApiError && cause.status === 400 && Boolean(cause.fields.password)) {
          setPasswordRequired(true);
          return;
        }
        throw cause;
      }
    }, source);
  }

  if (commercialPath && activationCode !== false) return <OwnerFrame>{error ? <ErrorState message={error} retry={() => window.location.reload()} /> : <LoadingSkeleton variant="staff" />}</OwnerFrame>;
  if (path === '/contratar') return <Contract />;
  if (path === subscriptionStatusPath) return <SubscriptionStatus />;
  const step = path === '/onboarding' ? 1 : path === '/cadastro' && activationCode === false ? 0 : undefined;
  const feedback = <>{error && <ErrorState message={error} />}{notice && <p role="status" className="saas-notice">{notice}</p>}</>;
  if (googleResolving) return <OwnerFrame step={step}><h1>Validando o acesso</h1><LoadingSkeleton variant="staff" /></OwnerFrame>;
  if (challenge) return <OwnerFrame step={step}>{feedback}<MfaChallenge challenge={challenge} realm="staff" authenticated={() => { void action('mfa', finishLogin); }} cancel={() => {
    setChallenge(null);
    if (path === '/onboarding') window.location.replace('/login');
  }} /></OwnerFrame>;
  if (contexts.length > 1) return <OwnerFrame step={1}>
    <h1>Escolha a unidade</h1><p>Selecione o estabelecimento que você vai administrar agora.</p>{feedback}
    <div className="saas-choice">{contexts.map(context => <button key={context.id} className="saas-secondary" type="button" disabled={busy} onClick={() => {
      void action('context', async () => { await write('/auth/contexts/', { id: context.id }); await destination(); });
    }}><strong>{context.company}</strong><span>{context.unit}</span></button>)}</div>
  </OwnerFrame>;

  const showActivationDetails = Boolean(activationCode && (registerDetails || googleProfile));
  const companyFields = <>
      <fieldset className="saas-field-group" disabled={busy}>
        <legend>Responsável</legend>
        <div className="saas-columns">
          <Field label="Nome completo" name="owner_name" icon="user" placeholder="Ex.: Ana Silva" required maxLength={100} autoComplete="name" error={fields.owner_name} defaultValue={ownerContact?.owner_name ?? googleProfile?.name} />
          <Field label="WhatsApp ou telefone" name="phone" icon="phone" placeholder="(11) 99999-9999" type="tel" inputMode="tel" required maxLength={24} autoComplete="tel" defaultValue={phoneDisplay(ownerContact?.phone ?? "")} error={fields.phone} onBlur={event => {
            event.currentTarget.value = phoneDisplay(event.currentTarget.value);
          }} onInput={event => {
            if ((event.nativeEvent as InputEvent).inputType !== 'deleteContentBackward') event.currentTarget.value = phoneDisplay(event.currentTarget.value);
          }} />
        </div>
      </fieldset>
      <fieldset className="saas-field-group" disabled={busy}>
        <legend>Estabelecimento</legend>
        <div className="saas-columns">
          <Field label="Nome do estabelecimento" name="name" required maxLength={120} autoComplete="organization" placeholder="Ex.: Café do Centro" error={fields.name} />
          <Field label="Nome da primeira unidade" name="unit_name" required maxLength={120} placeholder="Ex.: Unidade Centro" error={fields.unit_name} />
        </div>
        <div className="saas-columns">
          <Field label="Cidade" name="city" required maxLength={100} autoComplete="address-level2" placeholder="Ex.: São Paulo" error={fields.city} />
          <SelectField label="Estado" name="state" required defaultValue="" error={fields.state}><option value="" disabled>Selecione</option>{states.map(state => <option key={state}>{state}</option>)}</SelectField>
        </div>
        <div className="saas-columns"><SelectField label="Como você atende?" name="mode" value={mode} error={fields.mode} onChange={event => {
          setMode(event.target.value);
          if (event.target.value === 'COUNTER') setFields(current => {
            const next = { ...current };
            delete next.tables;
            return next;
          });
        }}>
          <option value="TABLE">Mesas</option><option value="COUNTER">Balcão</option><option value="BOTH">Mesas e balcão</option>
        </SelectField>{!activationCode && (mode === 'COUNTER' ? <input type="hidden" name="tables" value={0} /> : <Field label="Quantidade inicial de mesas" name="tables" type="number" inputMode="numeric" min={1} max={80} placeholder="Ex.: 12" required error={fields.tables} value={tables} onChange={event => setTables(event.target.value)} />)}</div>
      </fieldset>
  </>;

  if (path === '/cadastro') {
    const creatingWithGoogle = Boolean(googleProfile);
    const credentialsFirst = activationCode && !showActivationDetails;
    return <OwnerFrame step={activationCode && signup ? Number(showActivationDetails) : step} stages={activationCode ? activationSteps : undefined} auth>
      <h1>{showActivationDetails ? 'Ative seu estabelecimento' : creatingWithGoogle ? 'Complete seu cadastro' : 'Crie sua conta'}</h1>
      <p>{showActivationDetails ? 'Informe o código de ativação recebido da nossa equipe e os dados do seu estabelecimento.' : creatingWithGoogle ? 'Confirme o aceite para criar sua conta com o Google.' : 'Informe seu e-mail e crie uma senha para começar.'}</p>
      {feedback}
      {googleMessages[googleReturn] && <p className="saas-notice" role="status">{googleMessages[googleReturn]}</p>}
      {signup === null ? <LoadingSkeleton variant="staff" /> : signup && !notice ? <>
        <form noValidate onChange={clearField} onSubmit={event => {
          if (credentialsFirst) {
            event.preventDefault();
            if (validate(event.currentTarget)) {
              setRegisterDetails(true);
              focusField(event.currentTarget, 'activation_code');
            }
          } else void submit(event, creatingWithGoogle ? '/auth/google/resume/' : '/auth/register/');
        }} aria-busy={busy}>
          {creatingWithGoogle && googleProfile && <p className="saas-identity"><Icon name="mail" size={18} /> <strong>{googleProfile.email}</strong></p>}
          {!creatingWithGoogle && <div hidden={showActivationDetails} className="saas-credentials">
            <Field label="E-mail" name="email" icon="mail" placeholder="seuemail@exemplo.com" type="email" required maxLength={254} autoComplete="email" error={fields.email} disabled={busy} />
            <Field label="Senha" name="password" placeholder="Crie uma senha forte" type="password" minLength={12} maxLength={256} required autoComplete="new-password" hint="Use pelo menos 12 caracteres e evite senhas comuns." error={fields.password} disabled={busy} />
            <Field label="Confirme a senha" name="confirmation" type="password" maxLength={256} required autoComplete="new-password" error={fields.confirmation} disabled={busy} />
          </div>}
          <fieldset className="saas-registration-details" hidden={Boolean(credentialsFirst)} disabled={Boolean(credentialsFirst) || busy}>
            {activationCode && <>
              <Field label="Código de ativação" name="activation_code" placeholder="TS-XXXX-XXXX-XXXX-XXXX" required maxLength={22} autoComplete="off" autoCapitalize="characters" spellCheck={false} error={fields.activation_code} />
              {companyFields}
            </>}
            <Terms error={fields.accepted} disabled={Boolean(credentialsFirst) || busy} />
          </fieldset>
          <PrimaryAction pending={pending === 'form'} disabled={busy}>{pending === 'form' ? 'Criando conta…' : credentialsFirst ? 'Continuar' : 'Criar conta'}</PrimaryAction>
          {showActivationDetails && (creatingWithGoogle
            ? <a href="/cadastro">Voltar às opções de cadastro</a>
            : <button type="button" className="saas-secondary" disabled={busy} onClick={event => {
              setRegisterDetails(false); setError('');
              if (event.currentTarget.form) focusField(event.currentTarget.form, 'email');
            }}>Voltar para e-mail e senha</button>)}
        </form>
        {!showActivationDetails && !creatingWithGoogle && <div className="saas-social"><p className="saas-divider">ou</p>
          <GoogleButton available={google} intent="signup" disabled={busy} onAuthenticating={setGoogleAuthenticating} />
        </div>}
      </> : !signup ? <p role="status">O cadastro está temporariamente indisponível.</p> : <a href="/verificar-email">Reenviar confirmação</a>}
      <p className="saas-login-links">Já tem conta? <a href="/login">Entrar</a></p>
    </OwnerFrame>;
  }

  if (path === '/verificar-email' || path === '/redefinir-senha') return <OwnerFrame step={step}>
    <h1>{path === '/redefinir-senha' ? 'Escolha uma nova senha' : 'Confirme seu e-mail'}</h1>{feedback}
    {googleMessages[googleReturn] && <p className="saas-notice" role="status">{googleMessages[googleReturn]}</p>}
    {notice ? <a className="saas-primary" href="/login">Continuar para o login</a> : token ? <form noValidate onChange={clearField} onSubmit={event => { void confirm(event); }}>
      {passwordRequired && <>
        <Field label="Nova senha" name="password" type="password" placeholder="Use pelo menos 12 caracteres" required minLength={12} maxLength={256} autoComplete="new-password" error={fields.password} />
        <Field label="Confirme a senha" name="confirmation" type="password" placeholder="Repita a nova senha" required minLength={12} maxLength={256} autoComplete="new-password" error={fields.confirmation} />
      </>}
      <PrimaryAction pending={pending === 'form'}>{pending ? 'Confirmando…' : 'Confirmar'}</PrimaryAction>
    </form> : path === '/verificar-email' ? <form noValidate onChange={clearField} onSubmit={event => { void submit(event, '/auth/resend-verification/'); }}>
      <Field label="E-mail" type="email" name="email" autoComplete="email" placeholder="seuemail@exemplo.com" required maxLength={254} error={fields.email} />
      <PrimaryAction pending={pending === 'form'}>Reenviar confirmação</PrimaryAction>
    </form> : <p>Abra o link enviado por e-mail ou <a href="/recuperar-senha">solicite um novo</a>.</p>}
  </OwnerFrame>;

  if (path === '/onboarding') return <OwnerFrame step={1}>
    <h1>Seu estabelecimento</h1><p>Informe quem administra o negócio e como funciona a primeira unidade.</p>
    {!ownerContact ? error ? <ErrorState message={error} retry={() => { setError(''); retryContact(value => value + 1); }} /> : <LoadingSkeleton variant="staff" /> : <>{feedback}
    <form noValidate onChange={clearField} onSubmit={event => { void submit(event, '/onboarding/company/'); }} aria-busy={busy}>
      {companyFields}
      <PrimaryAction pending={pending === 'form'}>{pending ? 'Preparando…' : 'Preparar unidade'}</PrimaryAction>
    </form></>}<button className="saas-secondary" type="button" disabled={busy} onClick={() => {
      void action('logout', async () => { await write('/onboarding/logout/', {}); window.location.replace('/login'); });
    }}>Sair</button>
  </OwnerFrame>;

  const recovery = path === '/recuperar-senha';
  return <OwnerFrame auth={!recovery}>
    <h1>{recovery ? 'Recupere seu acesso' : 'Entre no TapServe'}</h1>
    <p>{recovery ? 'Informe o e-mail da sua conta.' : 'Acesse a gestão do seu estabelecimento.'}</p>{feedback}
    {googleMessages[googleReturn] && <p className="saas-notice" role="status">{googleMessages[googleReturn]}</p>}
    <form noValidate onChange={clearField} onSubmit={event => { void submit(event, recovery ? '/auth/password/recovery/' : '/auth/login/'); }} aria-busy={busy}>
      <Field label="E-mail" type="email" name="email" icon="mail" placeholder="seuemail@exemplo.com" required maxLength={254} autoComplete={recovery ? 'email' : 'username'} error={fields.email} disabled={busy} />
      {!recovery && <Field label="Senha" name="password" type="password" placeholder="Digite sua senha" maxLength={256} required autoComplete="current-password" error={fields.password} disabled={busy} />}
      <PrimaryAction pending={pending === 'form'} disabled={busy}>{pending === 'form' ? 'Aguarde…' : recovery ? 'Enviar link' : 'Entrar'}</PrimaryAction>
    </form>
    {!recovery && <div className="saas-social"><p className="saas-divider">ou</p>
      <GoogleButton available={google} intent="login" disabled={busy} onAuthenticating={setGoogleAuthenticating} />
    </div>}
    <nav className="saas-login-links" aria-label="Ajuda com a conta">{recovery ? <a href="/login">Voltar ao login</a> : <>
      <a href="/recuperar-senha">Esqueci minha senha</a><a href="/cadastro">Criar conta</a>
    </>}</nav>
  </OwnerFrame>;
}

