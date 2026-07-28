<script setup>
import { ref, watch, onMounted } from 'vue'

const isDark = ref(true) // default dark (matches existing palette)

function applyTheme(dark) {
  document.documentElement.classList.toggle('dark', dark)
  document.documentElement.classList.toggle('light', !dark)
}

onMounted(() => {
  const stored = localStorage.getItem('theme')
  isDark.value = stored ? stored === 'dark' : true
  applyTheme(isDark.value)
})

watch(isDark, (val) => {
  applyTheme(val)
  localStorage.setItem('theme', val ? 'dark' : 'light')
})
</script>

<template>
  <button
    type="button"
    :aria-label="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
    @click="isDark = !isDark"
    class="relative w-12 h-6 rounded-full border border-paper/20 transition-colors duration-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brass"
    :class="isDark ? 'bg-ink' : 'bg-paper/30'"
  >
    <span
      class="absolute top-0.5 left-0.5 w-5 h-5 rounded-full transition-all duration-300 flex items-center justify-center text-[10px]"
      :class="isDark ? 'translate-x-0 bg-paper/20' : 'translate-x-6 bg-brass'"
    >
      {{ isDark ? '🌙' : '☀️' }}
    </span>
  </button>
</template>
