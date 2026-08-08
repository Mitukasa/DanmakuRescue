<template>
  <div style="max-width: 900px">
    <el-row justify="space-between" align="middle" style="margin-bottom: 20px">
      <el-col :span="12">
        <h1 style="font-size: 20px; font-weight: 700; margin: 0">系统配置</h1>
      </el-col>
    </el-row>

    <div v-if="loading" style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 0; gap: 12px; color: #a0a0b8">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <span>加载配置...</span>
    </div>

    <ConfigForm v-else :initial-data="configData" @saved="handleSaved" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getConfig } from '../services/api'
import ConfigForm from '../components/ConfigForm.vue'
import { Loading } from '@element-plus/icons-vue'

const loading = ref(true)
const configData = ref<any>(null)

async function loadConfig() {
  try {
    const res = await getConfig()
    configData.value = res
  } catch (err: any) {
    ElMessage.error(err.message || '加载配置失败')
  } finally {
    loading.value = false
  }
}

function handleSaved() {
  loadConfig()
}

onMounted(loadConfig)
</script>
