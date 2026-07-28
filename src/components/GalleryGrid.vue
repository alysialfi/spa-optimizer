<script setup>
import { useI18n } from 'vue-i18n'
import ArtworkCard from './ArtworkCard.vue'

const { t } = useI18n()

defineProps({
  artworks: { type: Array, required: true },
})

const emit = defineEmits(['select'])
</script>

<template>
  <section class="px-6 sm:px-10 py-14 sm:py-20">
    <TransitionGroup
      name="grid"
      tag="div"
      class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-14"
    >
      <ArtworkCard
        v-for="(art, i) in artworks"
        :key="art.id"
        :artwork="art"
        :index="i"
        @open="emit('select', $event)"
      />
    </TransitionGroup>

    <p v-if="artworks.length === 0" class="text-paper/50 text-center py-20">
      {{ t('gallery.empty') }}
    </p>
  </section>
</template>

<style scoped>
.grid-enter-active,
.grid-leave-active {
  transition: all 0.4s ease;
}
.grid-enter-from {
  opacity: 0;
  transform: translateY(16px);
}
.grid-leave-to {
  opacity: 0;
}
</style>
