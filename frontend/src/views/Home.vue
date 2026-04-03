<template>
  <div class="page-shell">
    <section class="hero">
      <p class="section-eyebrow">Multi-Agent Travel Studio</p>
      <h1 class="hero-title">智能旅行助手</h1>
      <p class="hero-subtitle">
        输入目的地、日期和偏好后，多智能体会协作完成景点检索、天气修正、住宿匹配和行程编排，
        最终产出一份可编辑、可导出、可查看地图联动的完整旅行方案。
      </p>
    </section>

    <div class="grid two" style="margin-top: 20px">
      <section class="panel">
        <div class="panel-inner">
          <div class="section-header" style="margin-bottom: 20px">
            <div>
              <p class="section-eyebrow">Trip Brief</p>
              <h2 class="section-title">开始规划</h2>
            </div>
            <span class="section-hint">建议先填写城市、日期和偏好，系统会自动补齐完整结构</span>
          </div>

          <div class="form-grid">
            <label class="field">
              <span class="field-label">目的地城市</span>
              <input v-model="formData.city" class="field-input" placeholder="例如：北京" />
            </label>

            <label class="field">
              <span class="field-label">开始日期</span>
              <input v-model="formData.start_date" type="date" class="field-input" />
            </label>

            <label class="field">
              <span class="field-label">结束日期</span>
              <input v-model="formData.end_date" type="date" class="field-input" />
            </label>

            <label class="field">
              <span class="field-label">旅行天数</span>
              <input v-model.number="formData.days" type="number" min="1" max="30" class="field-input" />
            </label>

            <label class="field">
              <span class="field-label">预算档位</span>
              <select v-model="formData.budget" class="field-input">
                <option value="经济">经济</option>
                <option value="舒适">舒适</option>
                <option value="豪华">豪华</option>
              </select>
            </label>

            <label class="field">
              <span class="field-label">交通方式</span>
              <select v-model="formData.transportation" class="field-input">
                <option value="地铁+步行">地铁+步行</option>
                <option value="打车+步行">打车+步行</option>
                <option value="自驾">自驾</option>
              </select>
            </label>

            <label class="field">
              <span class="field-label">住宿档位</span>
              <select v-model="formData.accommodation" class="field-input">
                <option value="经济">经济</option>
                <option value="舒适">舒适</option>
                <option value="豪华">豪华</option>
                <option value="亲子">亲子</option>
              </select>
            </label>

            <label class="field field-wide">
              <span class="field-label">旅行偏好</span>
              <textarea
                v-model="formData.preferences"
                class="field-input field-textarea"
                rows="4"
                placeholder="例如：历史文化、城市地标、轻松慢游、美食体验"
              ></textarea>
            </label>
          </div>

          <div class="action-row" style="margin-top: 18px">
            <a-button type="primary" size="large" :loading="loading" @click="handleSubmit">
              生成旅行方案
            </a-button>
            <a-button size="large" @click="fillDemo">填充示例</a-button>
          </div>
        </div>
      </section>

      <aside class="panel status-panel">
        <div class="panel-inner">
          <div class="section-header" style="margin-bottom: 16px">
            <div>
              <p class="section-eyebrow">Agent Status</p>
              <h2 class="section-title">执行状态</h2>
            </div>
            <span class="status-pill" :class="`status-pill--${agentStage}`">
              {{ agentBadge }}
            </span>
          </div>

          <div class="agent-console">
            <div class="agent-orbit" :class="{ 'agent-orbit--active': loading }">
              <span class="agent-orbit-core"></span>
              <span class="agent-orbit-ring agent-orbit-ring--one"></span>
              <span class="agent-orbit-ring agent-orbit-ring--two"></span>
              <span class="agent-orbit-node agent-orbit-node--one"></span>
              <span class="agent-orbit-node agent-orbit-node--two"></span>
              <span class="agent-orbit-node agent-orbit-node--three"></span>
            </div>

            <div class="agent-console-copy">
              <h3 class="subsection-title" style="margin-bottom: 6px">{{ agentTitle }}</h3>
              <p class="muted" style="margin: 0">{{ agentDescription }}</p>
              <div class="agent-wave" :class="{ 'agent-wave--active': loading }">
                <span v-for="bar in 8" :key="bar"></span>
              </div>
            </div>
          </div>

          <div class="agent-grid">
            <article
              v-for="step in agentSteps"
              :key="step.id"
              class="agent-card"
              :class="`agent-card--${step.state}`"
            >
              <div class="agent-card-head">
                <span class="agent-card-dot"></span>
                <strong>{{ step.agent }}</strong>
              </div>
              <p>{{ step.label }}</p>
              <span class="muted">{{ step.detail }}</span>
            </article>
          </div>

          <div class="agent-feed">
            <div v-for="item in activityFeed" :key="`${item.time}-${item.text}`" class="agent-feed-item">
              <span class="agent-feed-time">{{ item.time }}</span>
              <span>{{ item.text }}</span>
            </div>
          </div>

          <div style="margin-top: 20px" class="section-card">
            <p class="muted" style="margin: 0 0 8px">你将得到的内容</p>
            <ul style="margin: 0; padding-left: 18px; line-height: 1.9">
              <li>每日景点、餐饮和住宿建议</li>
              <li>天气提醒和打包建议</li>
              <li>预算明细与总预算估算</li>
              <li>地图联动与行程编辑能力</li>
              <li>图片和 PDF 导出结果页</li>
            </ul>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { message } from "ant-design-vue";
