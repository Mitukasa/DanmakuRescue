<template>
  <nav class="sidebar">
    <div class="sidebar-header">
      <span class="logo">弹</span>
      <span class="title">弹幕救场</span>
    </div>
    <ul class="nav-list">
      <li v-for="item in navItems" :key="item.path">
        <router-link :to="item.path" :class="['nav-item', { active: route.path === item.path }]">
          <span class="nav-dot" :class="'dot-' + item.dotColor"></span>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </li>
    </ul>
    <div class="sidebar-footer">
      <span class="version">v0.1.0</span>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()

const navItems = [
  { path: '/dashboard', dotColor: 'blue', label: '控制台' },
  { path: '/knowledge', dotColor: 'green', label: '知识库管理' },
  { path: '/config', dotColor: 'orange', label: '系统配置' },
  { path: '/history', dotColor: 'purple', label: '历史记录' },
]
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  background: var(--bg-secondary);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  height: 100vh;
}

.sidebar-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 16px;
  border-bottom: 1px solid var(--border);
}

.logo {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--accent);
  color: var(--bg-primary);
  font-size: 16px;
  font-weight: 700;
}

.title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.nav-list {
  list-style: none;
  padding: 12px 8px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s ease;
  margin-bottom: 4px;
}

.nav-item:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.nav-item.active {
  background: var(--accent-dim);
  color: var(--accent);
  font-weight: 600;
}

.nav-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 4px;
  flex-shrink: 0;
}

.dot-blue { background: #6482ff; }
.dot-green { background: #00d4aa; }
.dot-orange { background: #ffaa00; }
.dot-purple { background: #b480ff; }

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid var(--border);
  text-align: center;
}

.version {
  font-size: 11px;
  color: var(--text-muted);
}

@media (max-width: 768px) {
  .sidebar {
    width: 60px;
  }
  .title,
  .nav-label {
    display: none;
  }
  .sidebar-header {
    justify-content: center;
    padding: 20px 8px;
  }
  .nav-item {
    justify-content: center;
    padding: 10px 8px;
  }
}
</style>
