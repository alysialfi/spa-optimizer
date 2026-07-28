<script setup>
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

defineProps({
  categories: { type: Array, required: true },
  activeCategory: { type: String, required: true },
})

const emit = defineEmits(['select'])

function getCategoryLabel(category) {
  switch (category) {
    case 'Abstract':
      return t('nav.abstract')
    case 'Landscape':
      return t('nav.landscape')
    case 'Portrait':
      return t('nav.portrait')
    default:
      return t('nav.all')
  }
}
</script>

<template>
  <nav class="sticky top-0 z-20 backdrop-blur bg-ink/80 border-b border-paper/10 px-6 sm:px-10 py-4">
    <ul class="flex items-center gap-2 sm:gap-3 overflow-x-auto">
      <li v-for="cat in categories" :key="cat">
        <button
          type="button"
          @click="emit('select', cat)"
          class="px-4 py-1.5 rounded-full text-sm font-body whitespace-nowrap transition-colors duration-300 border"
          :class="cat === activeCategory
            ? 'bg-brass text-ink border-brass'
            : 'border-paper/20 text-paper/60 hover:text-paper hover:border-paper/50'"
        >
          {{ getCategoryLabel(cat) }}
        </button>
      </li>
    </ul>
  </nav>
</template>
