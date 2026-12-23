import "./style.css";
import { createApp, h, type DefineComponent } from "vue";
import { createInertiaApp, router } from "@inertiajs/vue3";

import PrimeVue from 'primevue/config';
import Aura from '@primeuix/themes/aura';

const pages = import.meta.glob<DefineComponent>('./pages/**/*.vue', { import: 'default' });

createInertiaApp({
  resolve: async (name) => {
    const loadPage = pages[`./pages/${name}.vue`];
    if (!loadPage) throw new Error(`Inertia page not found: ${name}`);
    return loadPage();
  },
  setup({ el, App, props, plugin }) {

    // Let Inertia replace the fallback title from the Django template.
    document.head.querySelector("title")?.setAttribute("inertia", "");
    createApp({ render: () => h(App, props) })
      .use(plugin)
      .use(PrimeVue, {
        theme: {
          preset: Aura,
        },
      })
      .mount(el);

    const fragment = window.location.hash.slice(1);
    if (fragment && performance.getEntriesByType('navigation').some(
      (entry) => (entry as PerformanceNavigationTiming).type === 'reload',
    )) {
      // Inertia restores saved scroll on reload instead of resolving the fragment.
      const stop = router.on('navigate', () => {
        stop();
        requestAnimationFrame(() => {
          const target = document.getElementById(fragment);
          const rect = target?.getBoundingClientRect();
          if (rect && (rect.bottom <= 0 || rect.top >= window.innerHeight)) target?.scrollIntoView();
        });
      });
    }
  },
});
