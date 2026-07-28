<script setup>
import { useI18n } from 'vue-i18n'
import { Swiper, SwiperSlide } from 'swiper/vue'
import { Navigation, Pagination, Autoplay, EffectCoverflow } from 'swiper/modules'

import 'swiper/css'
import 'swiper/css/navigation'
import 'swiper/css/pagination'
import 'swiper/css/effect-coverflow'

const { t } = useI18n()

defineProps({
  artworks: { type: Array, required: true },
})

const emit = defineEmits(['open'])

const modules = [Navigation, Pagination, Autoplay, EffectCoverflow]
</script>

<template>
  <section class="py-16 sm:py-24 border-t border-paper/10">
    <p class="px-6 sm:px-10 text-xs tracking-[0.3em] uppercase text-brass mb-3">
      {{ t('carousel.heading') }}
    </p>

    <Swiper
      :modules="modules"
      effect="coverflow"
      :grab-cursor="true"
      :centered-slides="true"
      :slides-per-view="1.2"
      :space-between="24"
      :breakpoints="{
        640:  { slidesPerView: 2.2, spaceBetween: 32 },
        1024: { slidesPerView: 3.2, spaceBetween: 40 },
        1280: { slidesPerView: 3.8, spaceBetween: 48 },
      }"
      :coverflow-effect="{
        rotate: 20,
        stretch: 0,
        depth: 120,
        modifier: 1,
        slideShadows: false,
      }"
      :pagination="{ clickable: true }"
      :navigation="true"
      :autoplay="{ delay: 3500, disableOnInteraction: true }"
      :loop="true"
      class="artwork-swiper"
    >
      <SwiperSlide
        v-for="art in artworks"
        :key="art.id"
        class="cursor-pointer"
        @click="emit('open', art)"
      >
        <div class="relative overflow-hidden rounded-sm border border-paper/10 aspect-[4/5] w-full">
          <img
            :src="art.image"
            :alt="art.title"
            class="w-full h-full object-cover"
            loading="lazy"
          />
        </div>
        <p class="font-display text-lg text-paper mt-3 text-center">{{ art.title }}</p>
        <p class="text-xs text-paper/50 text-center">{{ art.artist }}</p>
      </SwiperSlide>
    </Swiper>
  </section>
</template>

<style>
.artwork-swiper {
  width: 100%;
  padding: 2rem 0 3.5rem !important;
}
.artwork-swiper .swiper-wrapper {
  align-items: center;
}
.artwork-swiper .swiper-button-next,
.artwork-swiper .swiper-button-prev {
  color: var(--color-brass);
}
.artwork-swiper .swiper-pagination-bullet {
  background: var(--color-paper);
  opacity: 0.3;
}
.artwork-swiper .swiper-pagination-bullet-active {
  background: var(--color-brass);
  opacity: 1;
}
</style>