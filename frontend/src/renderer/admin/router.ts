import { createRouter, createWebHashHistory } from 'vue-router'
import KnowledgePage from './pages/KnowledgePage.vue'
import ConfigPage from './pages/ConfigPage.vue'
import HistoryPage from './pages/HistoryPage.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/knowledge' },
    { path: '/knowledge', name: 'knowledge', component: KnowledgePage, meta: { title: '知识库管理' } },
    { path: '/config', name: 'config', component: ConfigPage, meta: { title: '系统配置' } },
    { path: '/history', name: 'history', component: HistoryPage, meta: { title: '历史回复记录' } },
  ],
})

export default router
