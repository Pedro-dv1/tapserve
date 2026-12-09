import { useEffect, useState } from 'react';
import ConfirmDialog from '../../components/ConfirmDialog';
import { ErrorState } from '../../components/Interface';
import { record, request } from '../../lib/api';

const path = '/api/v1/admin/service-shift/';
function decode(value: unknown) {
  const row = record(value);
  if (row.id !== null && (typeof row.id !== 'number' || !Number.isSafeInteger(row.id))
    || typeof row.open !== 'boolean' || typeof row.closing_count !== 'number') {
    throw new Error('Não foi possível confirmar o expediente.');
  }
  return { id: row.id, open: row.open, closing: row.closing_count };
}

export default function ServiceShift({ restricted }: { restricted: boolean }) {
  const [shift, setShift] = useState<ReturnType<typeof decode> | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    void request(path, 'GET', undefined, controller.signal).then(decode).then(setShift).catch((cause: unknown) => {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Não foi possível consultar o expediente.');
    });
    return () => controller.abort();
  }, [attempt]);
  async function change(action: 'OPEN' | 'CLOSE') {
    if (!shift || busy) return;
    setBusy(true); setError('');
    try { setShift(decode(await request(path, 'POST', { action, expected_id: shift.id }))); }
    catch (cause: unknown) { setError(cause instanceof Error ? cause.message : 'Não foi possível alterar o expediente.'); }
    finally { setBusy(false); setConfirm(false); }
  }
  return <section className="management-stack">
    <h2>Expediente da unidade</h2>
    {error && <ErrorState message={error} retry={() => { setError(''); setAttempt(value => value + 1); }} />}
    {shift ? <>
      <p role="status">Expediente {shift.open ? 'aberto' : 'encerrado'}. Contas em encerramento: {shift.closing}.</p>
      {shift.open ? <button className="secondary" disabled={busy} onClick={() => setConfirm(true)}>Encerrar expediente</button>
        : <button disabled={busy || restricted} onClick={() => { void change('OPEN'); }}>Abrir expediente</button>}
    </> : !error && <p role="status">Consultando expediente…</p>}
    {confirm && <ConfirmDialog title="Encerrar o expediente?" description="Novos acessos e pedidos param. A equipe pode concluir as contas abertas." label="Encerrar expediente"
      close={() => setConfirm(false)} confirm={async () => { await change('CLOSE'); }} />}
  </section>;
}
