<template>
  <div class="dashboard-page">
    <el-row justify="space-between" align="middle" style="margin-bottom: 32px">
      <el-col :span="12">
        <h1 style="font-size: 28px; font-weight: 700; margin: 0">控制台</h1>
      </el-col>
    </el-row>

    <!-- 状态卡片 -->
    <el-row :gutter="20" style="margin-bottom: 32px">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div style="display: flex; align-items: center; gap: 10px">
              <el-icon style="font-size: 20px"><Monitor /></el-icon>
              <span style="font-size: 14px; font-weight: 600">悬浮窗状态</span>
            </div>
          </template>
          <div>
            <el-tag :type="electronStatus.running ? 'success' : 'danger'">
              {{ electronStatus.running ? '运行中' : '已停止' }}
            </el-tag>
            <div style="margin-top: 8px; font-size: 13px; color: #a0a0b8">
              PID: {{ electronStatus.pid || '-' }}
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div style="display: flex; align-items: center; gap: 10px">
              <el-icon style="font-size: 20px"><Cpu /></el-icon>
              <span style="font-size: 14px; font-weight: 600">后端服务</span>
            </div>
          </template>
          <div>
            <el-tag type="success">运行中</el-tag>
            <div style="margin-top: 8px; font-size: 13px; color: #a0a0b8">Port: 8000</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div style="display: flex; align-items: center; gap: 10px">
              <el-icon style="font-size: 20px"><ChatDotRound /></el-icon>
              <span style="font-size: 14px; font-weight: 600">弹幕服务</span>
            </div>
          </template>
          <div>
            <el-tag type="info">未启动</el-tag>
            <div style="margin-top: 8px; font-size: 13px; color: #a0a0b8">Mode: mock</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 悬浮窗控制 -->
    <el-row style="margin-bottom: 32px">
      <el-col :span="24">
        <el-card>
          <h2 style="font-size: 20px; font-weight: 600; margin-bottom: 24px; text-align: center">悬浮窗控制</h2>
          <div style="text-align: center; margin-bottom: 16px">
            <el-button
              v-if="electronStatus.running"
              type="danger"
              size="large"
              :loading="loading"
              style="width: 200px; height: 56px; font-size: 18px; font-weight: 600"
              @click="handleStop"
            >
              停止悬浮窗
            </el-button>
            <el-button
              v-else
              type="success"
              size="large"
              :loading="loading"
              style="width: 200px; height: 56px; font-size: 18px; font-weight: 600"
              @click="handleStart"
            >
              启动悬浮窗
            </el-button>
          </div>
          <div style="text-align: center; font-size: 14px; color: #a0a0b8; height: 44px; display: flex; align-items: center; justify-content: center">
            {{ message || '' }}
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近活动 -->
    <el-row>
      <el-col :span="24">
        <el-card>
          <template #header>
            <span style="font-size: 16px; font-weight: 600">最近活动</span>
          </template>
          <div style="display: flex; flex-direction: column; gap: 12px">
            <div style="display: flex; align-items: center; gap: 12px; padding: 8px; border-radius: 6px">
              <span style="font-size: 13px; color: #6b6b80; min-width: 60px">
                {{ formatTime(new Date()) }}
              </span>
              <span style="font-size: 14px">控制台页面已加载</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getElectronStatus, startElectron, stopElectron } from '../services/api'
import { Monitor, Cpu, ChatDotRound } from '@element-plus/icons-vue'

const electronStatus = ref<{ running: boolean; pid: number | null }>({
  running: false,
  pid: null,
})
const loading = ref(false)
const message = ref('')
let pollInterval: number | null = null

async function fetchStatus() {
  try {
    const status = await getElectronStatus()
    electronStatus.value = status
  } catch (error) {
    console.error('获取状态失败:', error)
  }
}

async function handleStart() {
  loading.value = true
  message.value = ''
  try {
    const result = await startElectron()
    electronStatus.value.running = result.running
    message.value = result.message
  } catch (error: any) {
    message.value = `启动失败: ${error.message}`
  } finally {
    loading.value = false
  }
}

async function handleStop() {
  loading.value = true
  message.value = ''
  try {
    const result = await stopElectron()
    electronStatus.value.running = result.running
    message.value = result.message
  } catch (error: any) {
    message.value = `停止失败: ${error.message}`
  } finally {
    loading.value = false
  }
}

function formatTime(date: Date): string {
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

onMounted(() => {
  fetchStatus()
  pollInterval = window.setInterval(fetchStatus, 3000)
})

onUnmounted(() => {
  if (pollInterval) {
    clearInterval(pollInterval)
  }
})
</script>

<style scoped>
.dashboard-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}
</style>
