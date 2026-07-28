import { createI18n } from 'vue-i18n'
import en from './en.js'
import id from './id.js'

export const i18n = createI18n({
  legacy: false,          // use Composition API mode
  locale: 'en',
  fallbackLocale: 'en',
  messages: { en, id },
})
