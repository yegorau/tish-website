import type { ObjectDirective } from 'vue';

const state = 'data-reveal-state';
const observed = new Map<HTMLElement, () => void>();
let observer: IntersectionObserver | undefined;

function animate(element: HTMLElement) {
  if (element.matches(':focus-within') || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  function finish(event: Event) {
    if (event.target !== element && event.type !== 'focusin') return;
    element.removeAttribute(state);
    element.removeEventListener('focusin', finish);
    element.removeEventListener('animationend', finish);
    element.removeEventListener('animationcancel', finish);
  }

  element.addEventListener('focusin', finish);
  element.addEventListener('animationend', finish);
  element.addEventListener('animationcancel', finish);
  element.setAttribute(state, 'entering');
}

function getObserver() {
  return observer ??= new IntersectionObserver((entries) => {
    for (const entry of entries) {
      const element = entry.target as HTMLElement;
      const stop = observed.get(element);
      if (!stop) continue;

      if (entry.isIntersecting || entry.boundingClientRect.top < (entry.rootBounds?.bottom ?? window.innerHeight)) {
        const shouldAnimate = entry.isIntersecting && element.getAttribute(state) === 'pending';
        stop();
        if (shouldAnimate) animate(element);
      } else {
        // Keep initially visible content and content above a deep link visible.
        // Only hide below-the-fold blocks once the observer has reported successfully.
        element.setAttribute(state, 'pending');
      }
    }
  });
}

export const reveal: ObjectDirective<HTMLElement, number | undefined, 'fade'> = {
  mounted(element, { value, modifiers }) {
    if (typeof IntersectionObserver !== 'function' || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const current = getObserver();
    current.observe(element);

    if (value) element.style.setProperty('--reveal-delay', `${value}ms`);
    if (modifiers.fade) element.setAttribute('data-reveal-fade', '');

    const showOnFocus = () => observed.get(element)?.();
    element.addEventListener('focusin', showOnFocus);
    observed.set(element, () => {
      current.unobserve(element);
      element.removeAttribute(state);
      element.removeEventListener('focusin', showOnFocus);
      observed.delete(element);
      if (observed.size === 0) {
        current.disconnect();
        observer = undefined;
      }
    });
  },
  beforeUnmount(element) {
    observed.get(element)?.();
  },
};
