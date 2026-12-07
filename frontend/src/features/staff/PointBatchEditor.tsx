import { useRef, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { ErrorState } from '../../components/Interface';
import { ApiError, request } from '../../lib/api';
import { formSaveResult, requestEditorClose } from '../../lib/formChanges';
import { randomUUID } from '../../lib/uuid';
import { Editor } from './StaffUI';

export default function PointBatchEditor({ endpoint, unit, menu, close, created }: {
  endpoint: string; unit: string; menu: ReactNode; close: () => void; created: (message: string) => void;
}) {
  const command = useRef<{ signature: string; key: string } | null>(null);
  const saving = useRef(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [quantity, setQuantity] = useState(10);
  const [start, setStart] = useState(1);
  const [prefix, setPrefix] = useState('Mesa');
  const last = start + quantity - 1;
  const valid = Number.isInteger(quantity) && Number.isInteger(start)
    && quantity > 0 && quantity <= 100 && start > 0 && last <= 999999 && prefix.trim();
  const name = (number: number) => `${prefix.trim()} ${String(number).padStart(2, '0')}`;
  const preview = valid ? Array.from({ length: Math.min(6, quantity) }, (_, index) => name(start + index)) : [];
  if (valid && quantity > 6) preview.push('…', name(last));

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving.current || !valid) return;
    const form = event.currentTarget;
    const data = new FormData(form);
    const payload = {
      quantity, start, prefix: prefix.trim(), qr_enabled: data.has('qr'),
      ...(data.get('menu') ? { menu: data.get('menu') } : {}),
    };
    const signature = JSON.stringify(payload);
    if (command.current?.signature !== signature) command.current = { signature, key: randomUUID() };
    saving.current = true;
    setBusy(true);
    setError('');
    try {
      const result = await request(endpoint, 'POST', { ...payload, idempotency_key: command.current.key }) as { points: unknown[] };
      formSaveResult(form, true);
      created(result.points.length === 1 ? 'Mesa cadastrada.' : `${result.points.length} mesas cadastradas.`);
    } catch (cause) {
      formSaveResult(form, false);
      setError(cause instanceof ApiError && Object.keys(cause.fields).length
        ? Object.values(cause.fields).join(' ')
        : cause instanceof Error ? cause.message : 'Não foi possível cadastrar o lote.');
    } finally {
      saving.current = false;
      setBusy(false);
    }
  }

  return <Editor title="Criar mesas em lote" close={close} busy={busy} className="management-editor">
    <p className="management-note">{unit}</p>
    {error && <ErrorState message={error} />}
    <form className="staff-form-grid" onSubmit={event => { void save(event); }}>
      <fieldset disabled={busy} className="staff-form-grid">
        <label>Quantidade<input type="number" min={1} max={100} required value={quantity || ''} onChange={event => setQuantity(Number(event.target.value))} /></label>
        <label>Prefixo<input value={prefix} onChange={event => setPrefix(event.target.value)} required maxLength={80} /></label>
        <label>Numeração inicial<input type="number" min={1} max={999999} required value={start || ''} onChange={event => setStart(Number(event.target.value))} /></label>
        <div className="management-note management-wide"><strong>Prévia do lote</strong><p>{valid ? preview.join(', ') : 'Informe um prefixo, até 100 mesas e numeração até 999999.'}</p></div>
        {menu}
        <label className="check"><input type="checkbox" name="qr" defaultChecked />Habilitar QR Code</label>
        <div className="management-actions"><button type="submit" disabled={!valid}>{busy ? 'Cadastrando…' : 'Confirmar criação do lote'}</button><button type="button" className="secondary" onClick={requestEditorClose}>Cancelar</button></div>
      </fieldset>
    </form>
  </Editor>;
}
