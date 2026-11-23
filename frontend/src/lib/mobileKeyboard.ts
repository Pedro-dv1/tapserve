const textInput = 'textarea, input:not([type="button"],[type="submit"],[type="reset"],[type="checkbox"],[type="radio"],[type="file"],[type="range"],[type="color"],[type="hidden"]), [contenteditable]:not([contenteditable="false"])';

export function keyboardGeometry(layoutHeight: number, restingHeight: number, top: number, height: number) {
  const obscured = Math.max(0, layoutHeight - top - height);
  return { obscured, contracted: Math.max(obscured, restingHeight - height) };
}

export function focusObscured(rect: { top: number; bottom: number }, top: number, bottom: number) {
  return rect.top < top || rect.bottom > bottom;
}

export function watchMobileKeyboard() {
  const viewport = window.visualViewport;
  const touch = window.matchMedia('(any-pointer: coarse)');
  if (!viewport || !touch.matches) return () => {};
  const root = document.documentElement;
  let restingHeight = viewport.height;
  let width = window.innerWidth;
  let frame = 0;
  let reveal = false;

  function clearGeometry() {
    delete root.dataset.mobileKeyboard;
    root.style.removeProperty('--ts-keyboard-top');
    root.style.removeProperty('--ts-keyboard-inset');
    root.style.removeProperty('--ts-keyboard-height');
  }

  function update() {
    frame = 0;
    const active = document.activeElement;
    const control = active instanceof HTMLElement ? active.closest<HTMLElement>(textInput) : null;
    if (window.innerWidth !== width) {
      width = window.innerWidth;
      restingHeight = viewport?.height ?? window.innerHeight;
    }
    if (!viewport || Math.abs(viewport.scale - 1) > .02) {
      clearGeometry();
      reveal = false;
      return;
    }
    if (!control && !root.dataset.mobileKeyboard) restingHeight = Math.max(restingHeight, viewport.height);
    const { obscured, contracted } = keyboardGeometry(window.innerHeight, restingHeight, viewport.offsetTop, viewport.height);
    // A small resize can come from the browser toolbar; geometry below uses the measured viewport.
    if (!control || control.matches(':disabled,[readonly]') || contracted < 100) {
      clearGeometry();
      reveal = false;
      return;
    }

    root.dataset.mobileKeyboard = 'open';
    root.style.setProperty('--ts-keyboard-top', viewport.offsetTop + 'px');
    root.style.setProperty('--ts-keyboard-inset', obscured + 'px');
    root.style.setProperty('--ts-keyboard-height', viewport.height + 'px');

    if (reveal) {
      const modal = control.closest('dialog, [popover]:popover-open');
      const bottom = viewport.offsetTop + viewport.height;
      const actionable = modal ? [] : Array.from(document.querySelectorAll<HTMLElement>('.sticky-action, .cart-bar'));
      const visibleBottom = actionable.reduce((limit, bar) => {
        const rect = bar.getBoundingClientRect();
        return rect.height && rect.bottom >= bottom - 1 ? Math.min(limit, rect.top) : limit;
      }, bottom);
      const rect = control.getBoundingClientRect();
      const described = (control.getAttribute('aria-describedby') ?? '').split(/\s+/).map(id => document.getElementById(id));
      const below = described.reduce((edge, node) => node && !node.hidden ? Math.max(edge, node.getBoundingClientRect().bottom) : edge, rect.bottom);
      if (focusObscured({ top: rect.top, bottom: below }, viewport.offsetTop, visibleBottom)) {
        control.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
      }
    }
    reveal = false;
  }

  function schedule(shouldReveal = true) {
    reveal ||= shouldReveal;
    if (!frame) frame = requestAnimationFrame(update);
  }
  const geometryChanged = () => schedule();
  const viewportMoved = () => schedule(false);
  document.addEventListener('focusin', geometryChanged);
  document.addEventListener('focusout', geometryChanged);
  viewport.addEventListener('resize', geometryChanged);
  viewport.addEventListener('scroll', viewportMoved);
  window.addEventListener('resize', geometryChanged);
  return () => {
    cancelAnimationFrame(frame);
    clearGeometry();
    document.removeEventListener('focusin', geometryChanged);
    document.removeEventListener('focusout', geometryChanged);
    viewport.removeEventListener('resize', geometryChanged);
    viewport.removeEventListener('scroll', viewportMoved);
    window.removeEventListener('resize', geometryChanged);
  };
}

