<script setup lang="ts">
import { useForm } from '@inertiajs/vue3';
import { nextTick, ref } from 'vue';
import UiButton from '../ui/ui-button.vue';
import UiContainer from '../ui/ui-container.vue';
import UiText from '../ui/ui-text.vue';
import type { CabinCardData } from '../../types/cabins';
import { cmsHeading, cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

const props = defineProps<{
  cabins: Pick<CabinCardData, 'slug' | 'name'>[];
  action: string;
  content?: PageContentBlock;
  initialCabin: string;
  csrfToken: string;
}>();

const form = useForm({
  name: '',
  phone: '',
  cabin: props.initialCabin,
  guests: '' as string | number,
  check_in: '',
  check_out: '',
  comment: '',
  consent: false,
});
const formElement = ref<HTMLFormElement | null>(null);
const received = ref(false);
const requestFailed = ref(false);

const contactFields = [
  { name: 'name', label: 'Имя', type: 'text', autocomplete: 'name', maxlength: 120 },
  { name: 'phone', label: 'Телефон', type: 'tel', autocomplete: 'tel', maxlength: 40 },
] as const;
const dateFields = [
  { name: 'check_in', label: 'Дата заезда' },
  { name: 'check_out', label: 'Дата выезда' },
] as const;

type Field = keyof ReturnType<typeof form.data>;

function fieldAttrs(field: Field) {
  return {
    id: `booking-${field}`,
    name: field,
    'aria-invalid': form.errors[field] ? true as const : undefined,
    'aria-describedby': form.errors[field] ? `booking-${field}-error` : undefined,
  };
}

function submit() {
  if (form.processing) return;
  received.value = false;
  requestFailed.value = false;
  let answered = false;

  form.transform((data) => ({ ...data, consent: data.consent ? '1' : '' })).post(props.action, {
    forceFormData: true,
    headers: { 'X-CSRFToken': props.csrfToken },
    preserveState: true,
    preserveScroll: true,
    onSuccess: (page) => {
      answered = page.props.booking_received === true;
      if (!answered) return;
      form.reset();
      form.cabin = '';
      received.value = true;
    },
    onError: async () => {
      answered = true;
      await nextTick();
      formElement.value?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
    },
    onFinish: () => {
      requestFailed.value = !answered;
    },
  });
}
</script>

<template>
  <section id="booking" class="booking" data-tone="dark" aria-labelledby="booking-title">
    <UiContainer class="booking__layout">
      <header v-reveal>
        <UiText variant="label" tone="secondary" class="booking__label">{{ cmsText(content?.eyebrow, '09 / НАЧАЛО ОТДЫХА') }}</UiText>
        <UiText id="booking-title" as="h2" variant="display" class="booking__title">{{ cmsHeading(content, 'Время, которое принадлежит вам.') }}</UiText>
        <UiText tone="secondary" class="booking__intro">{{ cmsText(content?.body) || cmsText(content?.subtitle, 'Выберите подходящий домик и оставьте заявку. Мы поможем организовать отдых, в котором не нужно никуда торопиться.') }}</UiText>
      </header>

      <form ref="formElement" v-reveal class="booking__form" aria-label="Заявка на проживание" @submit.prevent="submit">
        <fieldset class="booking__fields" :disabled="form.processing">
          <legend class="sr-only">Данные для заявки</legend>
          <div v-for="field in contactFields" :key="field.name" class="booking__field">
            <label :for="`booking-${field.name}`">{{ field.label }} *</label>
            <input v-bind="fieldAttrs(field.name)" v-model="form[field.name]" :type="field.type" :autocomplete="field.autocomplete" :maxlength="field.maxlength" required />
            <p v-if="form.errors[field.name]" :id="`booking-${field.name}-error`" class="booking__error">{{ form.errors[field.name] }}</p>
          </div>

          <div class="booking__field">
            <label for="booking-cabin">Домик</label>
            <select v-bind="fieldAttrs('cabin')" v-model="form.cabin">
              <option value="">Без предпочтений</option>
              <option v-for="cabin in cabins" :key="cabin.slug" :value="cabin.slug">{{ cabin.name }}</option>
            </select>
            <p v-if="form.errors.cabin" id="booking-cabin-error" class="booking__error">{{ form.errors.cabin }}</p>
          </div>
          <div class="booking__field">
            <label for="booking-guests">Количество гостей *</label>
            <input v-bind="fieldAttrs('guests')" v-model="form.guests" type="number" inputmode="numeric" min="1" max="32767" step="1" required />
            <p v-if="form.errors.guests" id="booking-guests-error" class="booking__error">{{ form.errors.guests }}</p>
          </div>

          <div v-for="field in dateFields" :key="field.name" class="booking__field">
            <label :for="`booking-${field.name}`">{{ field.label }}</label>
            <input v-bind="fieldAttrs(field.name)" v-model="form[field.name]" type="date" />
            <p v-if="form.errors[field.name]" :id="`booking-${field.name}-error`" class="booking__error">{{ form.errors[field.name] }}</p>
          </div>

          <div class="booking__field booking__field--wide">
            <label for="booking-comment">Комментарий</label>
            <textarea v-bind="fieldAttrs('comment')" v-model="form.comment" rows="2" maxlength="2000"></textarea>
            <p v-if="form.errors.comment" id="booking-comment-error" class="booking__error">{{ form.errors.comment }}</p>
          </div>

          <div class="booking__field booking__field--wide">
            <label class="booking__consent" for="booking-consent">
              <input v-bind="fieldAttrs('consent')" v-model="form.consent" type="checkbox" required />
              <span>Согласен на обработку моих персональных данных для ответа на заявку *</span>
            </label>
            <p v-if="form.errors.consent" id="booking-consent-error" class="booking__error">{{ form.errors.consent }}</p>
          </div>
        </fieldset>

        <div class="booking__actions">
          <UiButton type="submit" :disabled="form.processing">{{ form.processing ? 'Отправляем…' : cmsText(content?.cta_label, 'Оставить заявку') }}</UiButton>
          <UiText variant="label" tone="secondary">Заявка не подтверждает бронирование.</UiText>
        </div>
        <div role="status" aria-atomic="true">
          <p v-if="received" class="booking__result">Заявка получена. Мы свяжемся с вами по указанному телефону.</p>
          <p v-else-if="requestFailed" class="booking__result booking__error">Не удалось подтвердить получение заявки. Проверьте соединение. Если сессия истекла, обновите страницу.</p>
        </div>
      </form>
    </UiContainer>
  </section>
</template>

<style scoped>
.booking { padding-block: var(--section-space); border-block-end: 1px solid var(--ui-line); }
.booking__layout { display: grid; align-items: start; gap: var(--space-12); }
.booking__label { margin-block-end: var(--space-4); }
.booking__title { max-inline-size: 14ch; overflow-wrap: anywhere; }
.booking__intro { max-inline-size: 44ch; margin-block-start: var(--space-6); }
.booking__form { min-inline-size: 0; }

.booking__fields {
  display: grid;
  min-inline-size: 0;
  gap: var(--space-4) var(--space-6);
  padding-block-start: var(--space-4);
  border-block-start: 1px solid var(--ui-line);
}

.booking__field { display: grid; align-content: start; gap: var(--space-2); min-inline-size: 0; }
.booking__field--wide { grid-column: 1 / -1; }
.booking__field label { font-size: .875rem; }

.booking__field :is(input:not([type='checkbox']), select, textarea) {
  inline-size: 100%;
  min-inline-size: 0;
  min-block-size: 3rem;
  padding: var(--space-2) var(--space-3);
  border: 1px solid color-mix(in srgb, var(--color-light) 48%, var(--color-dark));
  border-radius: 2px;
  background: var(--color-dark);
  font-size: 1rem;
}

.booking__field :is(select, input[type='date']) { appearance: auto; }
.booking__field textarea { resize: vertical; }
.booking__field [aria-invalid='true'] { border-style: dashed; border-color: var(--color-light); }
.booking__error { font-size: .875rem; font-weight: 500; }

.booking__consent {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-block-size: 2.75rem;
  cursor: pointer;
}

.booking__consent input { appearance: auto; flex: none; inline-size: 1.25rem; block-size: 1.25rem; }
.booking__actions { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-3) var(--space-6); margin-block-start: var(--space-6); }
.booking__result { margin-block-start: var(--space-4); padding-block-start: var(--space-3); border-block-start: 1px solid var(--ui-line); }

@media (min-width: 36rem) {
  .booking__fields { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (min-width: 69rem) {
  .booking__layout { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: var(--space-16); }
  .booking__title { --type-display: clamp(4rem, 5.75vw, 6rem); }
}
</style>
