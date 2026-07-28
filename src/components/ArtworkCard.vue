<script setup>
import { ref } from 'vue'
import gsap from 'gsap'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const props = defineProps({
  artwork: { type: Object, required: true },
  index: { type: Number, default: 0 },
})

const emit = defineEmits(['open'])

const cardRef = ref(null)
const frame = ref(null)

function onEnter() {
  gsap.to(frame.value, { scale: 1.04, duration: 0.5, ease: 'power2.out' })
}
function onLeave() {
  gsap.to(frame.value, { scale: 1, duration: 0.5, ease: 'power2.out' })
}
</script>

<template>
  <article
    ref="cardRef"
    class="gallery-card group cursor-pointer"
    @click="emit('open', artwork)"
    @mouseenter="onEnter"
    @mouseleave="onLeave"
  >
    <div class="relative overflow-hidden rounded-sm border border-paper/10 aspect-[4/5] bg-ink/40">
      <img
        ref="frame"
        :src="artwork.image"
        :alt="`${artwork.title} by ${artwork.artist}`"
        class="w-full h-full object-cover"
        loading="lazy"
      />
      <div class="absolute inset-0 bg-gradient-to-t from-ink/80 via-ink/0 to-ink/0 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
      <span class="absolute bottom-4 left-4 text-xs tracking-[0.2em] uppercase text-paper opacity-0 group-hover:opacity-100 transition-opacity duration-500">
        {{ t('gallery.viewPiece') }}
      </span>
    </div>
    <div class="mt-4 flex items-start justify-between gap-3">
      <div>
        <h3 class="font-display text-xl text-paper">{{ artwork.title }}</h3>
        <p class="text-sm text-paper/50">{{ artwork.artist }}, {{ artwork.year }}</p>
      </div>
      <span class="text-xs uppercase tracking-wide text-brass mt-1 whitespace-nowrap">{{ artwork.category }}</span>
    </div>
  </article>
</template>
