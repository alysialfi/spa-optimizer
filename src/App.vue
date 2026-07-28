<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'

import SiteHeader      from './components/SiteHeader.vue'
import GalleryHero     from './components/GalleryHero.vue'
import GalleryNav      from './components/GalleryNav.vue'
import ArtworkCarousel from './components/ArtworkCarousel.vue'
import GalleryGrid     from './components/GalleryGrid.vue'
import ArtworkCanvas3D from './components/ArtworkCanvas3D.vue'
import ArtworkModal    from './components/ArtworkModal.vue'
import BuyForm         from './components/BuyForm.vue'
import ArtistTribute   from './components/ArtistTribute.vue'
import SiteFooter      from './components/SiteFooter.vue'

import { artworks, categories } from './data/artworks.js'
import { artists } from './data/artists.js'

const { t } = useI18n()

const activeCategory = ref('All')
const selectedArtwork = ref(null)   // drives ArtworkModal
const buyArtwork     = ref(null)    // drives BuyForm

// artwork shown in the 3D canvas (cycles through featured picks)
const featured3D = computed(() => artworks[0])

const filteredArtworks = computed(() =>
  activeCategory.value === 'All'
    ? artworks
    : artworks.filter(a => a.category === activeCategory.value)
)

const artistCount = computed(() => new Set(artworks.map(a => a.artist)).size)
</script>

<template>
  <div class="min-h-screen font-body">
    <SiteHeader />

    <GalleryHero :artwork-count="artworks.length" :artist-count="artistCount" />

    <GalleryNav
      :categories="categories"
      :active-category="activeCategory"
      @select="activeCategory = $event"
    />

    <!-- Featured Works carousel -->
    <ArtworkCarousel :artworks="artworks" @open="selectedArtwork = $event" />

    <!-- 3D spotlight -->
    <section class="px-6 sm:px-10 py-10 border-t border-paper/10">
      <p class="text-xs tracking-[0.3em] uppercase text-brass mb-6">{{ t('app.spotlight') }}</p>
      <ArtworkCanvas3D :artwork="featured3D" />
    </section>

    <!-- Main grid -->
    <GalleryGrid :artworks="filteredArtworks" @select="selectedArtwork = $event" />

    <!-- Artist tributes -->
    <ArtistTribute
      v-for="artist in artists"
      :key="artist.name"
      :artist="artist"
    />

    <SiteFooter :artist-count="artistCount" />

    <!-- Modals -->
    <ArtworkModal
      :artwork="selectedArtwork"
      @close="selectedArtwork = null"
      @buy="buyArtwork = $event"
    />

    <BuyForm
      :artwork="buyArtwork"
      @close="buyArtwork = null"
    />
  </div>
</template>
