<script setup lang="ts">
withDefaults(defineProps<{
  variant?: 'primary' | 'outline';
  type?: 'button' | 'submit' | 'reset';
  disabled?: boolean;
}>(), { variant: 'primary', type: 'button' });
</script>

<template>
  <button class="ui-button" :class="`ui-button--${variant}`" :type="type" :disabled="disabled">
    <slot />
  </button>
</template>

<style scoped>
.ui-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 3rem;
  padding: var(--space-2) var(--space-6);
  border: 1px solid transparent;
  border-radius: 2px;
  font-size: 0.875rem;
  font-weight: 500;
  text-align: center;
  cursor: pointer;
}

.ui-button--primary {
  color: var(--ui-on-action);
  background: var(--ui-action);
}

.ui-button--outline {
  color: var(--ui-text);
  border-color: var(--ui-secondary);
}

@media (hover: hover) and (pointer: fine) {
  .ui-button--primary:hover:not(:disabled) { background: var(--ui-action-hover); }
  .ui-button--outline:hover:not(:disabled) { background: var(--ui-hover); }
}

.ui-button:active:not(:disabled) { box-shadow: inset 0 0 0 1px currentColor; }

.ui-button:disabled {
  cursor: not-allowed;
  color: var(--ui-secondary);
  border-color: transparent;
  background: var(--ui-disabled);
}
</style>
