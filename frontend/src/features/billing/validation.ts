import { phoneValue, validPhone } from './format';

export const termsRequired = 'Você precisa aceitar os Termos de Uso para continuar.';
export const planRequired = 'Selecione um plano para continuar.';
export const taxInvalid = 'Digite um CPF ou CNPJ válido.';

const required: Record<string, string> = {
  name: 'Informe o nome do estabelecimento.',
  owner_name: 'Informe seu nome.',
  phone: 'Informe seu telefone.',
  email: 'Informe seu e-mail.',
  activation_code: 'Informe seu código de ativação.',
  password: 'Informe sua senha.',
  confirmation: 'Confirme sua senha.',
  accepted: termsRequired,
  unit_name: 'Informe o nome da primeira unidade.',
  city: 'Informe a cidade.',
  state: 'Selecione o estado.',
  mode: 'Selecione a forma de atendimento.',
  tables: 'Informe a quantidade inicial de mesas.',
};

export function fieldMessage(control: HTMLInputElement | HTMLSelectElement, newPassword: boolean) {
  const { name, value, validity } = control;
  if (control.disabled || !control.willValidate) return '';
  if (validity.badInput) return 'Informe um número inteiro de mesas.';
  if (validity.valueMissing || (control.required && name !== 'password' && !value.trim())) {
    return name === 'password' && newPassword ? 'Crie uma senha para continuar.' : (required[name] ?? '');
  }
  if (name === 'email' && validity.typeMismatch) return 'Digite um e-mail válido.';
  if (name === 'phone' && !validPhone(value)) return phoneValue(value) ? 'Digite um telefone brasileiro válido com DDD.' : required.phone ?? '';
  if (name === 'tables' && (validity.rangeUnderflow || validity.rangeOverflow || validity.stepMismatch)) return 'Informe um número inteiro de 1 a 80 mesas.';
  if (name === 'password' && newPassword && value.length < 12) return 'Use pelo menos 12 caracteres.';
  if (name === 'confirmation' && value !== new FormData(control.form ?? undefined).get('password')) return 'As senhas precisam ser iguais.';
  return '';
}

export function focusField(form: HTMLFormElement, name: string) {
  requestAnimationFrame(() => {
    const control = form.elements.namedItem(name);
    (control instanceof HTMLElement ? control : form.querySelector<HTMLElement>(`[name="${name}"]`))?.focus();
  });
}
