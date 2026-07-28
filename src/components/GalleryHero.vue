<script setup>
import { onMounted, ref } from 'vue'
import gsap from 'gsap'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const heroRef = ref(null)

defineProps({
  artworkCount: { type: Number, required: true },
  artistCount: { type: Number, default: 3 },
})

onMounted(() => {
  const tl = gsap.timeline({ defaults: { ease: 'power3.out' } })
  tl.from('.hero-eyebrow', { opacity: 0, y: 12, duration: 0.6 })
    .from('.hero-title-line', { opacity: 0, y: 40, duration: 0.9, stagger: 0.12 }, '-=0.3')
    .from('.hero-sub', { opacity: 0, y: 16, duration: 0.7 }, '-=0.5')
    .from('.hero-meta', { opacity: 0, duration: 0.8 }, '-=0.4')
})
</script>

<template>
  <section ref="heroRef" class="relative px-6 sm:px-10 pt-20 pb-16 sm:pt-28 sm:pb-24 border-b border-paper/10">
    <p class="hero-eyebrow font-body text-xs tracking-[0.3em] uppercase text-brass mb-6">
      {{ t('hero.eyebrow') }}
    </p>
    <h1 class="font-display text-paper leading-[0.95]">
      <span class="hero-title-line block text-5xl sm:text-7xl lg:text-8xl font-medium">{{ t('hero.line1') }}</span>
      <span class="hero-title-line block text-5xl sm:text-7xl lg:text-8xl italic font-normal text-brass">{{ t('hero.line2') }}</span>
    </h1>
    <p class="hero-sub max-w-xl mt-8 text-paper/70 text-base sm:text-lg leading-relaxed">
      {{ t('hero.sub') }}
    </p>
    <div class="hero-meta flex items-center gap-8 mt-10 text-sm text-paper/50">
      <span>{{ t('hero.worksOnView', { count: artworkCount }) }}</span>
      <span class="w-8 h-px bg-paper/20"></span>
      <span>{{ t('hero.livingArtists', { count: artistCount }) }}</span>
    </div>
  </section>
</template>
