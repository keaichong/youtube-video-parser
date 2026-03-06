import { createRouter, createWebHashHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Player from '../views/Player.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home
    },
    {
      path: '/player/:taskId',
      name: 'player',
      component: Player
    }
  ]
})

export default router
