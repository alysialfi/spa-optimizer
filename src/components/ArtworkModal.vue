<script setup>
import { watch, ref } from 'vue'
import gsap from 'gsap'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const props = defineProps({
  artwork: { type: Object, default: null },
})

const emit = defineEmits(['close', 'buy'])
const panelRef = ref(null)

watch(
  () => props.artwork,
  (val) => {
    if (val) {
      gsap.fromTo(
        panelRef.value,
        { opacity: 0, y: 24, scale: 0.98 },
        { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'power3.out' }
      )
    }
  }
)

function handleKeydown(e) {
  if (e.key === 'Escape') emit('close')
}
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="artwork"
        class="fixed inset-0 z-50 flex items-center justify-center bg-ink/90 backdrop-blur-sm px-4 sm:px-8"
        @click.self="emit('close')"
        @keydown="handleKeydown"
        tabindex="-1"
      >
        <div
          ref="panelRef"
          class="grid grid-cols-1 md:grid-cols-2 gap-0 max-w-4xl w-full bg-ink border border-paper/15 rounded-sm overflow-hidden max-h-[85vh]"
        >
          <div class="bg-black/30">
            <img :src="artwork.image" :alt="artwork.title" class="w-full h-full object-cover max-h-[85vh]" />
          </div>
          <div class="p-8 sm:p-10 flex flex-col justify-between overflow-y-auto">
            <div>
              <p class="text-xs uppercase tracking-[0.25em] text-brass mb-3">{{ artwork.category }}</p>
              <h2 class="font-display text-3xl sm:text-4xl text-paper mb-2">{{ artwork.title }}</h2>
              <p class="text-paper/60 mb-6">{{ artwork.artist }} · {{ artwork.year }}</p>
              <p class="text-paper/80 leading-relaxed mb-6">{{ artwork.blurb }}</p>
              <dl class="text-sm space-y-2 text-paper/60">
                <div class="flex justify-between border-b border-paper/10 pb-2">
                  <dt>{{ t('modal.medium') }}</dt>
                  <dd class="text-paper/80">{{ artwork.medium }}</dd>
                </div>
                <div class="flex justify-between border-b border-paper/10 pb-2">
                  <dt>{{ t('modal.price') }}</dt>
                  <dd class="text-paper/80">{{ artwork.price }}</dd>
                </div>
              </dl>
            </div>
            <div class="mt-8 flex flex-wrap gap-3">
              <button
                type="button"
                @click="emit('buy', artwork); emit('close')"
                class="px-5 py-2 bg-brass text-ink text-sm uppercase tracking-wide hover:bg-brass/90 transition-colors duration-200"
              >
                {{ t('modal.buyBtn') }}
              </button>
              <button
                type="button"
                @click="emit('close')"
                class="px-5 py-2 border border-paper/30 text-paper/80 text-sm uppercase tracking-wide hover:bg-paper hover:text-ink transition-colors duration-300"
              >
                {{ t('modal.close') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
