export function phoneValue(value: string) {
  const trimmed = value.trim();
  return (trimmed.startsWith('+') ? '+' : '') + trimmed.replace(/[^0-9]/g, '');
}

export function phoneDisplay(value: string) {
  const normalized = phoneValue(value);
  const match = /^(\+55)?(\d{1,11})$/.exec(normalized);
  if (!match) return value.trim();
  const [, prefix, digits = ''] = match;
  const number = digits.slice(2);
  const split = number.startsWith('9') ? 5 : 4;
  return (prefix ? prefix + ' ' : '') + '(' + digits.slice(0, 2) +
    (number ? ') ' + number.slice(0, split) + (number.length > split ? '-' + number.slice(split) : '') : '');
}

export function validPhone(value: string) {
  return /^(?:\+55)?(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|6[1-9]|7[134579]|8[1-9]|9[1-9])(?:[2-5][0-9]{7}|9[0-9]{8})$/.test(phoneValue(value));
}

export function monthlyQuote(plan: {
  card_cents: number; pix_cents: number; table_limit: number; internal: boolean;
}, method: string, blocks: number, limits: { max_extra_blocks: number; extra_cents: number; extra_tables: number }) {
  const quantity = plan.internal ? 0 : Math.min(limits.max_extra_blocks, Math.max(0, blocks));
  const base = method === 'CARD' ? plan.card_cents : plan.pix_cents;
  const extra = quantity * limits.extra_cents;
  const addedTables = quantity * limits.extra_tables;
  return { quantity, base, extra, addedTables, total: base + extra, tableLimit: plan.table_limit + addedTables };
}

