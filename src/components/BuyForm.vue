<script setup>
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import gsap from 'gsap'

const { t } = useI18n()

const props = defineProps({
  artwork: { type: Object, default: null },
})
const emit = defineEmits(['close'])

const panelRef = ref(null)
const state = ref('idle') // idle | sending | success
const errors = ref({})

const form = ref({ name: '', email: '', phone: '', message: '' })

watch(() => props.artwork, (val) => {
  if (val) {
    state.value = 'idle'
    errors.value = {}
    form.value = { name: '', email: '', phone: '', message: '' }
    gsap.fromTo(panelRef.value,
      { opacity: 0, y: 28, scale: 0.97 },
      { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: 'power3.out' }
    )
  }
})

function validate() {
  const e = {}
  if (!form.value.name.trim()) e.name = true
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email)) e.email = true
  errors.value = e
  return Object.keys(e).length === 0
}

async function submit() {
  if (!validate()) return
  state.value = 'sending'
  // Simulate async send
  await new Promise(r => setTimeout(r, 1200))
  state.value = 'success'
}
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="artwork"
        class="fixed inset-0 z-50 flex items-center justify-center bg-ink/90 backdrop-blur-sm px-4"
        @click.self="emit('close')"
      >
        <div
          ref="panelRef"
          class="w-full max-w-lg bg-ink border border-paper/15 rounded-sm p-8 sm:p-10 max-h-[90vh] overflow-y-auto"
        >
          <!-- header -->
          <div class="mb-6">
            <p class="text-xs uppercase tracking-[0.25em] text-brass mb-2">{{ artwork.title }}</p>
            <h2 class="font-display text-3xl text-paper">{{ t('buy.heading') }}</h2>
            <p class="text-paper/50 text-sm mt-1">{{ t('buy.sub') }}</p>
          </div>

          <!-- success state -->
          <div v-if="state === 'success'" class="py-10 text-center">
            <div class="text-3xl mb-4">✉️</div>
            <p class="text-paper/80">{{ t('buy.success') }}</p>
            <button
              type="button"
              @click="emit('close')"
              class="mt-8 px-6 py-2 border border-paper/30 text-sm text-paper/70 hover:bg-paper hover:text-ink transition-colors duration-300"
            >
              {{ t('buy.cancel') }}
            </button>
          </div>

          <!-- form -->
          <div v-else class="space-y-5">
            <!-- name -->
            <div>
              <label class="block text-xs uppercase tracking-wide text-paper/50 mb-1">{{ t('buy.name') }}</label>
              <input
                v-model="form.name"
                type="text"
                class="w-full bg-transparent border rounded-sm px-4 py-2.5 text-paper text-sm outline-none focus:border-brass transition-colors duration-200"
                :class="errors.name ? 'border-rose' : 'border-paper/20'"
              />
            </div>

            <!-- email -->
            <div>
              <label class="block text-xs uppercase tracking-wide text-paper/50 mb-1">{{ t('buy.email') }}</label>
              <input
                v-model="form.email"
                type="email"
                class="w-full bg-transparent border rounded-sm px-4 py-2.5 text-paper text-sm outline-none focus:border-brass transition-colors duration-200"
                :class="errors.email ? 'border-rose' : 'border-paper/20'"
              />
            </div>

            <!-- phone -->
            <div>
              <label class="block text-xs uppercase tracking-wide text-paper/50 mb-1">{{ t('buy.phone') }}</label>
              <input
                v-model="form.phone"
                type="tel"
                class="w-full bg-transparent border border-paper/20 rounded-sm px-4 py-2.5 text-paper text-sm outline-none focus:border-brass transition-colors duration-200"
              />
            </div>

            <!-- message -->
            <div>
              <label class="block text-xs uppercase tracking-wide text-paper/50 mb-1">{{ t('buy.message') }}</label>
              <textarea
                v-model="form.message"
                rows="4"
                :placeholder="t('buy.messagePlaceholder')"
                class="w-full bg-transparent border border-paper/20 rounded-sm px-4 py-2.5 text-paper text-sm outline-none focus:border-brass transition-colors duration-200 resize-none placeholder:text-paper/25"
              />
            </div>

            <!-- actions -->
            <div class="flex items-center gap-4 pt-2">
              <button
                type="button"
                @click="submit"
                :disabled="state === 'sending'"
                class="px-6 py-2.5 bg-brass text-ink text-sm font-medium uppercase tracking-wide rounded-sm hover:bg-brass/90 transition-colors duration-200 disabled:opacity-60"
              >
                {{ state === 'sending' ? t('buy.sending') : t('buy.submit') }}
              </button>
              <button
                type="button"
                @click="emit('close')"
                class="text-sm text-paper/40 hover:text-paper transition-colors duration-200"
              >
                {{ t('buy.cancel') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity .3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
