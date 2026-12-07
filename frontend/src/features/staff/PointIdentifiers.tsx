import { randomUUID } from '../../lib/uuid';
import ConfirmDialog from '../../components/ConfirmDialog';
import { formSaveResult } from '../../lib/formChanges';
import Toast from '../../components/Toast';
import { useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, decodePoint, request } from '../../lib/api';
import type { Point } from '../../lib/api';
import NfcConfigurator from './NfcConfigurator';

export default function PointIdentifiers({ point, url, changed, permissions = [] }: { point: Point; url: string; changed: (point: Point) => void; permissions?: string[] }) {
  const [rotation, setRotation] = useState<Record<string, unknown> | null>(null);
  const [revoking, setRevoking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const mutation = useRef(false);
  const editorForm = useRef<HTMLFormElement | null>(null);
  async function configure(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (mutation.current) return;
    editorForm.current = event.currentTarget; const form = new FormData(event.currentTarget);
    const submitter = (event.nativeEvent as SubmitEvent).submitter;
    const action = submitter instanceof HTMLButtonElement ? submitter.value : 'ASSOCIATE';
    const body = { idempotency_key: randomUUID(), revoke_devices: form.get('revoke_devices') === 'on', action, reason: form.get('reason') ?? '', expected_version: point.token_version, confirmed: action === 'ROTATE', ...(action === 'ASSOCIATE' ? { url: form.get('url') } : {}) };
    if (action === 'ROTATE') { setRotation(body); return; }
    await apply(body);
  }
  async function apply(body: Record<string, unknown>) {
    if (mutation.current) return;
    const action = body.action;

    mutation.current = true; setBusy(true); setError(''); setMessage('');
    try { const result = decodePoint(await request(`/api/v1/admin/service-points/${point.id}/identifier/`, 'POST', body)); if (editorForm.current) { editorForm.current.reset(); formSaveResult(editorForm.current, true); } changed(result); setRotation(null); setMessage(action === 'ROTATE' ? 'Novo identificador gerado. Substitua os QR e regrave ou substitua as tags antigas.' : 'QR existente conferido e associado a este ponto.'); }
    catch (cause: unknown) { if (editorForm.current) formSaveResult(editorForm.current, false); setError(cause instanceof ApiError ? cause.fields.url ?? cause.message : cause instanceof Error ? cause.message : 'Não foi possível configurar o identificador.'); }
    finally { mutation.current = false; setBusy(false); }
  }
  async function copy() {
    try { await navigator.clipboard.writeText(url); setMessage('Link copiado.'); setError(''); }
    catch { setError('Não foi possível copiar automaticamente. Selecione e copie o link acima.'); }
  }
  const local = ['127.0.0.1', 'localhost', '[::1]'].includes(new URL(url).hostname);
  return <section className="management-stack point-identifiers" aria-label={`QR Code e NFC de ${point.name}`}>
    <p className="management-note" role="status">{point.access_enabled && point.active ? 'Link público ativo' : 'Identificador indisponível para novos acessos'}</p>
    {local && <p className="management-note" role="status">Link de desenvolvimento. Configure a origem pública HTTPS antes de imprimir ou distribuir.</p>}
    <div className="management-copy">
      <label>Link público de acesso<input readOnly value={url} onFocus={event => event.currentTarget.select()} /></label>
      <button className="secondary" type="button" onClick={() => { void copy(); }}>Copiar link</button>
    </div>
    {point.qr_enabled ? <div className="management-qr">
      <img className="point-qr-preview" src={`/api/v1/admin/service-points/${point.id}/qr/?v=${point.token_version}`} alt={`QR Code para ${point.name}`} />
      <div className="management-stack"><strong>QR Code do ponto</strong><div className="management-actions">
        <a className="management-link" href={`/api/v1/admin/service-points/${point.id}/qr/`} download>Baixar QR Code (SVG)</a>
        <a className="management-link" href={url} target="_blank" rel="noreferrer">Abrir acesso</a>
      </div></div>
    </div> : <div className="management-actions"><a className="management-link" href={url} target="_blank" rel="noreferrer">Abrir acesso</a></div>}
    <NfcConfigurator key={url} url={url} point={point} canProvision={permissions.includes('PROVISION_NFC')} allowLock={permissions.includes('LOCK_NFC_TAG')} enabled={point.active && point.access_enabled && point.nfc_enabled} />
    <details className="management-disclosure">
      <summary>Gerenciar identificador e dispositivos</summary>
      <form className="staff-form-grid" onSubmit={event => { void configure(event); }}>
        <p className="management-note management-wide">Para associar um QR existente, cole o link atual deste ponto.</p>
        <label>Link do QR existente<input name="url" type="url" maxLength={500} disabled={busy} /></label>
        <label>Motivo<input name="reason" maxLength={300} disabled={busy} /></label>
        <label className="check management-wide"><input type="checkbox" name="revoke_devices" disabled={busy} />Revogar dispositivos ao gerar um novo identificador</label>
        <div className="management-actions"><button className="secondary" type="submit" value="ASSOCIATE" disabled={busy}>Associar QR existente</button>
          <button className="ui-danger" type="submit" value="ROTATE" disabled={busy || !permissions.includes('ROTATE_SERVICE_POINT_TOKEN')}>Gerar novo identificador</button></div>
      </form>
      <button type="button" className="ui-danger" disabled={busy} onClick={() => setRevoking(true)}>Revogar todos os dispositivos</button>
    </details>
    {rotation && <div className="discard-changes" role="alert">
      <p>Ao gerar outro identificador, substitua o QR Code e regrave as tags. {rotation.revoke_devices ? 'Todos os dispositivos precisarão de nova aprovação.' : 'Os dispositivos autorizados continuarão no atendimento.'}</p>
      <div className="management-actions">
        <button type="button" className="secondary" disabled={busy} onClick={() => { setRotation(null); if (editorForm.current) formSaveResult(editorForm.current, false); }}>Voltar</button>
        <button type="button" className="ui-danger" disabled={busy} onClick={() => { void apply(rotation); }}>Confirmar regeneração</button>
      </div>
    </div>}
    {error && <p className="error" role="alert">{error}</p>}
    {revoking && <ConfirmDialog title="Revogar todos os acessos" description="Todos os dispositivos desta mesa precisarão de uma nova aprovação da equipe." label="Revogar acessos" close={() => setRevoking(false)}
      confirm={async reason => { await request(`/api/v1/admin/service-points/${point.id}/revoke-devices/`, 'POST', { reason }); setMessage('Acessos revogados.'); }} />}
    <Toast message={message} clear={setMessage} />
  </section>;
}
