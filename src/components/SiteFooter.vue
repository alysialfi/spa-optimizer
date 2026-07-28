<script setup>
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

defineProps({
  artistCount: { type: Number, default: 3 },
})
</script>

<template>
  <footer class="px-6 sm:px-10 py-12 border-t border-paper/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
    <div>
      <p class="font-display text-2xl text-paper">{{ t('footer.title') }}</p>
      <p class="text-paper/40 text-sm mt-1">{{ t('footer.tagline', { count: artistCount }) }}</p>
    </div>
    <p class="text-paper/30 text-xs">{{ t('footer.builtWith') }}</p>
  </footer>
</template>
