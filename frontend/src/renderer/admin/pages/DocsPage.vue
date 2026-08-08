<template>
  <div class="docs-page">
    <!-- 左侧导航栏 -->
    <div class="docs-nav">
      <div class="nav-title">文档目录</div>
      <div class="nav-list">
        <a
          v-for="section in sections"
          :key="section.id"
          :href="'#' + section.id"
          :class="['nav-item', { active: activeSection === section.id }]"
          @click.prevent="scrollToSection(section.id)"
        >
          {{ section.title }}
        </a>
      </div>
    </div>

    <!-- 右侧文档内容 -->
    <div class="docs-main">
      <div class="docs-header">
        <h1>使用文档</h1>
        <span class="version">v0.1.0</span>
      </div>

      <div class="docs-content">
        <!-- 简介 -->
        <el-card id="section-intro" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><InfoFilled /></el-icon>
              <span>产品简介</span>
            </div>
          </template>
          <p><strong>弹幕救场</strong>是一款直播辅助工具，帮助主播实时回答观众弹幕问题。</p>
          <ul>
            <li>自动读取直播间弹幕</li>
            <li>AI 智能识别问题类型（产品问题 / 通用问题 / 闲聊）</li>
            <li>产品问题自动查知识库，通用问题自动联网搜索</li>
            <li>生成简短回复，悬浮窗显示给主播</li>
          </ul>
        </el-card>

        <!-- 快速开始 -->
        <el-card id="section-quickstart" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><VideoPlay /></el-icon>
              <span>快速开始</span>
            </div>
          </template>

          <div class="step-list">
            <div class="step-item">
              <div class="step-number">1</div>
              <div class="step-content">
                <h4>配置 LLM</h4>
                <p>进入「系统配置」→「LLM 配置」，填写 API Key，选择模型。</p>
                <el-tag type="info" size="small">推荐 DeepSeek，性价比高</el-tag>
                <el-tag type="info" size="small">也支持 Ollama 本地模型</el-tag>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">2</div>
              <div class="step-content">
                <h4>上传知识库（可选）</h4>
                <p>进入「知识库管理（测试）」，上传产品说明书、FAQ 等文档。</p>
                <p>支持格式：TXT、PDF、Markdown</p>
                <el-tag type="success" size="small">智能分块</el-tag>
                <el-tag type="success" size="small">语义检索</el-tag>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">3</div>
              <div class="step-content">
                <h4>配置直播间</h4>
                <p>进入「系统配置」→「平台配置」，勾选平台并填写房间号。</p>
                <p>点击「测试连接」确认连接成功。</p>
                <div class="platform-tags">
                  <el-tag>B站</el-tag>
                  <el-tag>抖音（测试）</el-tag>
                  <el-tag>视频号（测试）</el-tag>
                </div>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">4</div>
              <div class="step-content">
                <h4>启动悬浮窗</h4>
                <p>进入「控制台」，点击「启动悬浮窗」。</p>
                <p>悬浮窗会显示在屏幕上，可拖动调整位置。</p>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">5</div>
              <div class="step-content">
                <h4>开始使用</h4>
                <p>开播后，弹幕会自动显示在悬浮窗左侧。</p>
                <p>勾选需要回答的弹幕 → 点击「生成回复」→ 回复显示在右侧。</p>
              </div>
            </div>
          </div>
        </el-card>

        <!-- Ollama 本地部署 -->
        <el-card id="section-ollama" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><Cpu /></el-icon>
              <span>Ollama 本地模型部署</span>
            </div>
          </template>

          <p>使用 Ollama 可以在本地运行大模型，无需联网，数据完全私有。</p>

          <h4>系统要求</h4>
          <el-table :data="systemRequirements" style="width: 100%; margin: 12px 0">
            <el-table-column prop="os" label="系统" width="100" />
            <el-table-column prop="requirement" label="要求" />
          </el-table>

          <h4>硬件要求</h4>
          <el-table :data="hardwareRequirements" style="width: 100%; margin: 12px 0">
            <el-table-column prop="component" label="组件" width="100" />
            <el-table-column prop="minimum" label="最低要求" />
            <el-table-column prop="recommended" label="推荐配置" />
          </el-table>

          <h4>显存与模型大小</h4>
          <el-table :data="vramRequirements" style="width: 100%; margin: 12px 0">
            <el-table-column prop="model" label="模型规模" width="100" />
            <el-table-column prop="size" label="文件大小" />
            <el-table-column prop="vram" label="显存需求" />
          </el-table>

          <h4>安装步骤</h4>
          <div class="code-block">
            <div class="code-header">
              <span>Windows 安装</span>
            </div>
            <pre><code>1. 访问 https://ollama.com/download/OllamaSetup.exe
