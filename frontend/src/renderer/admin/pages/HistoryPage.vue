<template>
  <div class="page">
    <div class="page-header">
      <h1 class="page-title">历史回复记录</h1>
      <button class="btn btn-secondary" :disabled="loading" @click="loadHistory">
        {{ loading ? '刷新中...' : '刷新' }}
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading && items.length === 0" class="loading-center">
      <div class="loading-spinner"></div>
      <span>加载历史记录...</span>
    </div>

    <!-- 空状态 -->
    <div v-else-if="items.length === 0" class="card">
      <div class="empty-state">
        <div class="icon-placeholder"></div>
        <div>暂无历史记录</div>
      </div>
    </div>

    <!-- 记录表格 -->
    <div v-else class="card">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>时间</th>
              <th>弹幕内容</th>
              <th>回复</th>
              <th>来源</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in items" :key="item.danmaku_id">
              <td class="time-cell">{{ formatTime(item.timestamp) }}</td>
              <td class="danmaku-cell">{{ item.danmaku_content }}</td>
              <td class="reply-cell">{{ item.reply }}</td>
              <td>
                <span :class="['source-badge', getSourceClass(item.source)]">
                  {{ getSourceLabel(item.source) }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="stats-bar">
        <span>共 {{ items.length }} 条记录</span>
        <span class="separator">|</span>
        <span>RAG: {{ countBySource('rag') }}</span>
        <span class="separator">|</span>
        <span>搜索: {{ countBySource('search') }}</span>
        <span class="separator">|</span>
        <span>LLM: {{ countBySource('llm') }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { inject, onMounted, ref } from 'vue'
import { getHistory } from '../services/api'
import type { ReplyResult } from '../../../../../shared/types'

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const loading = ref(true)
const items = ref<(ReplyResult & { timestamp?: string })[]>([])

async function loadHistory() {
  loading.value = true
  try {
    const res = await getHistory()
    items.value = res.items || []
  } catch (err: any) {
    showToast('error', err.message || '加载历史记录失败')
  } finally {
    loading.value = false
  }
}

function formatTime(ts?: string): string {
  if (!ts) return '-'
  try {
    const d = new Date(ts)
    return d.toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    })
  } catch {
    return ts
  }
}

function getSourceLabel(source: string): string {
  const labels: Record<string, string> = {
    rag: 'RAG',
    search: '搜索',
    llm: 'LLM',
  }
  return labels[source] || source
}

function getSourceClass(source: string): string {
  return `source-${source}`
}

function countBySource(source: string): number {
  return items.value.filter(i => i.source === source).length
}

onMounted(loadHistory)
</script>

<style scoped>
.page {
  max-width: 1100px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  font-size: 20px;
  font-weight: 700;
}

.time-cell {
  color: var(--text-secondary);
  font-size: 13px;
  font-family: 'Courier New', monospace;
  white-space: nowrap;
}

.danmaku-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.reply-cell {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text-secondary);
}

.source-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.source-rag {
  background: rgba(0, 212, 170, 0.15);
  color: var(--accent);
}

.source-search {
  background: rgba(100, 130, 255, 0.15);
  color: #6482ff;
}

.source-llm {
  background: rgba(255, 170, 0, 0.15);
  color: #ffaa00;
}

.stats-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 0 4px;
  font-size: 13px;
  color: var(--text-secondary);
  border-top: 1px solid var(--border);
  margin-top: 8px;
}

.separator {
  color: var(--text-muted);
}
</style>
