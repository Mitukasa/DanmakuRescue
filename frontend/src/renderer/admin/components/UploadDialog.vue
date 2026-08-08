<template>
  <el-dialog
    :model-value="visible"
    title="上传文档"
    width="500px"
    @close="handleCancel"
  >
    <div style="color: #a0a0b8; font-size: 13px; margin-bottom: 16px">
      支持 PDF、TXT、DOCX、XLSX 格式文件，单文件最大 50MB。
    </div>

    <!-- 文件选择 -->
    <div v-if="!uploading && !uploadResult">
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :limit="1"
        accept=".pdf,.txt,.docx,.xlsx,.doc"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
        drag
        style="width: 100%"
      >
        <el-icon :size="32" style="color: #6b6b80; margin-bottom: 8px"><UploadFilled /></el-icon>
        <div style="color: #a0a0b8; font-size: 13px">点击或拖拽文件到此区域</div>
      </el-upload>
    </div>

    <!-- 上传进度 -->
    <div v-if="uploading" style="margin-bottom: 16px">
      <div style="font-size: 13px; color: #a0a0b8; margin-bottom: 8px">
        正在上传 {{ selectedFile?.name }}...
      </div>
      <el-progress :percentage="progress" />
    </div>

    <!-- 上传结果 -->
    <div v-if="uploadResult" style="margin-bottom: 16px">
      <el-alert
        :title="uploadResult.message"
        :type="uploadResult.success ? 'success' : 'error'"
        show-icon
        :closable="false"
      />
    </div>

    <template #footer>
      <el-button style="width: 100px" @click="handleCancel">
        {{ uploadResult ? '关闭' : '取消' }}
      </el-button>
      <el-button
        v-if="!uploadResult"
        type="primary"
        :disabled="!selectedFile || uploading"
        style="width: 120px"
        @click="handleUpload"
      >
        {{ uploading ? '上传中...' : '开始上传' }}
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { inject, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { uploadDocument } from '../services/api'
import { UploadFilled } from '@element-plus/icons-vue'

const emit = defineEmits<{
  (e: 'uploaded'): void
  (e: 'close'): void
}>()

const props = defineProps<{
  visible: boolean
}>()

const uploadRef = ref()
const selectedFile = ref<File | null>(null)
const uploading = ref(false)
const progress = ref(0)
const uploadResult = ref<{ success: boolean; message: string } | null>(null)

function handleFileChange(file: any) {
  selectedFile.value = file.raw
  uploadResult.value = null
}

function handleFileRemove() {
  selectedFile.value = null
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
    ElMessage.success(`文档「${selectedFile.value.name}」上传成功`)
    emit('uploaded')
  } catch (err: any) {
    uploadResult.value = { success: false, message: err.message || '上传失败' }
    ElMessage.error(err.message || '上传失败')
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
</script>
