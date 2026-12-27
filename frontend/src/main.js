import { createApp } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import App from './App.vue'
import router from './router'
import i18n from './i18n'

gsap.registerPlugin(ScrollTrigger)

const app = createApp(App)

app.use(router)
app.use(i18n)

app.mount('#app')