2. 下载安装包并运行
3. 安装完成后 Ollama 自动启动</code></pre>
          </div>

          <h4>拉取模型</h4>
          <div class="code-block">
            <div class="code-header">
              <span>命令行</span>
            </div>
            <pre><code># 拉取通义千问（推荐，中文效果好）
ollama pull qwen2.5:7b

# 拉取 Llama 3
ollama pull llama3:8b

# 拉取 DeepSeek 推理模型
ollama pull deepseek-r1:7b

# 测试运行
ollama run qwen2.5:7b</code></pre>
          </div>

          <h4>在弹幕救场中配置</h4>
          <el-table :data="ollamaConfig" style="width: 100%; margin: 12px 0">
            <el-table-column prop="item" label="配置项" width="120" />
            <el-table-column prop="value" label="填写内容" />
          </el-table>

          <el-alert
            title="提示"
            type="info"
            :closable="false"
            style="margin-top: 12px"
          >
            <template #default>
              Ollama 不需要 API Key，地址填 <code>http://localhost:11434/v1</code> 即可。
              模型名称要与 <code>ollama pull</code> 时用的名称一致。
            </template>
          </el-alert>
        </el-card>

        <!-- 悬浮窗使用说明 -->
        <el-card id="section-overlay" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><Monitor /></el-icon>
              <span>悬浮窗使用说明</span>
            </div>
          </template>

          <div class="feature-grid">
            <div class="feature-item">
              <h4>左侧 - 弹幕列表</h4>
              <ul>
                <li>实时显示直播间弹幕</li>
                <li>点击整行即可勾选</li>
                <li>支持多选，批量生成回复</li>
              </ul>
            </div>
            <div class="feature-item">
              <h4>右侧 - 回复面板</h4>
              <ul>
                <li>显示 AI 生成的回复</li>
                <li>标注回复来源（知识库/搜索/AI）</li>
                <li>打字机效果展示</li>
              </ul>
            </div>
            <div class="feature-item">
              <h4>底部 - 操作栏</h4>
              <ul>
                <li>「生成回复」- 为选中的弹幕生成回复</li>
                <li>「清除选择」- 取消所有勾选</li>
                <li>连接状态指示</li>
              </ul>
            </div>
          </div>
        </el-card>

        <!-- 知识库 -->
        <el-card id="section-knowledge" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><Document /></el-icon>
              <span>知识库管理（测试）</span>
            </div>
          </template>

          <h4>智能分块策略</h4>
          <p>系统会根据文档长度自动选择最优分块策略：</p>
          <el-table :data="chunkStrategies" style="width: 100%; margin: 12px 0">
            <el-table-column prop="type" label="文档类型" width="120" />
            <el-table-column prop="strategy" label="分块策略" />
            <el-table-column prop="desc" label="说明" />
          </el-table>

          <h4>检索方式</h4>
          <p>采用 <strong>Small-to-Big</strong> 检索：</p>
          <ul>
            <li>检索时匹配精确的子块</li>
            <li>返回时扩展到完整的父块上下文</li>
            <li>确保回答既准确又有足够背景信息</li>
          </ul>

          <h4>上传建议</h4>
          <ul>
            <li>产品说明书 - 包含产品参数、功能介绍</li>
            <li>FAQ 文档 - 常见问题解答</li>
            <li>价格表 - 价格、优惠信息</li>
            <li>单文件大小限制：50MB</li>
          </ul>
        </el-card>

        <!-- 回复风格 -->
        <el-card id="section-style" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><ChatLineSquare /></el-icon>
              <span>回复风格配置</span>
            </div>
          </template>

          <el-table :data="replyStyles" style="width: 100%">
            <el-table-column prop="name" label="风格" width="100" />
            <el-table-column prop="desc" label="效果" />
            <el-table-column prop="scene" label="适用场景" />
          </el-table>

          <h4 style="margin-top: 16px">自定义提示词</h4>
          <p>选择「自定义」风格后，可以输入自定义提示词：</p>
          <el-input
            type="textarea"
            :rows="3"
            readonly
            value="你是一个技术直播主播，用专业但易懂的语言回答观众的技术问题。回复要简短，不超过50字。"
            style="margin-top: 8px"
          />
        </el-card>

        <!-- 常见问题 -->
        <el-card id="section-faq" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><QuestionFilled /></el-icon>
              <span>常见问题</span>
            </div>
          </template>

          <el-collapse>
            <el-collapse-item title="弹幕没有显示在悬浮窗？">
              <ol>
                <li>检查悬浮窗底部状态是否显示「已连接」</li>
                <li>检查系统配置中的平台配置，确认房间号正确</li>
                <li>点击「测试连接」确认连接成功</li>
                <li>确认直播间正在直播</li>
              </ol>
            </el-collapse-item>

            <el-collapse-item title="回复内容是空的？">
              <ol>
                <li>检查系统配置中的 LLM 配置，确认 API Key 有效</li>
                <li>检查模型名称是否正确（推荐 deepseek-chat）</li>
                <li>查看后端日志确认是否有错误</li>
                <li>如使用 Ollama，确认 Ollama 已启动且模型已下载</li>
              </ol>
            </el-collapse-item>

            <el-collapse-item title="Ollama 本地模型没有响应？">
              <ol>
                <li>检查 Ollama 是否在运行（任务栏应有 Ollama 图标）</li>
                <li>确认 API 地址填写正确：<code>http://localhost:11434/v1</code></li>
                <li>确认模型已下载：<code>ollama list</code></li>
                <li>尝试命令行测试：<code>ollama run qwen2.5:7b</code></li>
              </ol>
            </el-collapse-item>

            <el-collapse-item title="知识库检索效果不好？">
              <ol>
                <li>确认上传的文档内容清晰、结构化</li>
                <li>尝试上传更详细的 FAQ 文档</li>
                <li>可以在配置中调整分块参数</li>
              </ol>
            </el-collapse-item>

            <el-collapse-item title="悬浮窗挡住了直播画面？">
              <ol>
                <li>拖动悬浮窗到屏幕边缘</li>
                <li>调整悬浮窗大小</li>
                <li>悬浮窗是半透明的，可以调低不透明度</li>
              </ol>
            </el-collapse-item>

            <el-collapse-item title="支持哪些直播平台？">
              <p>目前支持：</p>
              <ul>
                <li><strong>B站</strong> - 完整支持</li>
                <li><strong>抖音</strong> - 测试中</li>
                <li><strong>视频号</strong> - 测试中</li>
              </ul>
            </el-collapse-item>
          </el-collapse>
        </el-card>

        <!-- 技术架构 -->
        <el-card id="section-architecture" class="docs-section">
          <template #header>
            <div class="section-header">
              <el-icon><Cpu /></el-icon>
              <span>技术架构</span>
            </div>
          </template>

          <div class="architecture">
            <div class="arch-flow">
              <div class="arch-item">弹幕平台</div>
              <div class="arch-arrow">→</div>
              <div class="arch-item">意图识别</div>
              <div class="arch-arrow">→</div>
              <div class="arch-item">知识检索</div>
              <div class="arch-arrow">→</div>
              <div class="arch-item">LLM 生成</div>
              <div class="arch-arrow">→</div>
              <div class="arch-item">悬浮窗</div>
            </div>
          </div>

          <h4>核心模块</h4>
          <ul>
            <li><strong>弹幕服务</strong> - 多平台弹幕获取（blivedm / BarrageGrab）</li>
            <li><strong>意图识别</strong> - 区分产品问题 / 通用问题 / 闲聊</li>
            <li><strong>RAG 检索</strong> - 智能分块 + 向量检索 + Small-to-Big</li>
            <li><strong>联网搜索</strong> - DuckDuckGo 搜索补充</li>
            <li><strong>LLM 服务</strong> - 兼容 DeepSeek / OpenAI / Ollama 等</li>
          </ul>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { InfoFilled, VideoPlay, Monitor, Document, ChatLineSquare, QuestionFilled, Cpu } from '@element-plus/icons-vue'

