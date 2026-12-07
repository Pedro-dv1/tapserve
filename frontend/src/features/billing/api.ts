import { request } from '../../lib/api';

export const billingApi = '/api/v1';
export function read<T>(path: string, signal?: AbortSignal) {
  return request(billingApi + path, 'GET', undefined, signal) as Promise<T>;
}
export function write<T = unknown>(path: string, body: object, method: 'POST' | 'PATCH' = 'POST') {
  return request(billingApi + path, method, body) as Promise<T>;
}
export function syncSubscription(signal?: AbortSignal) {
  return request(billingApi + '/billing/subscription/', 'POST', {}, signal, 35_000) as Promise<Billing>;
}
export type GoogleConfig = { available: boolean; can_link: boolean; linked: boolean };
export const money = (cents: number) => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(cents / 100);
export const dateLabel = (value: string | null) => value ? value.slice(0, 10).split('-').reverse().join('/') : '—';

export type Plan = { code: string; name: string; monthly_cents: number; unit_limit: number; table_limit: number; internal: boolean; featured?: boolean; card_cents: number; pix_cents: number };
export type PlanList = { plans: Plan[]; pix_offer: boolean; extra_cents: number; extra_tables: number; max_extra_blocks: number; checkout_available: boolean; grace_days: number; sandbox: boolean; physical_checkout?: boolean; digital_pilot?: boolean };
export type Checkout = { status: string; label: string; url: string | null; retryable: boolean };
export type Subscription = {
  plan: Plan; method: string; method_label: string; status: string; label: string;
  monthly_cents: number; next_due_date: string | null; paid_until: string | null; extra_blocks: number;
  table_limit: number; authorization: string | null; can_cancel: boolean; checkout: Checkout | null;
  commercial?: boolean;
  digital_pilot?: boolean;
};
export type Onboarding = {
  name: string; unit_id?: string; unit_name: string; city: string; state: string; tables: number; mode: string;
  completed_at: string | null; checklist: Record<'branding' | 'catalog' | 'tables' | 'counter' | 'staff' | 'production', boolean>;
};
export type Billing = { subscription: Subscription | null; pix_payment: Payment | null; financial_access: boolean; usage: { units: number; tables: number }; onboarding: Onboarding | null; notice: string | null };
export type Payment = {
  id: number; cents: number; status: string; due_date: string; confirmed_at: string | null; method: string;
  invoice_url: string; receipt_url: string; pix: boolean; instruction_status: string;
};
export type Page<T> = { results: T[]; next: string | null; previous: string | null };

