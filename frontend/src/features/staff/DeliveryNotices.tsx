import { useEffect, useRef, useState } from 'react';
import type { DeliveryNotice, StaffContext } from '../../lib/api';
import { subscribeRealtime } from '../../lib/realtime';

export default function DeliveryNotices({ context }: { context: StaffContext }) {
  const permitted = context.operation_access !== false &&
    ['VIEW_OPERATION', 'VIEW_ALL_TABLES', 'CLAIM_DELIVERY', 'COMPLETE_DELIVERY'].every(code => context.staff.permissions.includes(code));
  const seen = useRef(new Set<string>());
  const [notices, setNotices] = useState<(DeliveryNotice & { eventId: string })[]>([]);
  useEffect(() => {
    if (!permitted) return;
    return subscribeRealtime('staff', () => {}, event => {
      const { event_id: eventId, delivery } = event;
      if (!delivery || !eventId || seen.current.has(eventId)) return;
      seen.current.add(eventId);
      setNotices(current => [...current.slice(-4), { ...delivery, eventId }]);
      if (document.visibilityState === 'visible') navigator.vibrate?.(250);
    });
  }, [permitted]);

  if (!permitted) return null;
  return <div className="delivery-notices" aria-live="polite">{notices.map(notice =>
    <div key={notice.eventId} className="delivery-notice">
      <p><strong>Pedido #{notice.order_id.slice(0, 8)} pronto para entrega</strong> · {notice.point_label}</p>
      <button type="button" className="secondary" onClick={() => setNotices(current => current.filter(value => value.eventId !== notice.eventId))}>Dispensar</button>
    </div>,
  )}</div>;
}
