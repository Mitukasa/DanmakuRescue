<template>
  <div class="config-form">
    <!-- LLM 配置 -->
    <div class="card">
      <div class="section-title">LLM 配置</div>

      <div class="form-row">
        <div class="form-group flex-1">
          <label class="form-label">模型提供商</label>
          <select v-model="form.llm.provider" class="form-select">
            <option value="deepseek">DeepSeek</option>
            <option value="openai">OpenAI</option>
            <option value="qwen">通义千问</option>
            <option value="ollama">Ollama (本地)</option>
          </select>
        </div>
        <div class="form-group flex-2">
          <div class="model-label-row">
            <label class="form-label" style="margin-bottom: 0">模型名称</label>
            <button
              class="btn-fetch-models"
              :disabled="loadingModels"
              @click="fetchModels"
              type="button"
            >
              {{ loadingModels ? '获取中...' : '拉取模型列表' }}
            </button>
          </div>
          <select v-if="models.length > 0" v-model="form.llm.model" class="form-select">
            <option v-for="m in models" :key="m.id" :value="m.id">{{ m.name || m.id }}</option>
          </select>
          <input
            v-else
            v-model="form.llm.model"
            class="form-input"
            placeholder="如 deepseek-chat"
          />
          <div v-if="modelsError" class="field-hint error">{{ modelsError }}</div>
        </div>
      </div>

      <div class="form-group" v-if="form.llm.provider !== 'ollama'">
        <label class="form-label">API Key</label>
        <input v-model="form.llm.api_key" type="password" class="form-input" placeholder="sk-..." />
      </div>

      <div class="form-group">
        <label class="form-label">API 地址</label>
        <input v-model="form.llm.base_url" class="form-input" placeholder="https://api.deepseek.com" />
      </div>

      <div class="form-row">
        <div class="form-group flex-1">
          <label class="form-label">温度 (0-1)</label>
          <input v-model.number="form.llm.temperature" type="number" min="0" max="1" step="0.1" class="form-input" />
        </div>
        <div class="form-group flex-1">
          <label class="form-label">最大 Token 数</label>
          <input v-model.number="form.llm.max_tokens" type="number" min="10" max="4096" class="form-input" />
        </div>
      </div>
    </div>

    <!-- 回复风格 -->
    <div class="card">
      <div class="section-title">回复风格</div>

      <div class="form-row">
        <div class="form-group flex-1">
          <label class="form-label">最大字数</label>
          <input v-model.number="form.reply.max_length" type="number" min="10" max="500" class="form-input" />
        </div>
        <div class="form-group flex-1">
          <label class="form-label">风格</label>
          <select v-model="form.reply.style" class="form-select">
            <option value="口语化">口语化</option>
            <option value="专业">专业</option>
            <option value="幽默">幽默</option>
          </select>
        </div>
      </div>
    </div>

    <!-- 搜索配置 -->
    <div class="card">
      <div class="section-title">搜索配置</div>

      <div class="form-row">
        <div class="form-group flex-1">
          <label class="checkbox-wrap">
            <input v-model="form.search.enabled" type="checkbox" />
            <span>启用联网搜索</span>
          </label>
        </div>
        <div class="form-group flex-1">
          <label class="form-label">搜索引擎</label>
          <select v-model="form.search.engine" class="form-select" :disabled="!form.search.enabled">
            <option value="duckduckgo">DuckDuckGo</option>
            <option value="serpapi">SerpAPI</option>
            <option value="bocha">Bocha</option>
          </select>
        </div>
      </div>
    </div>

    <!-- 平台配置 -->
    <div class="card">
      <div class="section-title">平台配置</div>

      <div class="platform-row">
        <label class="checkbox-wrap">
          <input v-model="form.platforms.bilibili.enabled" type="checkbox" />
          <span>B站</span>
        </label>
        <div class="platform-field">
          <label class="form-label">房间号</label>
          <div class="platform-input-row">
            <input
              v-model="form.platforms.bilibili.room_id"
              class="form-input room-input"
              placeholder="输入直播间号"
              :disabled="!form.platforms.bilibili.enabled"
            />
            <button
              class="btn btn-small btn-test"
              :disabled="testingBilibili || !form.platforms.bilibili.room_id || !form.platforms.bilibili.enabled"
              @click="handleTestBilibili"
            >
              {{ testingBilibili ? '测试中...' : '测试连接' }}
            </button>
          </div>
          <div v-if="bilibiliTestResult" class="test-result" :class="bilibiliTestResult.success ? 'success' : 'error'">
            {{ bilibiliTestResult.message }}
          </div>
        </div>
      </div>

      <div class="platform-row">
        <label class="checkbox-wrap">
          <input v-model="form.platforms.douyin.enabled" type="checkbox" />
          <span>抖音</span>
        </label>
        <div class="platform-field">
          <label class="form-label">直播间 ID</label>
          <div class="platform-input-row">
            <input
              v-model="form.platforms.douyin.room_id"
              class="form-input room-input"
              placeholder="输入直播间 ID"
              :disabled="!form.platforms.douyin.enabled"
            />
            <button
              class="btn btn-small btn-test"
              :disabled="testingDouyin || !form.platforms.douyin.room_id || !form.platforms.douyin.enabled"
              @click="handleTestDouyin"
            >
              {{ testingDouyin ? '测试中...' : '测试连接' }}
            </button>
          </div>
          <div v-if="douyinTestResult" class="test-result" :class="douyinTestResult.success ? 'success' : 'error'">
            {{ douyinTestResult.message }}
          </div>
        </div>
      </div>

      <div class="platform-row">
        <label class="checkbox-wrap">
          <input v-model="form.platforms.wechat.enabled" type="checkbox" />
          <span>视频号</span>
        </label>
        <div class="platform-field">
          <label class="form-label">直播间 ID</label>
          <div class="platform-input-row">
            <input
              v-model="form.platforms.wechat.room_id"
              class="form-input room-input"
              placeholder="输入直播间 ID"
              :disabled="!form.platforms.wechat.enabled"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="form-actions">
      <button class="btn btn-secondary" :disabled="saving" @click="handleReset">重置</button>
      <button class="btn btn-primary" :disabled="saving" @click="handleSave">
        {{ saving ? '保存中...' : '保存配置' }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { inject, reactive, ref, watch } from 'vue'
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

const showToast = inject<(type: 'success' | 'error' | 'info', msg: string) => void>('showToast')!

const form = reactive<ConfigForm>({
  llm: { provider: 'deepseek', model: 'deepseek-chat', api_key: '', base_url: '', temperature: 0.3, max_tokens: 256 },
  reply: { max_length: 50, style: '口语化' },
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

// 切换供应商时自动更新 API 地址和默认模型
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
  // 切换供应商后清空已拉取的模型列表
  models.value = []
  modelsError.value = ''
})

const saving = ref(false)
const models = ref<Array<{ id: string; name: string }>>([])
const loadingModels = ref(false)
const modelsError = ref('')

// 测试连接状态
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
    // 如果 base_url 为空，自动填入当前供应商的默认地址
    if (!form.llm.base_url) {
      const defaults = PROVIDER_DEFAULTS[form.llm.provider]
      if (defaults) {
        form.llm.base_url = defaults.base_url
      }
    }
    // 先保存当前 LLM 配置，确保后端用最新的 Key 和 base_url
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
    showToast('success', '配置已保存')
    emit('saved')
  } catch (err: any) {
    showToast('error', err.message || '保存失败')
  } finally {
    saving.value = false
  }
}

