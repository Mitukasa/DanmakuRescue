import { createRouter, createWebHashHistory } from 'vue-router'
import DashboardPage from './pages/DashboardPage.vue'
import KnowledgePage from './pages/KnowledgePage.vue'
import ConfigPage from './pages/ConfigPage.vue'
import HistoryPage from './pages/HistoryPage.vue'
import DocsPage from './pages/DocsPage.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/dashboard', name: 'dashboard', component: DashboardPage, meta: { title: '控制台' } },
    { path: '/knowledge', name: 'knowledge', component: KnowledgePage, meta: { title: '知识库（测试）' } },
    { path: '/config', name: 'config', component: ConfigPage, meta: { title: '系统配置' } },
    { path: '/history', name: 'history', component: HistoryPage, meta: { title: '历史回复记录' } },
    { path: '/docs', name: 'docs', component: DocsPage, meta: { title: '使用文档' } },
  ],
})

export default router
