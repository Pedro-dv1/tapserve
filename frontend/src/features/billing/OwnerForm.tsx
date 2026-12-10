import { useId } from 'react';
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from 'react';
import { Icon, SecretInput } from '../../components/Interface';

const contractSteps = ['Sua conta', 'Estabelecimento', 'Plano', 'Pagamento', 'Confirmação'];
const unitChoiceSteps = ['Sua conta', 'Estabelecimento'];

export type OwnerMembership = { id: string; company: string; unit: string };

export function OwnerFrame({ step, stages = contractSteps, wide = false, auth = false, children }: { step?: number | undefined; stages?: string[] | undefined; wide?: boolean; auth?: boolean; children: ReactNode }) {
  return <main className={`saas-shell${wide ? ' saas-shell-wide' : ''}${auth ? ' saas-shell-auth' : ''}`}>
    <aside className="saas-rail">
      <div className="saas-brand-row"><img src="/brand/TapServe_logo_wordmark.svg" width="144" height="48" alt="TapServe" /><a href="/staff/login">Acesso da equipe</a></div>
      {step !== undefined && <nav className="saas-progress" aria-label="Progresso">
        <p className="saas-progress-caption" aria-hidden="true"><strong>{stages[step]}</strong><span>Etapa {step + 1} de {stages.length}</span></p>
        <ol aria-label="Etapas">
          {stages.map((label, i) => <li key={label} aria-current={i === step ? 'step' : undefined} data-stage={i < step ? 'done' : i === step ? 'current' : 'next'}>
            <span className="saas-step-marker" aria-hidden="true">{i < step ? <Icon name="check" size={15} /> : i + 1}</span>
            <span className="saas-step-name">{label}</span>
            {i < step && <span className="sr-only"> · concluída</span>}
          </li>)}
        </ol>
      </nav>}
    </aside>
    <div className="saas-main"><div className="saas-panel">{children}</div></div>
  </main>;
}

export function OwnerUnitChoice({ memberships, busy, select, children }: {
  memberships: OwnerMembership[]; busy: boolean; select: (id: string) => void; children?: ReactNode;
}) {
  return <OwnerFrame step={1} stages={unitChoiceSteps}>
    <h1>Escolha a unidade</h1>
    {children}
    <div className="saas-choice" aria-busy={busy}>
      {memberships.map(membership => <button key={membership.id} className="saas-secondary" type="button" disabled={busy} onClick={() => select(membership.id)}>
        <span className="saas-choice-label"><strong>{membership.unit}</strong><span>{membership.company}</span></span>
        <Icon name="chevron" size={18} />
      </button>)}
    </div>
  </OwnerFrame>;
}

export function Field({ label, hint, error, icon, id, type, ...input }: InputHTMLAttributes<HTMLInputElement> & {
  label: string; hint?: string; error?: string | undefined; icon?: 'user' | 'mail' | 'phone';
}) {
  const generated = useId();
  const key = id ?? generated;
  const describedBy = [hint && key + '-hint', error && key + '-error'].filter(Boolean).join(' ') || undefined;
  const props = { ...input, id: key, 'aria-describedby': describedBy, 'aria-invalid': error ? true : undefined };
  return <div className="saas-field" data-invalid={Boolean(error)}>
    <label htmlFor={key}>{label}</label>
    <div className={icon ? 'saas-control saas-control-icon' : 'saas-control'}>
      {icon && <Icon name={icon} size={18} />}
      {type === 'password' ? <SecretInput {...props} label={input.name === 'confirmation' ? 'confirmação de senha' : label.toLowerCase()} /> : <input {...props} type={type} />}
    </div>
    {hint && <p className="saas-hint" id={key + '-hint'}>{hint}</p>}
    {error && <p className="saas-field-error" id={key + '-error'}>{error}</p>}
  </div>;
}

export function SelectField({ label, error, children, ...props }: SelectHTMLAttributes<HTMLSelectElement> & { label: string; error?: string | undefined }) {
  const id = useId();
  return <div className="saas-field">
    <label htmlFor={id}>{label}</label>
    <select {...props} id={id} aria-invalid={error ? true : undefined} aria-describedby={error ? id + '-error' : undefined}>{children}</select>
    {error && <p className="saas-field-error" id={id + '-error'}>{error}</p>}
  </div>;
}

export function Terms({ error, disabled }: { error?: string | undefined; disabled?: boolean }) {
  const id = useId();
  return <div className="saas-field">
    <label className="saas-consent"><input type="checkbox" name="accepted" required disabled={disabled} aria-invalid={error ? true : undefined} aria-describedby={error ? id : undefined} /><span>
      Aceito os <a href="/termos" target="_blank" rel="noreferrer">Termos de Uso</a> e li a <a href="/privacidade" target="_blank" rel="noreferrer">Política de Privacidade</a>.
    </span></label>
    {error && <p className="saas-field-error" id={id}>{error}</p>}
  </div>;
}

export function PrimaryAction({ pending, children, className = '', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { pending?: boolean }) {
  return <button {...props} className={'saas-primary saas-primary-wide ' + className} disabled={props.disabled || pending} aria-busy={pending}>
    {pending && <span className="saas-spinner" aria-hidden="true" />}{children}
  </button>;
}