function handleReset() {
  // 重新加载原始数据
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
  showToast('info', '已重置为原始配置')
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
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: flex;
  gap: 16px;
}

.flex-1 { flex: 1; }
.flex-2 { flex: 2; }

.platform-row {
  display: flex;
  align-items: flex-end;
  gap: 24px;
}

.platform-field {
  flex: 1;
}

.room-input {
  max-width: 200px;
}

.platform-input-row {
  display: flex;
  gap: 8px;
  align-items: center;
}

.btn-small {
  padding: 6px 12px;
  font-size: 12px;
  min-width: auto;
  white-space: nowrap;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-small:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-test {
  background: transparent;
  border: 1px solid #00d4aa;
  color: #00d4aa;
}

.btn-test:hover:not(:disabled) {
  background: #00d4aa;
  color: #1a1a2e;
}

.test-result {
  margin-top: 4px;
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 4px;
}

.test-result.success {
  color: #00d4aa;
  background: rgba(0, 212, 170, 0.1);
}

.test-result.error {
  color: #ff6b6b;
  background: rgba(255, 107, 107, 0.1);
}

.model-label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}

.btn-fetch-models {
  background: var(--bg-tertiary, #252540);
  color: var(--accent, #00d4aa);
  border: 1px solid var(--accent, #00d4aa);
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
  margin-left: auto;
}

.btn-fetch-models:hover:not(:disabled) {
  background: var(--accent, #00d4aa);
  color: var(--bg-primary, #1a1a2e);
}

.btn-fetch-models:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.field-hint {
  font-size: 12px;
  margin-top: 4px;
  color: var(--text-secondary, #a0a0b8);
}

.field-hint.error {
  color: #ff6b6b;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 8px;
}

@media (max-width: 768px) {
  .form-row {
    flex-direction: column;
    gap: 0;
  }
  .platform-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