// 导航章节
const sections = [
  { id: 'section-intro', title: '产品简介' },
  { id: 'section-quickstart', title: '快速开始' },
  { id: 'section-ollama', title: 'Ollama 本地部署' },
  { id: 'section-overlay', title: '悬浮窗说明' },
  { id: 'section-knowledge', title: '知识库管理' },
  { id: 'section-style', title: '回复风格' },
  { id: 'section-faq', title: '常见问题' },
  { id: 'section-architecture', title: '技术架构' },
]

const activeSection = ref('section-intro')

// 滚动到指定章节
function scrollToSection(id: string) {
  const element = document.getElementById(id)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' })
    activeSection.value = id
  }
}

// 监听滚动，更新当前章节
function handleScroll() {
  const scrollPos = window.scrollY + 100
  for (let i = sections.length - 1; i >= 0; i--) {
    const element = document.getElementById(sections[i].id)
    if (element && element.offsetTop <= scrollPos) {
      activeSection.value = sections[i].id
      break
    }
  }
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})

// 数据
const systemRequirements = [
  { os: 'Windows', requirement: 'Windows 10+ (64位)' },
  { os: 'macOS', requirement: 'macOS 11+' },
  { os: 'Linux', requirement: '大部分发行版' },
]

const hardwareRequirements = [
  { component: '内存', minimum: '8GB', recommended: '16GB+' },
  { component: 'GPU', minimum: '无（CPU运行）', recommended: 'NVIDIA 6GB+ 显存' },
  { component: '硬盘', minimum: '10GB+', recommended: 'SSD' },
]

