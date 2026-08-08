<template>
  <div style="max-width: 1100px">
    <el-row justify="space-between" align="middle" style="margin-bottom: 20px">
      <el-col :span="12">
        <h1 style="font-size: 20px; font-weight: 700; margin: 0">历史回复记录</h1>
      </el-col>
      <el-col :span="4" style="text-align: right">
        <el-button :loading="loading" style="width: 100px" @click="loadHistory">
          {{ loading ? '刷新中...' : '刷新' }}
        </el-button>
      </el-col>
    </el-row>

    <div v-if="loading && items.length === 0" style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 0; gap: 12px; color: #a0a0b8">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <span>加载历史记录...</span>
    </div>

    <el-card v-else-if="items.length === 0">
      <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 20px; color: #a0a0b8; gap: 12px">
        <el-icon :size="48" style="opacity: 0.5"><Clock /></el-icon>
        <div>暂无历史记录</div>
      </div>
    </el-card>

    <el-card v-else>
      <el-table :data="items" stripe style="width: 100%">
        <el-table-column label="时间" width="160">
          <template #default="{ row }">
            <span style="color: #a0a0b8; font-size: 13px; white-space: nowrap">{{ formatTime(row.created_at) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="danmaku_content" label="弹幕内容" min-width="200">
          <template #default="{ row }">
            <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 200px; display: inline-block">{{ row.danmaku_content }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="reply" label="回复" min-width="300">
          <template #default="{ row }">
            <span style="color: #a0a0b8; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 300px; display: inline-block">{{ row.reply }}</span>
          </template>
        </el-table-column>
        <el-table-column label="来源" width="120">
          <template #default="{ row }">
            <el-tag :type="getSourceType(row.source)">{{ getSourceLabel(row.source) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页和统计 -->
      <div style="display: flex; align-items: center; justify-content: space-between; padding: 14px 0 4px; border-top: 1px solid #3a3a5c; margin-top: 8px">
        <!-- 左侧统计 -->
        <div style="display: flex; align-items: center; gap: 12px; font-size: 13px; color: #a0a0b8">
          <span>共 {{ total }} 条记录</span>
          <span style="color: #6b6b80">|</span>
          <span>RAG: {{ sourceStats.rag }}</span>
          <span style="color: #6b6b80">|</span>
          <span>搜索: {{ sourceStats.search }}</span>
          <span style="color: #6b6b80">|</span>
          <span>LLM: {{ sourceStats.llm }}</span>
        </div>

        <!-- 右侧分页 -->
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[20, 50, 100]"
          :total="total"
          layout="sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { getHistory } from '../services/api'
import type { ReplyResult } from '../../../../../shared/types'
import { Loading, Clock } from '@element-plus/icons-vue'

const loading = ref(true)
const items = ref<ReplyResult[]>([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

// 当前页的来源统计
const sourceStats = computed(() => {
  const stats = { rag: 0, search: 0, llm: 0 }
  items.value.forEach(item => {
    if (item.source === 'rag') stats.rag++
    else if (item.source === 'search') stats.search++
    else if (item.source === 'llm') stats.llm++
  })
  return stats
})

async function loadHistory() {
  loading.value = true
  try {
    const res = await getHistory(currentPage.value, pageSize.value)
    items.value = res.items || []
    total.value = res.total || 0
  } catch (err: any) {
    ElMessage.error(err.message || '加载历史记录失败')
  } finally {
    loading.value = false
  }
}

function handleSizeChange(size: number) {
  pageSize.value = size
  currentPage.value = 1  // 切换每页大小时回到第一页
  loadHistory()
}

function handlePageChange(page: number) {
  currentPage.value = page
  loadHistory()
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
    return ts || '-'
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

function getSourceType(source: string): 'success' | 'warning' | 'info' | '' {
  const types: Record<string, 'success' | 'warning' | 'info' | ''> = {
    rag: 'success',
    search: '',
    llm: 'warning',
  }
  return types[source] || ''
}

onMounted(loadHistory)
</script>
