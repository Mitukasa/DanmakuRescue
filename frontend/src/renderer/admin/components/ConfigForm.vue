<template>
  <el-form :model="form" label-width="130px" class="config-form">
    <!-- LLM 配置 -->
    <el-card style="margin-bottom: 20px">
      <template #header>
        <span style="font-size: 14px; font-weight: 600; color: #00d4aa">LLM 配置</span>
      </template>

      <el-row :gutter="20">
        <el-col :span="8">
          <el-form-item label="模型提供商">
            <el-select v-model="form.llm.provider" style="width: 100%">
              <el-option value="deepseek" label="DeepSeek" />
              <el-option value="openai" label="OpenAI" />
              <el-option value="qwen" label="通义千问" />
              <el-option value="ollama" label="Ollama (本地)" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="16">
          <el-form-item>
            <template #label>
              <div style="display: flex; align-items: center; justify-content: space-between; width: 100%; white-space: nowrap; padding-right: 8px">
                <span style="flex-shrink: 0">模型名称</span>
                <el-button
                  size="small"
                  :loading="loadingModels"
                  @click="fetchModels"
                  style="width: 120px; flex-shrink: 0; margin-left: 12px"
                >
                  {{ loadingModels ? '获取中...' : '拉取模型列表' }}
                </el-button>
              </div>
            </template>
            <el-select
              v-model="form.llm.model"
              filterable
              allow-create
              default-first-option
              placeholder="选择或输入模型名称"
              style="width: 100%"
            >
              <el-option v-for="m in models" :key="m.id" :value="m.id" :label="m.name || m.id" />
            </el-select>
            <div style="font-size: 12px; margin-top: 4px; min-height: 18px">
              <span v-if="modelsError" style="color: #ff4757">{{ modelsError }}</span>
            </div>
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item v-if="form.llm.provider !== 'ollama'" label="API Key">
        <el-input v-model="form.llm.api_key" placeholder="sk-..." />
      </el-form-item>

      <el-form-item label="API 地址">
        <el-input v-model="form.llm.base_url" placeholder="https://api.deepseek.com" />
      </el-form-item>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="温度 (0-1)">
            <el-input-number v-model="form.llm.temperature" :min="0" :max="1" :step="0.1" style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="最大 Token 数">
            <el-input-number v-model="form.llm.max_tokens" :min="10" :max="4096" style="width: 100%" />
          </el-form-item>
        </el-col>
      </el-row>
    </el-card>

    <!-- 回复风格 -->
    <el-card style="margin-bottom: 20px">
      <template #header>
        <span style="font-size: 14px; font-weight: 600; color: #00d4aa">回复风格</span>
      </template>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="最大字数">
            <el-input-number v-model="form.reply.max_length" :min="10" :max="500" style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="风格">
            <el-select v-model="form.reply.style" style="width: 100%">
              <el-option value="自然" label="自然" />
              <el-option value="专业" label="专业" />
              <el-option value="幽默" label="幽默" />
              <el-option value="热情" label="热情" />
              <el-option value="简洁" label="简洁" />
              <el-option value="自定义" label="自定义" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>

      <!-- 自定义提示词 -->
      <el-form-item v-if="form.reply.style === '自定义'" label="自定义提示词">
        <el-input
          v-model="form.reply.custom_prompt"
          type="textarea"
          :rows="4"
          placeholder="输入自定义回复提示词，例如：你是一个技术直播主播，用专业的术语回答观众的技术问题，语气冷静客观。"
          style="width: 100%"
        />
        <div style="font-size: 12px; color: #888; margin-top: 4px">
          提示词会作为 system prompt 指导 AI 生成回复风格
        </div>
      </el-form-item>
    </el-card>

    <!-- 搜索配置 -->
    <el-card style="margin-bottom: 20px">
      <template #header>
        <span style="font-size: 14px; font-weight: 600; color: #00d4aa">搜索配置</span>
      </template>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="启用联网搜索">
            <el-switch v-model="form.search.enabled" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="搜索引擎">
            <el-select v-model="form.search.engine" :disabled="!form.search.enabled" style="width: 100%">
              <el-option value="duckduckgo" label="DuckDuckGo" />
              <el-option value="serpapi" label="SerpAPI" />
              <el-option value="bocha" label="Bocha" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
    </el-card>

    <!-- 平台配置 -->
    <el-card style="margin-bottom: 20px">
      <template #header>
        <span style="font-size: 14px; font-weight: 600; color: #00d4aa">平台配置</span>
      </template>

      <!-- B站 -->
      <el-form-item label="B站">
        <template #label>
          <div style="display: flex; align-items: center; gap: 8px">
            <el-checkbox v-model="form.platforms.bilibili.enabled">B站</el-checkbox>
          </div>
        </template>
        <el-row :gutter="10" align="middle">
          <el-col :span="16">
            <el-input
              v-model="form.platforms.bilibili.room_id"
              placeholder="输入直播间号"
              :disabled="!form.platforms.bilibili.enabled"
              type="number"
            />
          </el-col>
          <el-col :span="8">
            <el-button
              :loading="testingBilibili"
              :disabled="!form.platforms.bilibili.room_id || !form.platforms.bilibili.enabled"
              style="width: 120px"
              @click="handleTestBilibili"
            >
              {{ testingBilibili ? '测试中...' : '测试连接' }}
            </el-button>
          </el-col>
        </el-row>
        <div style="font-size: 12px; margin-top: 4px; min-height: 18px">
          <span v-if="bilibiliTestResult" :style="{ color: bilibiliTestResult.success ? '#00d4aa' : '#ff4757' }">
            {{ bilibiliTestResult.message }}
          </span>
        </div>
      </el-form-item>

      <!-- 抖音 -->
      <el-form-item label="抖音（测试）">
        <template #label>
          <div style="display: flex; align-items: center; gap: 8px">
            <el-checkbox v-model="form.platforms.douyin.enabled">抖音（测试）</el-checkbox>
          </div>
        </template>
        <el-row :gutter="10" align="middle">
          <el-col :span="16">
            <el-input
              v-model="form.platforms.douyin.room_id"
              placeholder="输入直播间 ID"
              :disabled="!form.platforms.douyin.enabled"
            />
          </el-col>
          <el-col :span="8">
            <el-button
              :loading="testingDouyin"
              :disabled="!form.platforms.douyin.room_id || !form.platforms.douyin.enabled"
              style="width: 120px"
              @click="handleTestDouyin"
            >
              {{ testingDouyin ? '测试中...' : '测试连接' }}
            </el-button>
          </el-col>
        </el-row>
        <div style="font-size: 12px; margin-top: 4px; min-height: 18px">
          <span v-if="douyinTestResult" :style="{ color: douyinTestResult.success ? '#00d4aa' : '#ff4757' }">
            {{ douyinTestResult.message }}
          </span>
        </div>
      </el-form-item>

      <!-- 视频号 -->
      <el-form-item label="视频号（测试）">
        <template #label>
          <div style="display: flex; align-items: center; gap: 8px">
            <el-checkbox v-model="form.platforms.wechat.enabled">视频号（测试）</el-checkbox>
          </div>
        </template>
        <el-input
          v-model="form.platforms.wechat.room_id"
          placeholder="输入直播间 ID"
          :disabled="!form.platforms.wechat.enabled"
        />
      </el-form-item>
    </el-card>

    <!-- 操作按钮 -->
    <div style="display: flex; justify-content: flex-end; gap: 16px; margin-top: 20px; padding-top: 20px; border-top: 1px solid #3a3a5c">
      <el-button :disabled="saving" style="width: 120px" @click="handleReset">重置</el-button>
      <el-button type="primary" :loading="saving" style="width: 120px" @click="handleSave">
        {{ saving ? '保存中...' : '保存配置' }}
      </el-button>
    </div>
  </el-form>
