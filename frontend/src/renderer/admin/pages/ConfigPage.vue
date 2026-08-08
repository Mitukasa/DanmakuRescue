<template>
  <div class="page">
    <h1 class="page-title">⚙️ 系统配置</h1>

    <!-- Loading -->
    <div v-if="loading" class="loading-center">
      <div class="loading-spinner"></div>
      <span>加载配置...</span>
    </div>

    <!-- 配置表单 -->
    <ConfigForm v-else :initial-data="configData" @saved="handleSaved" />
  </div>
</template>

<script setup lang="ts">
import { inject, onMounted, ref } from 'vue'
import { getConfig } from '../services/api'
import ConfigForm from '../components/ConfigForm.vue'

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const loading = ref(true)
const configData = ref<any>(null)

async function loadConfig() {
  try {
    const res = await getConfig()
    configData.value = res
  } catch (err: any) {
    showToast('error', err.message || '加载配置失败')
  } finally {
    loading.value = false
  }
}

function handleSaved() {
  // 保存成功后可以重新加载
  loadConfig()
}

onMounted(loadConfig)
</script>

<style scoped>
.page {
  max-width: 800px;
}

.page-title {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 20px;
}
</style>
