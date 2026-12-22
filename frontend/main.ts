import "./style.css";
import { createApp, h, type DefineComponent } from "vue";
import { createInertiaApp } from "@inertiajs/vue3";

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
    document.documentElement.lang = "ru";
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
  },
});
