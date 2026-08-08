<template>
  <div v-if="visible" class="modal-overlay" @click.self="handleCancel">
    <div class="modal-box upload-dialog">
      <div class="modal-title">上传文档</div>
      <div class="modal-text">
        支持 PDF、TXT、DOCX、XLSX 格式文件，单文件最大 50MB。
      </div>

      <!-- 文件选择 -->
      <div v-if="!uploading && !uploadResult" class="upload-zone" @click="triggerFileInput" @dragover.prevent @drop.prevent="handleDrop">
        <div class="upload-icon">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
          </svg>
        </div>
        <div class="upload-hint">{{ selectedFile ? selectedFile.name : '点击或拖拽文件到此区域' }}</div>
        <div v-if="selectedFile" class="file-meta">
          {{ formatSize(selectedFile.size) }}
        </div>
        <input ref="fileInputRef" type="file" accept=".pdf,.txt,.docx,.xlsx,.doc" style="display:none" @change="handleFileChange" />
      </div>

      <!-- 上传进度 -->
      <div v-if="uploading" class="upload-progress">
        <div class="progress-label">正在上传 {{ selectedFile?.name }}...</div>
        <div class="progress-bar">
          <div class="progress-bar-fill" :style="{ width: progress + '%' }"></div>
        </div>
        <div class="progress-percent">{{ progress }}%</div>
      </div>

      <!-- 上传结果 -->
      <div v-if="uploadResult" :class="['upload-result', uploadResult.success ? 'success' : 'error']">
        <span>{{ uploadResult.message }}</span>
      </div>

      <div class="modal-actions">
        <button class="btn btn-secondary" @click="handleCancel">
          {{ uploadResult ? '关闭' : '取消' }}
        </button>
        <button
          v-if="!uploadResult"
          class="btn btn-primary"
          :disabled="!selectedFile || uploading"
          @click="handleUpload"
        >
          {{ uploading ? '上传中...' : '开始上传' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { inject, ref } from 'vue'
import { uploadDocument } from '../services/api'

const emit = defineEmits<{
  (e: 'uploaded'): void
  (e: 'close'): void
}>()

const props = defineProps<{
  visible: boolean
}>()

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const fileInputRef = ref<HTMLInputElement | null>(null)
const selectedFile = ref<File | null>(null)
const uploading = ref(false)
const progress = ref(0)
const uploadResult = ref<{ success: boolean; message: string } | null>(null)

function triggerFileInput() {
  fileInputRef.value?.click()
}

function handleFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files?.length) {
    selectedFile.value = input.files[0]
    uploadResult.value = null
  }
}

function handleDrop(e: DragEvent) {
  const file = e.dataTransfer?.files[0]
  if (file) {
    selectedFile.value = file
    uploadResult.value = null
  }
}

async function handleUpload() {
  if (!selectedFile.value) return
  uploading.value = true
  progress.value = 0

  try {
    await uploadDocument(selectedFile.value, (p) => {
      progress.value = p
    })
    uploadResult.value = { success: true, message: '上传成功！文档已加入知识库。' }
    showToast('success', `文档「${selectedFile.value.name}」上传成功`)
    emit('uploaded')
  } catch (err: any) {
    uploadResult.value = { success: false, message: err.message || '上传失败' }
    showToast('error', err.message || '上传失败')
  } finally {
    uploading.value = false
  }
}

function handleCancel() {
  selectedFile.value = null
  uploading.value = false
  progress.value = 0
  uploadResult.value = null
  emit('close')
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
</script>

<style scoped>
.upload-dialog {
  min-width: 420px;
}

.upload-zone {
  border: 2px dashed var(--border);
  border-radius: var(--radius);
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
  margin-bottom: 16px;
}

.upload-zone:hover {
  border-color: var(--accent);
  background: var(--accent-dim);
}

.upload-icon {
  color: var(--text-muted);
  margin-bottom: 8px;
}

.upload-hint {
  color: var(--text-secondary);
  font-size: 13px;
}

.file-meta {
  color: var(--text-muted);
  font-size: 12px;
  margin-top: 4px;
}

.upload-progress {
  margin-bottom: 16px;
}

.progress-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.progress-percent {
  font-size: 12px;
  color: var(--accent);
  margin-top: 4px;
  text-align: right;
}

.upload-result {
  padding: 10px 14px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  margin-bottom: 16px;
}

.upload-result.success {
  background: rgba(0, 212, 170, 0.1);
  color: var(--accent);
  border: 1px solid var(--accent);
}

.upload-result.error {
  background: rgba(255, 71, 87, 0.1);
  color: var(--danger);
  border: 1px solid var(--danger);
}
</style>
