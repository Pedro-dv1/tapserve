import { useCallback, useEffect, useRef, useState } from 'react';
import { subscribeRealtime } from '../../lib/realtime';

export default function NewOrderSound({ storageKey }: { storageKey: string }) {
  const audio = useRef<AudioContext | null>(null);
  const [wantsSound, setWantsSound] = useState(() => {
    try { return window.localStorage.getItem(storageKey) === 'on'; }
    catch { return false; }
  });
  const [enabled, setEnabled] = useState(false);
  const [error, setError] = useState('');
  const nextTone = useRef(0);
  const seen = useRef(new Set<string>());

  useEffect(() => {
    const unsubscribe = subscribeRealtime('staff', () => {}, event => {
      if (event.kind !== 'ORDER_CREATED' || !event.event_id || seen.current.has(event.event_id)) return;
      seen.current.add(event.event_id);
      const context = audio.current;
      if (context?.state !== 'running') return;
      const start = Math.max(context.currentTime, nextTone.current);
      const second = start + 0.16;
      const end = start + 0.35;
      const tone = context.createOscillator();
      const gain = context.createGain();
      tone.type = 'triangle';
      tone.frequency.setValueAtTime(784, start);
      tone.frequency.setValueAtTime(1047, second);
      gain.gain.setValueAtTime(0, start);
      gain.gain.linearRampToValueAtTime(0.36, start + 0.015);
      gain.gain.linearRampToValueAtTime(0.32, start + 0.09);
      gain.gain.linearRampToValueAtTime(0, start + 0.125);
      gain.gain.setValueAtTime(0, second);
      gain.gain.linearRampToValueAtTime(0.42, second + 0.015);
      gain.gain.linearRampToValueAtTime(0.38, second + 0.11);
      gain.gain.linearRampToValueAtTime(0, end);
      tone.connect(gain);
      gain.connect(context.destination);
      tone.onended = () => { tone.disconnect(); gain.disconnect(); };
      tone.start(start);
      tone.stop(end);
      nextTone.current = end + 0.08;
    });
    return () => {
      unsubscribe();
      const context = audio.current;
      audio.current = null;
      if (context && context.state !== 'closed') void context.close();
    };
  }, []);

  const resumeAudio = useCallback(async () => {
    let context = audio.current;
    try {
      if (!context || context.state === 'closed') {
        context = new AudioContext();
        audio.current = context;
        nextTone.current = 0;
      }
      const current = context;
      current.onstatechange = () => {
        if (audio.current === current) setEnabled(current.state === 'running');
      };
      if (current.state !== 'running') await current.resume();
      if (audio.current === current) {
        setEnabled(current.state === 'running');
        setError('');
      }
    } catch {
      if (!context || audio.current === context) {
        setEnabled(false);
        setError('O navegador não conseguiu ativar o som.');
      }
    }
  }, []);

  useEffect(() => {
    if (!wantsSound || typeof AudioContext !== 'function') return;
    const unlock = () => {
      if (audio.current?.state !== 'running') void resumeAudio();
    };
    unlock();
    window.addEventListener('click', unlock, true);
    window.addEventListener('keydown', unlock, true);
    return () => {
      window.removeEventListener('click', unlock, true);
      window.removeEventListener('keydown', unlock, true);
    };
  }, [resumeAudio, wantsSound]);

  function toggle() {
    const next = !wantsSound;
    setWantsSound(next);
    setError('');
    try {
      if (next) window.localStorage.setItem(storageKey, 'on');
      else window.localStorage.removeItem(storageKey);
    } catch { /* The sound control also works when storage is unavailable. */ }
    if (next) {
      void resumeAudio();
      return;
    }
    const context = audio.current;
    audio.current = null;
    setEnabled(false);
    if (context && context.state !== 'closed') void context.close();
  }

  if (typeof AudioContext !== 'function') return <p>Som indisponível neste navegador.</p>;
  return <div>
    <button type="button" className="secondary" onClick={toggle}>{wantsSound ? 'Silenciar som' : 'Ativar som'}</button>
    {error ? <p className="error" role="status">{error}</p> : wantsSound && !enabled &&
      <p className="muted" role="status">O som será liberado na próxima interação com a página.</p>}
  </div>;
}
