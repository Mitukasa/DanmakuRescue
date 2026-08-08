<template>
  <div class="dashboard-page">
    <div class="page-header">
      <h1>控制台</h1>
    </div>

    <!-- 状态卡片 -->
    <div class="status-cards">
      <div class="status-card">
        <div class="card-header">
          <span class="card-icon"></span>
          <span class="card-title">悬浮窗状态</span>
        </div>
        <div class="card-body">
          <div class="status-indicator" :class="{ running: electronStatus.running }">
            <span class="status-dot"></span>
            <span class="status-text">{{ electronStatus.running ? '运行中' : '已停止' }}</span>
          </div>
          <div class="status-detail" v-if="electronStatus.pid">
            PID: {{ electronStatus.pid }}
          </div>
        </div>
      </div>

      <div class="status-card">
        <div class="card-header">
          <span class="card-icon icon-backend"></span>
          <span class="card-title">后端服务</span>
        </div>
        <div class="card-body">
          <div class="status-indicator running">
            <span class="status-dot"></span>
            <span class="status-text">运行中</span>
          </div>
          <div class="status-detail">Port: 8000</div>
        </div>
      </div>

      <div class="status-card">
        <div class="card-header">
          <span class="card-icon icon-danmaku"></span>
          <span class="card-title">弹幕服务</span>
        </div>
        <div class="card-body">
          <div class="status-indicator">
            <span class="status-dot"></span>
            <span class="status-text">未启动</span>
          </div>
          <div class="status-detail">Mode: mock</div>
        </div>
      </div>
    </div>

    <!-- 悬浮窗控制 -->
    <div class="control-section">
      <div class="control-card">
        <h2>悬浮窗控制</h2>
        <div class="control-button-wrapper">
          <button
            v-if="electronStatus.running"
            class="control-button stop"
            :disabled="loading"
            @click="handleStop"
          >
            <span v-if="loading" class="spinner"></span>
            <span v-else>停止悬浮窗</span>
          </button>
          <button
            v-else
            class="control-button start"
            :disabled="loading"
            @click="handleStart"
          >
            <span v-if="loading" class="spinner"></span>
            <span v-else>启动悬浮窗</span>
          </button>
        </div>
        <div class="control-message" v-if="message">
          {{ message }}
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="activity-section">
      <div class="activity-card">
        <h3>最近活动</h3>
        <div class="activity-list">
          <div class="activity-item">
            <span class="activity-time">{{ formatTime(new Date()) }}</span>
            <span class="activity-text">控制台页面已加载</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getElectronStatus, startElectron, stopElectron } from '../services/api'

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
  // 每 3 秒轮询状态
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

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

/* 状态卡片 */
.status-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.status-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 20px;
  transition: all 0.2s ease;
}

.status-card:hover {
  border-color: var(--accent);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}

.card-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
}

.card-icon::after {
  content: '';
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--accent);
}

.card-icon.icon-backend::after {
  background: #ffaa00;
}

.card-icon.icon-danmaku::after {
  background: #6482ff;
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--text-muted);
  transition: all 0.3s ease;
}

.status-indicator.running .status-dot {
  background: #00d4aa;
  box-shadow: 0 0 8px #00d4aa;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.status-text {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.status-detail {
  font-size: 13px;
  color: var(--text-secondary);
  font-family: 'Courier New', monospace;
}

/* 控制区 */
.control-section {
  margin-bottom: 32px;
}

.control-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 32px;
  text-align: center;
}

.control-card h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 24px 0;
}

.control-button-wrapper {
  margin-bottom: 16px;
}

.control-button {
  font-size: 18px;
  font-weight: 600;
  padding: 16px 48px;
  border: none;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
  min-width: 220px;
  height: 56px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.control-button.start {
  background: #00d4aa;
  color: #1a1a2e;
}

.control-button.start:hover:not(:disabled) {
  background: #00e6b8;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 212, 170, 0.3);
}

.control-button.stop {
  background: #ff4444;
  color: white;
}

.control-button.stop:hover:not(:disabled) {
  background: #ff5555;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 68, 68, 0.3);
}

.control-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinner {
  width: 20px;
  height: 20px;
  border: 3px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.control-message {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 8px;
  min-height: 20px;
}

/* 活动区 */
.activity-section {
  margin-bottom: 32px;
}

.activity-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 24px;
}

.activity-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px;
  border-radius: var(--radius-sm);
  transition: background 0.2s ease;
}

.activity-item:hover {
  background: var(--bg-tertiary);
}

.activity-time {
  font-size: 13px;
  color: var(--text-muted);
  font-family: 'Courier New', monospace;
  min-width: 60px;
}

.activity-text {
  font-size: 14px;
  color: var(--text-primary);
}

/* 响应式 */
@media (max-width: 768px) {
  .dashboard-page {
    padding: 16px;
  }

  .status-cards {
    grid-template-columns: 1fr;
  }

  .control-button {
    width: 100%;
    font-size: 16px;
    padding: 14px 32px;
  }
}
</style>