import { computed, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";

import { generateTripPlan } from "../services/api";
import type { TripPlanRequest } from "../types";

type AgentStage = "idle" | "discover" | "weather" | "hotel" | "planner" | "complete" | "error";

const STORAGE_KEY = "helloagents-trip-plan";
const router = useRouter();
const loading = ref(false);
const syncGuard = ref(false);
const agentStage = ref<AgentStage>("idle");

const formData = reactive<TripPlanRequest>({
  city: "北京",
  start_date: "2026-04-10",
  end_date: "2026-04-12",
  days: 3,
  preferences: "历史文化",
  budget: "舒适",
  transportation: "地铁+步行",
  accommodation: "舒适",
});

const stageOrder: AgentStage[] = ["idle", "discover", "weather", "hotel", "planner", "complete", "error"];

const stageMeta: Record<AgentStage, { badge: string; title: string; description: string }> = {
  idle: {
    badge: "待命",
    title: "Agent 网络已就绪",
    description: "输入需求后，景点、天气、住宿和规划 Agent 会并行收集信息，随后合成完整旅行方案。",
  },
  discover: {
    badge: "检索中",
    title: "景点 Agent 正在整理城市线索",
    description: "系统正在筛选景点、街区与主题路线，准备搭建第一版旅行结构。",
  },
  weather: {
    badge: "推理中",
    title: "天气 Agent 正在修正出行节奏",
    description: "会把天气变化纳入路线安排，尽量把更适合的室内外活动放在合适的时间段。",
  },
  hotel: {
    badge: "协作中",
    title: "住宿 Agent 正在匹配位置与预算",
    description: "酒店推荐会同时考虑景点分布、通勤成本和预算档位，避免路线被住宿拖长。",
  },
  planner: {
    badge: "编排中",
    title: "Planner Agent 正在合成最终方案",
    description: "系统正在汇总景点、住宿、预算、地图和每日行程，准备生成最终结果页。",
  },
  complete: {
    badge: "完成",
    title: "方案已经生成",
    description: "旅行计划、预算、地图和图片已经准备完成，正在进入结果页。",
  },
  error: {
    badge: "异常",
    title: "本次协作被中断",
    description: "生成过程中出现异常，请检查网络、后端服务或外部接口配置后再试一次。",
  },
};

const agentTitle = computed(() => stageMeta[agentStage.value].title);
const agentDescription = computed(() => stageMeta[agentStage.value].description);
const agentBadge = computed(() => stageMeta[agentStage.value].badge);

const agentSteps = computed(() => {
  const currentIndex = stageOrder.indexOf(agentStage.value);
  const defs = [
    { id: "discover", agent: "Explorer", label: "采样城市线索", detail: "景点、街区与主题路线" },
    { id: "weather", agent: "Weather", label: "修正天气节奏", detail: "温度、降水与室内外顺序" },
    { id: "hotel", agent: "Lodging", label: "匹配住宿位置", detail: "预算、动线与可达性" },
    { id: "planner", agent: "Planner", label: "编排最终行程", detail: "预算、地图与每日计划" },
  ] as const;

  return defs.map((item) => {
    const itemIndex = stageOrder.indexOf(item.id as AgentStage);

    if (agentStage.value === "error" && item.id === "planner") {
      return { ...item, state: "error" };
    }
    if (agentStage.value === "idle") {
      return { ...item, state: "pending" };
    }
    if (itemIndex < currentIndex || agentStage.value === "complete") {
      return { ...item, state: "done" };
    }
    if (item.id === agentStage.value) {
      return { ...item, state: "active" };
    }
    return { ...item, state: "pending" };
  });
});

const activityFeed = computed(() => {
  switch (agentStage.value) {
    case "idle":
      return [
        { time: "00:00", text: "等待接收城市、日期和偏好信息" },
        { time: "00:00", text: "Agent 集群已连接地图、天气和图片服务" },
        { time: "00:00", text: "准备生成一份可编辑、可导出的完整方案" },
      ];
    case "discover":
      return [
        { time: "00:03", text: "景点 Agent 正在聚合城市地标与主题线索" },
        { time: "00:04", text: "筛选更契合当前偏好的景点集合" },
        { time: "00:05", text: "准备交给天气 Agent 修正出行节奏" },
      ];
    case "weather":
      return [
        { time: "00:06", text: "天气 Agent 正在校验未来几天的温度与降水" },
        { time: "00:07", text: "重新安排室内外活动顺序以提升舒适度" },
        { time: "00:08", text: "同步结果给住宿 Agent 和 Planner Agent" },
      ];
    case "hotel":
      return [
        { time: "00:09", text: "住宿 Agent 正在计算酒店与景点的通勤半径" },
        { time: "00:10", text: "优先选择动线更顺的酒店与交通枢纽附近区域" },
        { time: "00:11", text: "准备输出最终住宿建议和图片资源" },
      ];
    case "planner":
      return [
        { time: "00:12", text: "Planner Agent 正在合并景点、天气和住宿建议" },
        { time: "00:13", text: "生成预算、地图、天气与每日行程结构" },
        { time: "00:14", text: "整理成结果页可直接渲染的数据格式" },
      ];
    case "complete":
      return [
        { time: "00:15", text: "全部 Agent 已完成任务" },
        { time: "00:15", text: "旅行计划已写入结果页状态" },
        { time: "00:15", text: "即将进入最终展示页面" },
      ];
    default:
      return [
        { time: "00:15", text: "本次协作尚未完成" },
        { time: "00:15", text: "请检查后端服务、地图接口或模型接口是否可用" },
        { time: "00:15", text: "修复后可再次发起规划" },
      ];
  }
});

function addDays(dateValue: string, offset: number): string {
  if (!dateValue) return dateValue;
  const [year, month, day] = dateValue.split("-").map(Number);
  const baseDate = new Date(year, month - 1, day);
  baseDate.setDate(baseDate.getDate() + offset);
  const nextYear = baseDate.getFullYear();
  const nextMonth = String(baseDate.getMonth() + 1).padStart(2, "0");
  const nextDay = String(baseDate.getDate()).padStart(2, "0");
  return `${nextYear}-${nextMonth}-${nextDay}`;
}

function inclusiveDayCount(start: string, end: string): number {
  if (!start || !end) return 1;
  const [startYear, startMonth, startDay] = start.split("-").map(Number);
  const [endYear, endMonth, endDay] = end.split("-").map(Number);
  const startDate = new Date(startYear, startMonth - 1, startDay);
  const endDate = new Date(endYear, endMonth - 1, endDay);
  const diff = endDate.getTime() - startDate.getTime();
  return Math.max(1, Math.floor(diff / 86400000) + 1);
}

watch(
  () => formData.start_date,
  (value) => {
    if (!value || syncGuard.value) return;
    syncGuard.value = true;
    formData.end_date = addDays(value, Math.max(0, formData.days - 1));
    syncGuard.value = false;
  },
);

watch(
  () => formData.days,
  (value) => {
    if (!formData.start_date || syncGuard.value) return;
    const safeValue = Math.max(1, Number(value || 1));
    syncGuard.value = true;
    formData.days = safeValue;
    formData.end_date = addDays(formData.start_date, safeValue - 1);
    syncGuard.value = false;
  },
);

watch(
  () => formData.end_date,
  (value) => {
    if (!value || !formData.start_date || syncGuard.value) return;
    syncGuard.value = true;
    formData.days = inclusiveDayCount(formData.start_date, value);
    syncGuard.value = false;
  },
);

function fillDemo() {
  Object.assign(formData, {
    city: "上海",
    start_date: "2026-04-10",
    end_date: "2026-04-12",
    days: 3,
    preferences: "历史文化、城市地标、美食体验",
    budget: "舒适",
    transportation: "地铁+步行",
    accommodation: "舒适",
  });
}

async function handleSubmit() {
  if (loading.value) return;

  if (!formData.city.trim() || !formData.preferences.trim()) {
    message.warning("请先填写城市和旅行偏好");
    return;
  }

  const stageTimers: number[] = [];

  try {
    loading.value = true;
    agentStage.value = "discover";

    stageTimers.push(window.setTimeout(() => (agentStage.value = "weather"), 900));
    stageTimers.push(window.setTimeout(() => (agentStage.value = "hotel"), 1800));
    stageTimers.push(window.setTimeout(() => (agentStage.value = "planner"), 2800));

    const tripPlan = await generateTripPlan({ ...formData });
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tripPlan));

    agentStage.value = "complete";
    await new Promise((resolve) => window.setTimeout(resolve, 500));
    await router.push("/result");
  } catch (error) {
    console.error(error);
    agentStage.value = "error";
    message.error("生成失败，请检查后端服务或接口配置后重试");
  } finally {
    stageTimers.forEach((timer) => window.clearTimeout(timer));
    loading.value = false;
  }
}
</script>