const vramRequirements = [
  { model: '7B 参数', size: '~4GB', vram: '6GB+' },
  { model: '13B 参数', size: '~8GB', vram: '10GB+' },
  { model: '34B 参数', size: '~20GB', vram: '24GB+' },
]

const ollamaConfig = [
  { item: '提供商', value: 'Ollama (本地)' },
  { item: 'API 地址', value: 'http://localhost:11434/v1' },
  { item: 'API Key', value: '任意填写（不需要）' },
  { item: '模型名称', value: 'qwen2.5:7b（或你下载的模型名）' },
]

const chunkStrategies = [
  { type: '短文档', strategy: '语义分块', desc: '< 10万字，用 Embedding 相似度切分' },
  { type: '长文档', strategy: '层级分块', desc: '>= 10万字，父块 2000字 + 子块 400字' },
]

const replyStyles = [
  { name: '自然', desc: '像正常人说话，不套路', scene: '通用场景' },
  { name: '专业', desc: '用专业术语，严谨回答', scene: '技术/产品直播' },
  { name: '幽默', desc: '轻松搞笑，活跃气氛', scene: '娱乐直播' },
  { name: '热情', desc: '语气热情，有感染力', scene: '带货直播' },
  { name: '简洁', desc: '最短字数回答', scene: '快速问答' },
  { name: '自定义', desc: '完全自定义提示词', scene: '特殊需求' },
]
</script>

<style scoped>
.docs-page {
  display: flex;
  min-height: 100vh;
}

/* 左侧导航栏 */
.docs-nav {
  width: 200px;
  position: fixed;
  top: 0;
  left: 220px;  /* sidebar 宽度 */
  height: 100vh;
  background: #1a1a2e;
  border-right: 1px solid #3a3a5c;
  padding: 20px 0;
  overflow-y: auto;
}

.nav-title {
  padding: 0 16px 12px;
  font-size: 12px;
  font-weight: 600;
  color: #6b6b80;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.nav-list {
  display: flex;
  flex-direction: column;
}

.nav-item {
  padding: 10px 16px;
  font-size: 13px;
  color: #a0a0b8;
  text-decoration: none;
  border-left: 3px solid transparent;
  transition: all 0.2s;
}

.nav-item:hover {
  color: #e0e0e0;
  background: rgba(0, 212, 170, 0.05);
}

.nav-item.active {
  color: #00d4aa;
  border-left-color: #00d4aa;
  background: rgba(0, 212, 170, 0.1);
}

