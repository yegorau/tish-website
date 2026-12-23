import { router } from '@inertiajs/vue3';

function fragmentTarget(hash: string): HTMLElement | null {
  if (!hash) return null;
  try {
    return document.getElementById(decodeURIComponent(hash.slice(1)));
  } catch {
    return null;
  }
}

export function installFragmentLinks() {
  const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined;
  let unresolvedHash = navigation?.type === 'reload' ? window.location.hash : '';
  let restoreFrame = 0;
  let stopListeningForInput: (() => void) | undefined;

  function listenForScrollInput() {
    const input = new AbortController();
    const options = { passive: true, signal: input.signal };
    // Some browsers keep the programmatic scroll running through the first wheel gesture.
    // Cancel the animation, not the input; the browser still handles the gesture normally.
    function onInput() {
      window.scrollTo({ top: window.scrollY, left: window.scrollX, behavior: 'instant' });
      stop();
    }
    function stop() {
      input.abort();
      window.clearTimeout(timeout);
      stopListeningForInput = undefined;
    }
    const timeout = window.setTimeout(stop, 1500);
    stopListeningForInput = stop;
    window.addEventListener('wheel', onInput, options);
    window.addEventListener('touchmove', onInput, options);
    window.addEventListener('scrollend', stop, options);
  }

  function onPopstate(event: PopStateEvent) {
    stopListeningForInput?.();
    // Inertia saves scroll after scrolling settles. A quick Back can leave the new entry unsaved.
    unresolvedHash = event.state && !event.state.documentScrollPosition ? window.location.hash : '';
  }

  const unlisten = router.on('navigate', () => {
    if (!unresolvedHash) return;
    const hash = unresolvedHash;
    unresolvedHash = '';
    cancelAnimationFrame(restoreFrame);
    restoreFrame = requestAnimationFrame(() => {
      if (window.location.hash !== hash) return;
      const target = fragmentTarget(hash);
      const rect = target?.getBoundingClientRect();
      if (rect && (rect.bottom <= 0 || rect.top >= window.innerHeight)) {
        target?.scrollIntoView({ behavior: 'instant', block: 'start' });
      }
    });
  });

  function onClick(event: MouseEvent) {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (!(link instanceof HTMLAnchorElement) || link.hasAttribute('download') || (link.target && link.target !== '_self')) return;

    const { origin, pathname, search, hash } = window.location;
    if (link.origin !== origin || link.pathname !== pathname || link.search !== search) return;
    const target = fragmentTarget(link.hash);
    if (!target) return;

    event.preventDefault();
    if (link.hash !== hash) {
      // A native fragment click also fires popstate in Inertia, which scrolls again.
      // Create the entry once, then let Inertia attach its page and restore it on traversal.
      window.history.pushState(null, '', link.hash);
      router.replace({ url: `${pathname}${search}${link.hash}`, preserveScroll: true, preserveState: true });
    }

    if (target.tabIndex < 0 && !target.hasAttribute('tabindex')) target.tabIndex = -1;
    target.focus({ preventScroll: true });
    const smooth = target.id !== 'content' && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    stopListeningForInput?.();
    target.scrollIntoView({ behavior: smooth ? 'smooth' : 'instant', block: 'start' });
    if (smooth) listenForScrollInput();
  }

  document.addEventListener('click', onClick);
  window.addEventListener('popstate', onPopstate);
  return () => {
    unlisten();
    stopListeningForInput?.();
    cancelAnimationFrame(restoreFrame);
    window.removeEventListener('popstate', onPopstate);
    document.removeEventListener('click', onClick);
  };
}
