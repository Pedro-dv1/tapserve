import { useEffect, useRef, useState } from 'react';
import { ErrorState, Icon } from '../../components/Interface';
import { read, write } from '../billing/api';
import { request } from '../../lib/api';
import { StatusTag } from './StaffUI';
import { nfcCapabilities, nfcError, readTag, writeTag } from './nfc';

export type PlatformPlate = {
  code: string; version: number; url?: string; operational: boolean;
  written_at: string | null; write_source: 'BROWSER' | 'MANUAL' | '';
  checked_at: string | null; verified: boolean; check_mismatch: boolean;
};
type PlateOption = { code: string; version: number; location: string | null };
export const stamp = (value: string | null) => value ? new Date(value).toLocaleString('pt-BR') : '—';
export function plateStatus(plate: PlatformPlate | null) {
  if (!plate) return 'Sem placa';
  if (plate.verified) return 'Leitura verificada';
  if (plate.check_mismatch) return 'Leitura divergente';
  if (plate.write_source === 'MANUAL') return 'Gravação manual declarada';
  if (plate.write_source === 'BROWSER') return 'Gravada pelo navegador · verificação pendente';
  return 'Aguardando gravação';
}

export async function copyPublicLink(url: string, input: HTMLInputElement | null) {
  try { await navigator.clipboard.writeText(url); return 'URL copiada.'; }
  catch { input?.select(); return 'Selecione a URL e copie pelo teclado ou menu do navegador.'; }
}