/* 右侧内容区 */
.docs-main {
  flex: 1;
  margin-left: 420px;  /* sidebar + nav 宽度 */
  padding: 20px;
  max-width: 900px;
}

.docs-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.docs-header h1 {
  font-size: 20px;
  font-weight: 700;
  color: #e0e0e0;
  margin: 0;
}

.version {
  font-size: 12px;
  padding: 2px 8px;
  background: rgba(0, 212, 170, 0.15);
  color: #00d4aa;
  border-radius: 4px;
}

.docs-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.docs-section {
  background: #252540;
  border: 1px solid #3a3a5c;
  scroll-margin-top: 20px;
}

.docs-section :deep(.el-card__header) {
  background: rgba(0, 212, 170, 0.05);
  border-bottom: 1px solid #3a3a5c;
  padding: 12px 16px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #00d4aa;
}

.docs-section p {
  color: #a0a0b8;
  line-height: 1.8;
  margin: 8px 0;
}

.docs-section ul,
.docs-section ol {
  color: #a0a0b8;
  padding-left: 20px;
  line-height: 2;
}

.docs-section h4 {
  color: #e0e0e0;
  font-size: 13px;
  margin: 16px 0 8px;
}

/* 代码块 */
.code-block {
  background: #1a1a2e;
  border: 1px solid #3a3a5c;
  border-radius: 8px;
  overflow: hidden;
  margin: 12px 0;
}

.code-header {
  padding: 8px 12px;
  background: rgba(0, 212, 170, 0.05);
  border-bottom: 1px solid #3a3a5c;
  font-size: 12px;
  color: #00d4aa;
}

.code-block pre {
  margin: 0;
  padding: 12px;
  overflow-x: auto;
}

.code-block code {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 12px;
  color: #a0a0b8;
  line-height: 1.6;
}

.docs-section code {
  background: rgba(0, 212, 170, 0.1);
  color: #00d4aa;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

/* 步骤列表 */
.step-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.step-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.step-number {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #00d4aa;
  color: #1a1a2e;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

.step-content h4 {
  margin: 0 0 4px;
  color: #e0e0e0;
}

.step-content p {
  margin: 4px 0;
}

.platform-tags {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

/* 特性网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}

.feature-item {
  padding: 12px;
  background: rgba(0, 212, 170, 0.05);
  border-radius: 8px;
}

.feature-item h4 {
  margin: 0 0 8px;
  color: #00d4aa;
}

.feature-item ul {
  margin: 0;
  padding-left: 16px;
}

/* 架构图 */
.architecture {
  margin: 16px 0;
  overflow-x: auto;
}

.arch-flow {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
  min-width: fit-content;
}

.arch-item {
  padding: 8px 16px;
  background: rgba(0, 212, 170, 0.15);
  border: 1px solid #00d4aa;
  border-radius: 6px;
  color: #00d4aa;
  font-size: 12px;
  white-space: nowrap;
}

.arch-arrow {
  color: #6b6b80;
  font-size: 16px;
}

/* 表格 */
.docs-section :deep(.el-table) {
  background: transparent;
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(0, 212, 170, 0.05);
  --el-table-row-hover-bg-color: rgba(0, 212, 170, 0.05);
  --el-table-border-color: #3a3a5c;
  --el-table-text-color: #a0a0b8;
  --el-table-header-text-color: #e0e0e0;
}

/* Collapse */
.docs-section :deep(.el-collapse) {
  border: none;
}

.docs-section :deep(.el-collapse-item__header) {
  background: transparent;
  border-bottom-color: #3a3a5c;
  color: #e0e0e0;
  height: 44px;
}

.docs-section :deep(.el-collapse-item__wrap) {
  background: transparent;
  border-bottom-color: #3a3a5c;
}

.docs-section :deep(.el-collapse-item__content) {
  color: #a0a0b8;
  padding: 12px 0;
}

/* Alert */
.docs-section :deep(.el-alert) {
  background: rgba(0, 212, 170, 0.05);
  border-color: rgba(0, 212, 170, 0.2);
}

.docs-section :deep(.el-alert__content) {
  color: #a0a0b8;
}

/* 响应式 */
@media (max-width: 1200px) {
  .docs-nav {
    display: none;
  }
  .docs-main {
    margin-left: 220px;
  }
}
</style>
