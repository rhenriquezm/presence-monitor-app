import { createPinia } from 'pinia'
import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import App from './App.vue'
import Events from './pages/Events.vue'
import Home from './pages/Home.vue'
import Settings from './pages/Settings.vue'
import './style.css'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: Home },
    { path: '/events', component: Events },
    { path: '/settings', component: Settings },
  ],
})

createApp(App).use(createPinia()).use(router).mount('#app')
