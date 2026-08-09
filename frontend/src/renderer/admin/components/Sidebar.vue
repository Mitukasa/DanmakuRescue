<template>
  <el-menu
    :default-active="currentPath"
    router
    class="sidebar-menu"
    background-color="#252540"
    text-color="#a0a0b8"
    active-text-color="#00d4aa"
  >
    <div class="sidebar-header">
      <div class="logo">弹</div>
      <span class="title">DanmakuRescue</span>
    </div>

    <el-menu-item index="/dashboard">
      <el-icon><Monitor /></el-icon>
      <span>控制台</span>
    </el-menu-item>

    <el-menu-item index="/knowledge">
      <el-icon><Document /></el-icon>
      <span>知识库（测试）</span>
    </el-menu-item>

    <el-menu-item index="/config">
      <el-icon><Setting /></el-icon>
      <span>系统配置</span>
    </el-menu-item>

    <el-menu-item index="/history">
      <el-icon><Clock /></el-icon>
      <span>历史记录</span>
    </el-menu-item>

    <el-menu-item index="/docs">
      <el-icon><Reading /></el-icon>
      <span>使用文档</span>
    </el-menu-item>

    <div class="sidebar-footer">
      <span>v0.1.0</span>
    </div>
  </el-menu>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { Monitor, Document, Setting, Clock, Reading } from '@element-plus/icons-vue'

const route = useRoute()
const currentPath = computed(() => route.path)
</script>

<style scoped>
.sidebar-menu {
  width: 220px;
  height: 100vh;
  border-right: 1px solid #3a3a5c;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 16px;
  border-bottom: 1px solid #3a3a5c;
}

.logo {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: #00d4aa;
  color: #1a1a2e;
  font-size: 16px;
  font-weight: 700;
}

.title {
  font-size: 16px;
  font-weight: 700;
  color: #e0e0e0;
}

.sidebar-footer {
  margin-top: auto;
  padding: 12px 16px;
  text-align: center;
  font-size: 11px;
  color: #6b6b80;
  border-top: 1px solid #3a3a5c;
}

.el-menu {
  border-right: none;
}

.el-menu-item {
  height: 50px;
  line-height: 50px;
  margin: 4px 8px;
  border-radius: 6px;
}

.el-menu-item:hover {
  background-color: #2d2d4a !important;
}

.el-menu-item.is-active {
  background-color: rgba(0, 212, 170, 0.15) !important;
  font-weight: 600;
}

@media (max-width: 768px) {
  .sidebar-menu {
    width: 60px;
  }
  .title,
  .el-menu-item span {
    display: none;
  }
  .sidebar-header {
    justify-content: center;
    padding: 20px 8px;
  }
}
</style>
