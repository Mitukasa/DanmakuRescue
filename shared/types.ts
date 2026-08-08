# 共享类型定义（前后端共用）

// ============ 弹幕 ============
export interface Danmaku {
  id: string
  platform: string        // bilibili / douyin / kuaishou ...
  user_id: string
  username: string
  content: string
  timestamp: number
  type: 'chat' | 'gift' | 'enter' | 'like'
  raw?: any               // 原始数据
}

// ============ 意图 ============
export type IntentType = 'PRODUCT' | 'GENERAL' | 'CHITCHAT'

export interface IntentResult {
  intent: IntentType
  product_name?: string
  confidence: number
}

// ============ 回复 ============
export interface ReplyRequest {
  danmaku_list: Danmaku[]   // 主播勾选的弹幕列表
}

export interface ReplyResult {
  danmaku_id: string
  danmaku_content: string
  reply: string
  intent: IntentType
  source: 'rag' | 'search' | 'llm'   // 回答来源
  context?: string                     // 参考上下文
}

// ============ 知识库 ============
export interface KnowledgeDoc {
  id: string
  filename: string
  content_type: string     // pdf / txt / docx
  size: number
  uploaded_at: string
  chunk_count: number
}

export interface KnowledgeSearchResult {
  doc_id: string
  chunk: string
  score: number
  metadata: Record<string, any>
}

// ============ WebSocket 事件 ============
// 服务端 → 客户端
export type ServerEvent =
  | { type: 'danmaku'; data: Danmaku }
  | { type: 'reply'; data: ReplyResult }
  | { type: 'status'; data: { status: string; message: string } }

// 客户端 → 服务端
export type ClientEvent =
  | { type: 'select_danmaku'; data: { danmaku_ids: string[] } }
  | { type: 'clear_selection' }
  | { type: 'config_update'; data: Partial<AppConfig> }

// ============ 配置 ============
export interface AppConfig {
  llm: {
    provider: string
    model: string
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
}
