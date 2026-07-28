<script setup>
import { useI18n } from 'vue-i18n'
import ThemeToggle from './ThemeToggle.vue'

const { locale, t } = useI18n()

const locales = [
  { code: 'en', label: 'EN' },
  { code: 'id', label: 'ID' },
]
</script>

<template>
  <header class="flex items-center justify-between px-6 sm:px-10 py-5 border-b border-paper/10">
    <span class="font-display text-xl text-paper">{{ t('header.title') }}</span>

    <div class="flex items-center gap-4">
      <!-- language switcher -->
      <div class="flex items-center gap-1 text-xs font-body">
        <button
          v-for="loc in locales"
          :key="loc.code"
          type="button"
          @click="locale = loc.code"
          class="px-2 py-1 rounded transition-colors duration-200"
          :class="locale === loc.code
            ? 'text-brass font-semibold'
            : 'text-paper/50 hover:text-paper'"
        >
          {{ loc.label }}
        </button>
      </div>

      <ThemeToggle />
    </div>
  </header>
</template>
