# HelloAgents 智能旅行助手

一个围绕《HelloAgents》第十三章“智能旅行助手”完整复刻并持续打磨的全栈项目。

它不是简单的 MVP，而是覆盖了从旅行需求输入、多 Agent 协作生成、真实地图路线规划，到天气动画、预算呈现、行程编辑、图片导出和 PDF 导出的完整产品链路。

## 项目亮点

- 多 Agent 协作生成旅行方案
- FastAPI + Vue 3 + TypeScript 全栈架构
- 高德地图真实路线、分段路书、地图卡片联动
- 天气动画、预算面板、每日时间线
- 行程编辑后即时刷新路线
- 城市地标主视觉与景点/住宿图片补全
- 图片导出、PDF 导出

## 页面预览

### 桌面端

![桌面端预览](docs/assets/desktop-preview.png)

### 移动端

![移动端预览](docs/assets/mobile-preview.png)

## 技术栈

- 前端：Vue 3、TypeScript、Vite、Ant Design Vue
- 后端：FastAPI、Pydantic、Requests
- 大模型：DeepSeek
- 地图服务：高德开放平台
- 图片服务：Unsplash

## 架构概览

```mermaid
flowchart LR
    A["用户输入旅行需求"] --> B["Vue 3 前端表单页"]
    B --> C["FastAPI 接口层"]
    C --> D["TripPlannerAgent 编排"]
    D --> E["AttractionSearchAgent"]
    D --> F["WeatherQueryAgent"]
    D --> G["HotelAgent"]
    D --> H["PlannerAgent"]
    E --> I["高德 POI / 路线 / 地理服务"]
    F --> I
    G --> I
    H --> J["DeepSeek 行程叙述生成"]
    C --> K["Unsplash / 城市地标图库"]
    C --> L["结构化 TripPlan 返回前端"]
    L --> M["地图 / 预算 / 天气 / 路书 / 编辑 / 导出"]
```

## 项目结构

```text
helloagents-trip-planner/
├─ backend/
│  ├─ app/
│  │  ├─ agents/
│  │  ├─ api/
│  │  ├─ models/
│  │  └─ services/
│  ├─ .env.example
│  ├─ requirements.txt
│  └─ run.py
├─ docs/
│  └─ assets/
├─ frontend/
│  ├─ src/
│  │  ├─ router/
│  │  ├─ services/
│  │  ├─ styles/
│  │  ├─ types/
│  │  └─ views/
│  ├─ .env.example
│  ├─ package.json
│  └─ vite.config.ts
└─ README.md
```

## 核心能力

### 1. 多 Agent 规划链路

- `AttractionSearchAgent`：搜索景点与兴趣点
- `WeatherQueryAgent`：查询天气与出行建议
- `HotelAgent`：推荐酒店与住宿信息
- `PlannerAgent`：综合整理，生成最终行程

### 2. 地图与路线

- 按天查看真实路线
- 路线分段卡片可展开完整导航步骤
- 地图与卡片联动高亮
- 编辑景点顺序后实时重建路线

### 3. 视觉与交互

- 城市地标 Hero 主视觉
- 天气动画与温差表达
- 桌面端 / 移动端自适配
- 结果页支持导出图片与 PDF

### 4. 图片策略

- 热门城市优先走固定地标图库
- 其他城市再走搜索兜底
- 景点和酒店图片加入关键词匹配与回退策略

## 快速开始

### 1. 启动后端

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

启动后访问：

- 前端：`http://127.0.0.1:5173`
- 后端：`http://127.0.0.1:8000`

## 环境变量

### 后端 `backend/.env`

参考 [backend/.env.example](backend/.env.example)

必填：

- `DEEPSEEK_API_KEY`
- `AMAP_API_KEY`
- `UNSPLASH_ACCESS_KEY`

可选：

- `OPENAI_API_KEY`
- `DEEPSEEK_BASE_URL`
- `DEEPSEEK_MODEL`

### 前端 `frontend/.env.local`

参考 [frontend/.env.example](frontend/.env.example)

必填：

- `VITE_API_BASE_URL`
- `VITE_AMAP_WEB_KEY`
- `VITE_AMAP_WEB_SECRET`

## 当前完成度

已完成：

- 前后端完整联调
- 真实天气 / 景点 / 酒店 / 餐饮数据接入
- 商业化方向的结果页视觉升级
- 高德地图真实路线与路书分段
- 行程编辑与导出能力
- 热门城市地标白名单图库

可继续增强：

- 地图巡航动画
- 打印专用排版
- 更完整的城市地标图库
- 自有 CDN / 商用素材替换

## 仓库展示建议

建议在 GitHub 仓库 `About` 中填写：

- Description：`A multi-agent AI trip planner with real map routing, weather, budgeting, itinerary editing, and polished travel UI.`
- Website：如果后面部署了演示地址可以补上
- Topics：
  - `ai`
  - `agents`
  - `trip-planner`
  - `fastapi`
  - `vue3`
  - `typescript`
  - `amap`
  - `deepseek`

## 说明

- 仓库默认不提交本地密钥、日志、构建产物和调试截图
- 如果计划正式商用，建议把示例图片进一步替换为你自己的可商用图库或 CDN 资源
