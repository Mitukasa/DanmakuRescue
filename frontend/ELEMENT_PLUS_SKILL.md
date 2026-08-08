# Element Plus + Vue 3 前端开发规范

## 核心原则
- 所有 UI 组件必须使用 Element Plus，禁止手写原生 HTML 控件
- 布局使用 Element Plus 的 el-row / el-col / el-space / el-card
- 表单使用 el-form / el-input / el-select / el-button
- 弹窗使用 el-dialog，确认框使用 ElMessageBox
- 提示使用 ElMessage / ElNotification

## 组件使用规范

### 按钮
```vue
<el-button type="primary">主按钮</el-button>
<el-button type="success">成功</el-button>
<el-button type="danger">危险</el-button>
<el-button :loading="loading">加载中</el-button>
```
- 固定宽度用 `style="width: 120px"`
- 按钮组用 `el-button-group`

### 表单
```vue
<el-form :model="form" :rules="rules" label-width="100px">
  <el-form-item label="名称" prop="name">
    <el-input v-model="form.name" placeholder="请输入" />
  </el-form-item>
  <el-form-item>
    <el-button type="primary" @click="submit">提交</el-button>
  </el-form-item>
</el-form>
```

### 表格
```vue
<el-table :data="tableData" stripe border>
  <el-table-column prop="name" label="名称" />
  <el-table-column prop="status" label="状态">
    <template #default="{ row }">
      <el-tag :type="row.status === 'active' ? 'success' : 'info'">
        {{ row.status }}
      </el-tag>
    </template>
  </el-table-column>
  <el-table-column label="操作" width="150">
    <template #default="{ row }">
      <el-button size="small" type="primary">编辑</el-button>
      <el-button size="small" type="danger">删除</el-button>
    </template>
  </el-table-column>
</el-table>
```

### 状态指示
```vue
<!-- 用 el-tag 而不是 emoji -->
<el-tag type="success">运行中</el-tag>
<el-tag type="danger">已停止</el-tag>
<el-tag type="warning">连接中</el-tag>
<el-tag type="info">未连接</el-tag>
```

### 卡片布局
```vue
<el-card shadow="hover">
  <template #header>
    <span>标题</span>
  </template>
  <!-- 内容 -->
</el-card>
```

### 栅格布局
```vue
<el-row :gutter="20">
  <el-col :span="8">左侧</el-col>
  <el-col :span="16">右侧</el-col>
</el-row>
```

## 深色主题配置

```typescript
// main.ts
import 'element-plus/theme-chalk/dark/css-vars.css'
import 'element-plus/dist/index.css'

// 在 html 标签添加 class="dark"
```

自定义深色变量：
```css
:root.dark {
  --el-bg-color: #1a1a2e;
  --el-bg-color-page: #0f0f1a;
  --el-bg-color-overlay: #252540;
  --el-text-color-primary: #e0e0e0;
  --el-text-color-regular: #a0a0b8;
  --el-border-color: #3a3a5c;
  --el-color-primary: #00d4aa;
}
```

## 禁止事项
- 禁止使用 emoji 作为图标或装饰
- 禁止手写 input/button/select，必须用 Element Plus 组件
- 禁止用 transform: scale 做动画（会导致布局抖动）
- 禁止用 position: absolute 做布局（用 flex/grid）
- 禁止按钮不设置固定宽度（防止文字变化时抖动）

## 图标
使用 Element Plus 内置图标：
```vue
<script setup>
import { Check, Close, Refresh, Setting, Monitor } from '@element-plus/icons-vue'
</script>

<el-icon><Setting /></el-icon>
<el-button :icon="Refresh">刷新</el-button>
```
