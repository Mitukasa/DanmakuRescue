<template>
  <div style="max-width: 1100px">
    <el-row justify="space-between" align="middle" style="margin-bottom: 20px">
      <el-col :span="12">
        <h1 style="font-size: 20px; font-weight: 700; margin: 0">知识库管理（测试）</h1>
      </el-col>
      <el-col :span="4" style="text-align: right">
        <el-button type="primary" style="width: 120px" @click="showUpload = true">+ 上传文档</el-button>
      </el-col>
    </el-row>

    <!-- Loading -->
    <div v-if="loading && docs.length === 0" style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 0; gap: 12px; color: #a0a0b8">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <span>加载知识库...</span>
    </div>

    <!-- 空状态 -->
    <el-card v-else-if="docs.length === 0">
      <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 20px; color: #a0a0b8; gap: 12px">
        <el-icon :size="48" style="opacity: 0.5"><Document /></el-icon>
        <div>暂无文档，点击「上传文档」开始添加知识库内容</div>
      </div>
    </el-card>

    <!-- 文档列表 -->
    <el-card v-else>
      <el-table :data="docs" stripe style="width: 100%">
        <el-table-column label="文件名" min-width="200">
          <template #default="{ row }">
            <div style="display: flex; align-items: center; gap: 8px">
              <el-tag size="small" type="info">{{ getFileIcon(row.content_type) }}</el-tag>
              <span style="font-weight: 500">{{ row.filename }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="80">
          <template #default="{ row }">
            <el-tag size="small">{{ row.content_type.toUpperCase() }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="大小" width="100">
          <template #default="{ row }">
            <span style="color: #a0a0b8; font-size: 13px">{{ formatSize(row.size) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="chunk_count" label="分段数" width="80" />
        <el-table-column label="上传时间" width="140">
          <template #default="{ row }">
            <span style="color: #a0a0b8; font-size: 13px">{{ formatTime(row.uploaded_at) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="confirmDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 统计信息 -->
      <div style="display: flex; align-items: center; gap: 12px; padding: 14px 0 4px; font-size: 13px; color: #a0a0b8; border-top: 1px solid #3a3a5c; margin-top: 8px">
        <span>总文档: {{ docs.length }}</span>
        <span style="color: #6b6b80">|</span>
        <span>总分段: {{ totalChunks }}</span>
        <span style="color: #6b6b80">|</span>
        <span>总大小: {{ formatSize(totalSize) }}</span>
      </div>
    </el-card>

    <!-- 上传弹窗 -->
    <UploadDialog :visible="showUpload" @uploaded="refreshDocs" @close="showUpload = false" />

    <!-- 删除确认 -->
    <el-dialog v-model="showDeleteConfirm" title="确认删除" width="400px">
      <div v-if="deleteTarget">
        确定要删除文档「<strong>{{ deleteTarget.filename }}</strong>」吗？<br />
        <span style="color: #a0a0b8">该文档的 {{ deleteTarget.chunk_count }} 个分段将一并删除，此操作不可恢复。</span>
      </div>
      <template #footer>
        <el-button @click="showDeleteConfirm = false">取消</el-button>
        <el-button type="danger" :loading="deleting" @click="handleDelete">确认删除</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Loading, Document } from '@element-plus/icons-vue'
import { getKnowledgeDocs, deleteDocument } from '../services/api'
import UploadDialog from '../components/UploadDialog.vue'
import type { KnowledgeDoc } from '../../../../../shared/types'

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const loading = ref(true)
const docs = ref<KnowledgeDoc[]>([])
const showUpload = ref(false)
const deleteTarget = ref<KnowledgeDoc | null>(null)
const showDeleteConfirm = ref(false)
const deleting = ref(false)

const totalChunks = computed(() => docs.value.reduce((sum, d) => sum + d.chunk_count, 0))
const totalSize = computed(() => docs.value.reduce((sum, d) => sum + d.size, 0))

async function refreshDocs() {
  loading.value = true
  try {
    const res = await getKnowledgeDocs()
    docs.value = res.docs || []
  } catch (err: any) {
    ElMessage.error(err.message || '加载知识库失败')
  } finally {
    loading.value = false
  }
}

function confirmDelete(doc: KnowledgeDoc) {
  deleteTarget.value = doc
  showDeleteConfirm.value = true
}

async function handleDelete() {
  if (!deleteTarget.value) return
  deleting.value = true
  try {
    await deleteDocument(deleteTarget.value.id)
    ElMessage.success(`已删除「${deleteTarget.value.filename}」`)
    docs.value = docs.value.filter(d => d.id !== deleteTarget.value!.id)
    showDeleteConfirm.value = false
    deleteTarget.value = null
  } catch (err: any) {
    ElMessage.error(err.message || '删除失败')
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
