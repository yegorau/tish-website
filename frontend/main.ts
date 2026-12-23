import "./style.css";
import { createApp, h, type DefineComponent } from "vue";
import { createInertiaApp } from "@inertiajs/vue3";
import { reveal } from './directives/reveal';
import { installFragmentLinks } from './navigation/fragment-links';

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
    const app = createApp({ render: () => h(App, props) })
      .use(plugin)
      .directive('reveal', reveal)
      .use(PrimeVue, {
        theme: {
          preset: Aura,
        },
      });

    app.mount(el);
    app.onUnmount(installFragmentLinks());
  },
});
