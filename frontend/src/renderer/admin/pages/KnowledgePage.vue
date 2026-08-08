<template>
  <div class="page">
    <div class="page-header">
      <h1 class="page-title">知识库管理（测试）</h1>
      <button class="btn btn-primary" @click="showUpload = true">+ 上传文档</button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-center">
      <div class="loading-spinner"></div>
      <span>加载知识库...</span>
    </div>

    <!-- 文档列表 -->
    <div v-else class="card">
      <div v-if="docs.length === 0" class="empty-state">
        <div class="icon-placeholder"></div>
        <div>暂无文档，点击「上传文档」开始添加知识库内容</div>
      </div>

      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>文件名</th>
              <th>类型</th>
              <th>大小</th>
              <th>分段数</th>
              <th>上传时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doc in docs" :key="doc.id">
              <td class="filename-cell">
                <span class="file-icon">{{ getFileIcon(doc.content_type) }}</span>
                {{ doc.filename }}
              </td>
              <td><span class="type-badge">{{ doc.content_type.toUpperCase() }}</span></td>
              <td class="size-cell">{{ formatSize(doc.size) }}</td>
              <td>{{ doc.chunk_count }}</td>
              <td class="time-cell">{{ formatTime(doc.uploaded_at) }}</td>
              <td>
                <button class="btn btn-danger" @click="confirmDelete(doc)">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- 统计信息 -->
      <div v-if="docs.length > 0" class="stats-bar">
        <span>总文档: {{ docs.length }}</span>
        <span class="separator">|</span>
        <span>总分段: {{ totalChunks }}</span>
        <span class="separator">|</span>
        <span>总大小: {{ formatSize(totalSize) }}</span>
      </div>
    </div>

    <!-- 上传弹窗 -->
    <UploadDialog :visible="showUpload" @uploaded="refreshDocs" @close="showUpload = false" />

    <!-- 删除确认 -->
    <Teleport to="body">
      <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
        <div class="modal-box">
          <div class="modal-title">确认删除</div>
          <div class="modal-text">
            确定要删除文档「<strong>{{ deleteTarget.filename }}</strong>」吗？<br />
            该文档的 {{ deleteTarget.chunk_count }} 个分段将一并删除，此操作不可恢复。
          </div>
          <div class="modal-actions">
            <button class="btn btn-secondary" @click="deleteTarget = null">取消</button>
            <button class="btn btn-danger btn-confirm-delete" :disabled="deleting" @click="handleDelete">
              {{ deleting ? '删除中...' : '确认删除' }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, onMounted, ref } from 'vue'
import { getKnowledgeDocs, deleteDocument } from '../services/api'
import UploadDialog from '../components/UploadDialog.vue'
import type { KnowledgeDoc } from '../../../../../shared/types'

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const loading = ref(true)
const docs = ref<KnowledgeDoc[]>([])
const showUpload = ref(false)
const deleteTarget = ref<KnowledgeDoc | null>(null)
const deleting = ref(false)

const totalChunks = computed(() => docs.value.reduce((sum, d) => sum + d.chunk_count, 0))
const totalSize = computed(() => docs.value.reduce((sum, d) => sum + d.size, 0))

async function refreshDocs() {
  try {
    const res = await getKnowledgeDocs()
    docs.value = res.docs || []
  } catch (err: any) {
    showToast('error', err.message || '加载知识库失败')
  } finally {
    loading.value = false
  }
}

function confirmDelete(doc: KnowledgeDoc) {
  deleteTarget.value = doc
}

async function handleDelete() {
  if (!deleteTarget.value) return
  deleting.value = true
  try {
    await deleteDocument(deleteTarget.value.id)
    showToast('success', `已删除「${deleteTarget.value.filename}」`)
    docs.value = docs.value.filter(d => d.id !== deleteTarget.value!.id)
    deleteTarget.value = null
  } catch (err: any) {
    showToast('error', err.message || '删除失败')
  } finally {
    deleting.value = false
  }
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

function formatTime(iso: string): string {
  try {
    const d = new Date(iso)
    return d.toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
  } catch {
    return iso
  }
}

function getFileIcon(type: string): string {
  const icons: Record<string, string> = {
    pdf: 'PDF',
    txt: 'TXT',
    docx: 'DOC',
    doc: 'DOC',
    xlsx: 'XLS',
  }
  return icons[type] || 'FILE'
}

onMounted(refreshDocs)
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

.filename-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.file-icon {
  font-size: 16px;
}

.type-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  background: var(--accent-dim);
  color: var(--accent);
}

.size-cell,
.time-cell {
  color: var(--text-secondary);
  font-size: 13px;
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

.btn-confirm-delete {
  background: var(--danger);
  color: #fff;
  border: none;
}
.btn-confirm-delete:hover:not(:disabled) {
  background: var(--danger-hover);
}
</style>
