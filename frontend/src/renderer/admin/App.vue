<template>
  <Sidebar />
  <main class="main-content">
    <router-view />
  </main>
  <Teleport to="body">
    <div v-if="toasts.length" class="toast-container">
      <div
        v-for="t in toasts"
        :key="t.id"
        :class="['toast', `toast-${t.type}`]"
      >
        {{ t.message }}
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { provide, ref } from 'vue'
import Sidebar from './components/Sidebar.vue'

interface Toast {
  id: number
  type: 'success' | 'error' | 'info'
  message: string
}

const toasts = ref<Toast[]>([])
let nextId = 0

function showToast(type: Toast['type'], message: string) {
  const id = nextId++
  toasts.value.push({ id, type, message })
  setTimeout(() => {
    toasts.value = toasts.value.filter(t => t.id !== id)
  }, 3000)
}

provide('showToast', showToast)
</script>

<style scoped>
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 32px;
  min-height: 100vh;
}
</style>