export default function PlatformNfc({ plate, endpoint, listUrl, allowed, changed }: {
  plate: PlatformPlate | null; endpoint: string; listUrl: string; allowed: boolean;
  changed: (plate: PlatformPlate | null) => void;
}) {
  const [pending, setPending] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [before, setBefore] = useState<string[] | null>(null);
  const [replacing, setReplacing] = useState(false);
  const [linking, setLinking] = useState(false);
  const [search, setSearch] = useState('');
  const [options, setOptions] = useState<PlateOption[]>([]);
  const [selection, setSelection] = useState('');
  const work = useRef<AbortController | null>(null);
  const nfcUrl = useRef<HTMLInputElement>(null);
  const supported = nfcCapabilities(window).supported;
  const tagUrl = plate?.url;

  useEffect(() => () => { work.current?.abort(); }, [plate?.code, plate?.version, tagUrl]);
  useEffect(() => { if (!allowed) work.current?.abort(); }, [allowed]);
  useEffect(() => {
    if (!linking) return;
    const controller = new AbortController();
    void read<{ results: PlateOption[] }>(listUrl + '?search=' + encodeURIComponent(search), controller.signal).then(data => {
      if (!controller.signal.aborted) setOptions(data.results);
    }).catch(cause => { if (!controller.signal.aborted) setError(nfcError(cause)); });
    return () => controller.abort();
  }, [linking, listUrl, search]);

  async function mutate(action: string, code?: string, version?: number, approved?: string) {
    if (pending || work.current) return;
    if (approved && !window.confirm(approved)) return;
    setPending(true); setError(''); setNotice(''); setBefore(null); setReplacing(false);
    try {
      const result = await write<{ plate: PlatformPlate | null }>(endpoint, {
        action, ...(code ? { code, version } : {}), ...(action === 'MANUAL' ? { expected_url: tagUrl } : {}),
      });
      changed(result.plate);
      setLinking(false);
      const messages: Record<string, string> = {
        MANUAL: 'Gravação manual declarada. Faça uma leitura para verificar.',
        REVOKE: 'Plaquinha revogada.', UNLINK: 'Plaquinha desvinculada.',
      };
      setNotice(messages[action] ?? 'Plaquinha vinculada.');
    } catch (cause) { setError(nfcError(cause)); }
    finally { setPending(false); }
  }

  async function useTag(action: 'INSPECT' | 'VERIFY' | 'WRITE' | 'REWRITE') {
    if (!window.NDEFReader || !supported || work.current || pending || !plate || !tagUrl) return;
    const controller = new AbortController();
    work.current = controller;
    setScanning(true); setError(''); setBefore(null);
    setNotice('Aproxime a plaquinha NFC do celular.');
    const timer = window.setTimeout(() => controller.abort(), 30_000);
    let hardwareWritten = false;
    try {
      const reader = new window.NDEFReader();
      const writing = action === 'WRITE' || action === 'REWRITE';
      if (writing) {
        // The hardware call runs during the click and before any server request.
        await writeTag(reader, tagUrl, controller.signal, action === 'REWRITE');
        hardwareWritten = true;
      }
      const result = writing ? null : await readTag(reader, controller.signal);
      if (controller.signal.aborted) return;
      window.clearTimeout(timer);
      if (action === 'INSPECT') {
        setBefore(result?.urls ?? []);
        setNotice('Leitura do conteúdo atual concluída.');
        return;
      }
      if (writing) setNotice('Gravação confirmada pelo navegador. Registrando o resultado…');
      const updated = await request(endpoint, 'POST', {
        action: writing ? 'BROWSER' : 'VERIFY', code: plate.code, version: plate.version,
        expected_url: tagUrl, ...(result ? { read_url: result.singleUrl ?? '' } : {}),
      }, controller.signal) as { plate: PlatformPlate };
      if (controller.signal.aborted) return;
      changed(updated.plate);
      if (result && !updated.plate.verified) setError('O conteúdo lido é diferente da URL prevista. Confira a plaquinha e tente novamente.');
      setNotice(writing ? 'Gravação confirmada pelo navegador. Verifique a URL em uma nova leitura.'
        : updated.plate.verified ? 'Conteúdo verificado. A URL lida corresponde à plaquinha.' : '');
    } catch (cause) {
      setNotice(hardwareWritten ? 'O navegador confirmou a gravação. O registro no servidor ficou pendente. Verifique a plaquinha.' : '');
      setError((action === 'WRITE' && cause instanceof Error && cause.name === 'NotAllowedError')
        ? 'A gravação foi descartada. Confira a permissão NFC. Se a tag já contiver dados, leia a tag e confirme em Regravar NFC.'
        : nfcError(cause));
    } finally {
      window.clearTimeout(timer);
      controller.abort();
      if (work.current === controller) { work.current = null; setScanning(false); }
    }
  }

  const busy = pending || scanning;
  return <section className="management-stack" aria-label="Plaquinha NFC">
    {error && <ErrorState message={error} />}
    {notice && <p className="saas-notice" role="status">{notice}</p>}
    {plate && tagUrl ? <>
      <div className="management-header"><div className="management-list-name"><strong>Plaquinha vinculada</strong><small>{plate.code}</small></div>
        <StatusTag attention={plate.check_mismatch}>{plateStatus(plate)}</StatusTag></div>
      <dl className="saas-metrics management-metrics">
        <div><dt>Última gravação registrada</dt><dd>{stamp(plate.written_at)}</dd></div>
        <div><dt>Última leitura de verificação</dt><dd>{stamp(plate.checked_at)}</dd></div>
      </dl>
      <div className="management-copy">
        <label>URL para gravação<input ref={nfcUrl} readOnly value={tagUrl} onFocus={event => event.currentTarget.select()} /></label>
        <button type="button" className="secondary" onClick={() => { void copyPublicLink(tagUrl, nfcUrl.current).then(setNotice); }}>Copiar URL NFC</button>
      </div>
      {!supported && <p className="management-note" role="status">{window.isSecureContext ? 'Use Chrome no Android com NFC compatível para gravar pelo navegador. Você também pode gravar em um app NFC.' : 'Abra a Platform por HTTPS para gravar pelo navegador ou use um app NFC.'}</p>}
      {supported && allowed && <div className="management-actions">
        <button type="button" className={plate.written_at && !plate.verified ? 'secondary' : ''} disabled={busy} onClick={() => { void useTag('WRITE'); }}><Icon name="scan" size={17} />Gravar NFC</button>
        <button type="button" className={plate.written_at && !plate.verified ? '' : 'secondary'} disabled={busy} onClick={() => { void useTag('VERIFY'); }}>Verificar NFC</button>
      </div>}
      {scanning && <button type="button" className="secondary" onClick={() => { work.current?.abort(); setNotice('Operação NFC cancelada.'); }}>Cancelar operação NFC</button>}
      <details className="management-disclosure" open={!supported}><summary>Gravação manual</summary>
        <ol><li>Copie a URL acima.</li><li>No NFC Tools ou em um app compatível, grave um registro do tipo URL.</li><li>Depois de gravar, registre a operação aqui.</li></ol>
        <button type="button" className="secondary" disabled={busy || !allowed} onClick={() => { void mutate('MANUAL', plate.code, plate.version, 'Você gravou esta URL na plaquinha usando um aplicativo externo?'); }}>Registrar gravação manual</button>
      </details>
      <details className="management-disclosure"><summary>Outras ações da plaquinha</summary>
        <div className="management-actions">
          <a className="management-link" href={tagUrl} target="_blank" rel="noreferrer">Abrir acesso NFC</a>
          {supported && allowed && <>
            <button type="button" className="secondary" disabled={busy} onClick={() => { void useTag('INSPECT'); }}>Ler conteúdo atual</button>
            <button type="button" className="secondary" disabled={busy} aria-expanded={replacing} onClick={() => setReplacing(value => !value)}>Regravar NFC</button>
          </>}
          {plate.operational && <button type="button" className="secondary" disabled={busy} onClick={() => { void mutate('UNLINK', plate.code, plate.version, 'Desvincular a placa do inventário deste ponto? O endereço gravado continua sendo o do ponto.'); }}>Desvincular placa</button>}
          <button type="button" className="ui-danger" disabled={busy} onClick={() => { void mutate('REVOKE', plate.code, plate.version, 'Retirar esta placa do inventário? Para invalidar o endereço compartilhado, gere outro identificador no painel da unidade.'); }}>Revogar placa</button>
        </div>
        {supported && allowed && replacing && <div className="discard-changes">
          <p>Confira a mesa e a URL acima. A regravação substituirá o conteúdo atual da plaquinha.</p>
          <div className="management-actions">
            <button type="button" disabled={busy} onClick={() => { setReplacing(false); void useTag('REWRITE'); }}>Confirmar regravação</button>
            <button type="button" className="secondary" onClick={() => setReplacing(false)}>Voltar</button>
          </div>
        </div>}
        {before && <div className="management-break"><h4>URLs na plaquinha</h4>{before.length ? <ul>{before.map((value, index) => <li key={index}>{value}</li>)}</ul> : <p>Nenhum registro URL legível.</p>}</div>}
      </details>
    </> : <>
      <p className="management-note">{allowed ? 'Nenhuma plaquinha vinculada a este ponto.' : 'Ative o ponto, o link público e o NFC para preparar uma plaquinha.'}</p>
      <div className="management-actions">
        <button type="button" disabled={!allowed || busy} onClick={() => { void mutate('PREPARE'); }}><Icon name="plus" size={16} />Preparar placa</button>
        <button type="button" className="secondary" disabled={!allowed || busy} aria-expanded={linking} onClick={() => setLinking(value => !value)}>Vincular ou reatribuir placa</button>
      </div>
      {linking && <div className="staff-form-grid">
        <label>Buscar placa<input maxLength={100} value={search} onChange={event => { setSelection(''); setOptions([]); setSearch(event.target.value); }} /></label>
        <label>Plaquinha<select value={selection} onChange={event => setSelection(event.target.value)}>
          <option value="">Selecione uma placa</option>{options.map(option => <option key={option.code} value={option.code}>{option.code} · {option.location ?? 'Sem vínculo'}</option>)}
        </select></label>
        <button type="button" disabled={busy || !allowed || !selection} onClick={() => {
          const option = options.find(row => row.code === selection);
          if (option) void mutate('LINK', option.code, option.version, option.location
            ? `Transferir a placa de ${option.location} para este ponto? Os acessos antigos pela plaquinha serão encerrados.` : undefined);
        }}>Confirmar vínculo</button>
      </div>}
    </>}
  </section>;
}
