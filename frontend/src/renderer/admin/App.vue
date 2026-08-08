<template>
  <Sidebar />
  <main class="main-content">
    <router-view />
  </main>
</template>

<script setup lang="ts">
import Sidebar from './components/Sidebar.vue'
</script>

<style scoped>
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 32px;
  min-height: 100vh;
  background: #0f0f1a;
}
</style>
