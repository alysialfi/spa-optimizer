<script setup>
import { ref, onMounted } from 'vue'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

gsap.registerPlugin(ScrollTrigger)

/**
 * Usage:
 * <ArtistTribute :artist="featuredArtist" />
 *
 * artist shape:
 * {
 *   name: 'Mira Solberg',
 *   role: 'Founding Painter',
 *   photo: importedImageUrl,
 *   bio: 'Long-form biography paragraph(s)...',
 *   quote: 'A short personal quote.',
 *   stats: [{ label: 'Active since', value: '2014' }, ...],
 *   contacts: [
 *     { type: 'email', label: 'mira@sundialcollective.com', href: 'mailto:mira@sundialcollective.com' },
 *     { type: 'instagram', label: '@mira.solberg', href: 'https://instagram.com/mira.solberg' },
 *     { type: 'website', label: 'mirasolberg.com', href: 'https://mirasolberg.com' },
 *   ],
 * }
 */
const props = defineProps({
  artist: { type: Object, required: true },
})

const sectionRef = ref(null)

onMounted(() => {
  gsap.from(sectionRef.value.querySelectorAll('.tribute-reveal'), {
    opacity: 0,
    y: 28,
    duration: 0.8,
    stagger: 0.12,
    ease: 'power3.out',
    scrollTrigger: {
      trigger: sectionRef.value,
      start: 'top 75%',
      once: true,
    },
  })
})

// minimal inline icon set so the component stays self-contained
const iconPaths = {
  email: 'M3 5h18v14H3V5Zm0 0 9 7 9-7',
  instagram: 'M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4Zm5 5.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7Zm5-1.25a.75.75 0 1 1 0 1.5.75.75 0 0 1 0-1.5Z',
  website: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Zm-9-9h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18',
}
</script>

<template>
  <section ref="sectionRef" class="px-6 sm:px-10 py-20 sm:py-28 border-t border-paper/10">
    <p class="tribute-reveal text-xs tracking-[0.3em] uppercase text-brass mb-10">
      {{ t('tribute.eyebrow') }}
    </p>

    <div class="grid grid-cols-1 md:grid-cols-[280px_1fr] gap-10 md:gap-16 items-start">
      <!-- photo profile -->
      <div class="tribute-reveal">
        <div class="relative aspect-[4/5] overflow-hidden rounded-sm border border-paper/15">
          <img
            :src="artist.photo"
            :alt="`Portrait of ${artist.name}`"
            class="w-full h-full object-cover"
            loading="lazy"
          />
        </div>
        <h3 class="font-display text-2xl text-paper mt-5">{{ artist.name }}</h3>
        <p class="text-sm text-brass uppercase tracking-wide mt-1">{{ artist.role }}</p>

        <dl v-if="artist.stats?.length" class="mt-6 space-y-2 text-sm">
          <div
            v-for="stat in artist.stats"
            :key="stat.label"
            class="flex justify-between border-b border-paper/10 pb-2 text-paper/60"
          >
            <dt>{{ stat.label }}</dt>
            <dd class="text-paper/80">{{ stat.value }}</dd>
          </div>
        </dl>
      </div>

      <!-- biography + contacts -->
      <div class="tribute-reveal">
        <blockquote
          v-if="artist.quote"
          class="font-display italic text-2xl sm:text-3xl text-paper leading-snug mb-8 border-l-2 border-brass pl-6"
        >
          “{{ artist.quote }}”
        </blockquote>

        <div class="space-y-4 text-paper/70 leading-relaxed text-base sm:text-lg">
          <p v-for="(para, i) in artist.bio" :key="i">{{ para }}</p>
        </div>

        <ul v-if="artist.contacts?.length" class="flex flex-wrap gap-4 mt-10">
          <li v-for="contact in artist.contacts" :key="contact.href">
            <a
              :href="contact.href"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-2 px-4 py-2 border border-paper/20 rounded-full text-sm text-paper/80 hover:text-ink hover:bg-paper hover:border-paper transition-colors duration-300"
            >
              <svg viewBox="0 0 24 24" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.6">
                <path :d="iconPaths[contact.type] ?? iconPaths.website" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
              {{ contact.label }}
            </a>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>