</template>

<script setup lang="ts">
import { inject, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { saveConfig, getLLMModels, testBilibili, testDouyin } from '../services/api'

interface ConfigForm {
  llm: {
    provider: string
    model: string
    api_key: string
    base_url: string
    temperature: number
    max_tokens: number
  }
  reply: {
    max_length: number
    style: string
    custom_prompt?: string
  }
  search: {
    enabled: boolean
    engine: string
  }
  platforms: {
    bilibili: { enabled: boolean; room_id: number }
    douyin: { enabled: boolean; room_id: string }
    wechat: { enabled: boolean; room_id: string }
  }
}

const props = defineProps<{
  initialData: any
}>()

const emit = defineEmits<{
  (e: 'saved'): void
}>()

const form = reactive<ConfigForm>({
  llm: { provider: 'deepseek', model: 'deepseek-chat', api_key: '', base_url: '', temperature: 0.3, max_tokens: 256 },
  reply: { max_length: 50, style: '自然', custom_prompt: '' },
  search: { enabled: true, engine: 'duckduckgo' },
  platforms: {
    bilibili: { enabled: false, room_id: 0 },
    douyin: { enabled: false, room_id: '' },
    wechat: { enabled: false, room_id: '' },
  },
})

watch(() => props.initialData, (val) => {
  if (val) {
    Object.assign(form.llm, val.llm || {})
    Object.assign(form.reply, val.reply || {})
    Object.assign(form.search, val.search || {})
    if (val.platforms) {
      Object.assign(form.platforms.bilibili, val.platforms.bilibili || {})
      Object.assign(form.platforms.douyin, val.platforms.douyin || {})
      Object.assign(form.platforms.wechat, val.platforms.wechat || {})
    }
    if (val.llm?.api_key !== undefined) form.llm.api_key = val.llm.api_key
    if (val.llm?.base_url !== undefined) form.llm.base_url = val.llm.base_url
    if (val.llm?.temperature !== undefined) form.llm.temperature = val.llm.temperature
  }
}, { immediate: true })

const PROVIDER_DEFAULTS: Record<string, { base_url: string; model: string }> = {
  deepseek: { base_url: 'https://api.deepseek.com', model: 'deepseek-chat' },
  openai: { base_url: 'https://api.openai.com/v1', model: 'gpt-4o' },
  qwen: { base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1', model: 'qwen-turbo' },
  ollama: { base_url: 'http://localhost:11434/v1', model: 'llama3' },
}

watch(() => form.llm.provider, (newProvider) => {
  const defaults = PROVIDER_DEFAULTS[newProvider]
  if (defaults) {
    form.llm.base_url = defaults.base_url
    form.llm.model = defaults.model
  }
  models.value = []
  modelsError.value = ''
})

const saving = ref(false)
const models = ref<Array<{ id: string; name: string }>>([])
const loadingModels = ref(false)
const modelsError = ref('')

const testingBilibili = ref(false)
const testingDouyin = ref(false)
const bilibiliTestResult = ref<{ success: boolean; message: string } | null>(null)
const douyinTestResult = ref<{ success: boolean; message: string } | null>(null)

let bilibiliTestTimer: ReturnType<typeof setTimeout> | null = null
let douyinTestTimer: ReturnType<typeof setTimeout> | null = null

async function fetchModels() {
  loadingModels.value = true
  modelsError.value = ''
  try {
    if (!form.llm.base_url) {
      const defaults = PROVIDER_DEFAULTS[form.llm.provider]
      if (defaults) {
        form.llm.base_url = defaults.base_url
      }
    }
    await saveConfig('llm', {
      provider: form.llm.provider,
      model: form.llm.model,
      api_key: form.llm.api_key,
      base_url: form.llm.base_url,
      temperature: form.llm.temperature,
      max_tokens: form.llm.max_tokens,
    })
    const res = await getLLMModels()
    models.value = res.models || []
    if (models.value.length === 0) {
      modelsError.value = '未获取到可用模型，请检查 API Key 是否正确'
    }
  } catch (err: any) {
    modelsError.value = err.message || '获取模型列表失败，请检查 API Key 和地址后重试'
  } finally {
    loadingModels.value = false
  }
}

async function handleSave() {
  saving.value = true
  try {
    await Promise.all([
      saveConfig('llm', {
        provider: form.llm.provider,
        model: form.llm.model,
        api_key: form.llm.api_key,
        base_url: form.llm.base_url,
        temperature: form.llm.temperature,
        max_tokens: form.llm.max_tokens,
      }),
      saveConfig('reply', {
        max_length: form.reply.max_length,
        style: form.reply.style,
        custom_prompt: form.reply.custom_prompt || '',
      }),
      saveConfig('search', {
        enabled: form.search.enabled,
        engine: form.search.engine,
      }),
      saveConfig('platforms', {
        bilibili: form.platforms.bilibili,
        douyin: form.platforms.douyin,
        wechat: form.platforms.wechat,
      }),
    ])
    ElMessage.success('配置已保存')
    emit('saved')
  } catch (err: any) {
    ElMessage.error(err.message || '保存失败')
  } finally {
    saving.value = false
  }
}

function handleReset() {
  if (props.initialData) {
    Object.assign(form.llm, props.initialData.llm || {})
    Object.assign(form.reply, props.initialData.reply || {})
    Object.assign(form.search, props.initialData.search || {})
    if (props.initialData.platforms) {
      Object.assign(form.platforms.bilibili, props.initialData.platforms.bilibili || {})
      Object.assign(form.platforms.douyin, props.initialData.platforms.douyin || {})
      Object.assign(form.platforms.wechat, props.initialData.platforms.wechat || {})
    }
    if (props.initialData.llm?.api_key !== undefined) form.llm.api_key = props.initialData.llm.api_key
    if (props.initialData.llm?.base_url !== undefined) form.llm.base_url = props.initialData.llm.base_url
    if (props.initialData.llm?.temperature !== undefined) form.llm.temperature = props.initialData.llm.temperature
  }
  ElMessage.info('已重置为原始配置')
}

async function handleTestBilibili() {
  testingBilibili.value = true
  bilibiliTestResult.value = null
  try {
    const result = await testBilibili(Number(form.platforms.bilibili.room_id))
    bilibiliTestResult.value = result
    if (bilibiliTestTimer) clearTimeout(bilibiliTestTimer)
    bilibiliTestTimer = setTimeout(() => {
      if (bilibiliTestResult.value === result) bilibiliTestResult.value = null
    }, 5000)
  } catch (err: any) {
    bilibiliTestResult.value = { success: false, message: err.message || '测试请求失败' }
  } finally {
    testingBilibili.value = false
  }
}

async function handleTestDouyin() {
  testingDouyin.value = true
  douyinTestResult.value = null
  try {
    const result = await testDouyin(String(form.platforms.douyin.room_id))
    douyinTestResult.value = result
    if (douyinTestTimer) clearTimeout(douyinTestTimer)
    douyinTestTimer = setTimeout(() => {
      if (douyinTestResult.value === result) douyinTestResult.value = null
    }, 5000)
  } catch (err: any) {
    douyinTestResult.value = { success: false, message: err.message || '测试请求失败' }
  } finally {
    testingDouyin.value = false
  }
}
</script>

<style scoped>
.config-form {
  max-width: 1400px;
  padding-bottom: 20px;
}
</style>
