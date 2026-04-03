<template>
  <div class="page-shell result-page">
    <section v-if="tripPlan" class="hero result-hero">
      <div class="result-hero-copy">
        <p class="section-eyebrow">Travel Blueprint</p>
        <h1 class="hero-title">{{ tripPlan.city }}</h1>
        <p class="hero-subtitle">{{ heroSummary }}</p>
        <div class="hero-meta">
          <span v-for="fact in tripFacts" :key="fact.label" class="meta-pill">
            {{ fact.label }} {{ fact.value }}
          </span>
        </div>
      </div>

      <div class="result-hero-side">
        <div class="hero-landmark-card">
          <img v-if="cityHeroImageUrl" :src="cityHeroImageUrl" :alt="`${tripPlan.city} 城市地标`" loading="lazy" />
          <div class="hero-landmark-overlay">
            <span class="hero-landmark-kicker">City Signature</span>
            <strong>{{ tripPlan.city }} 城市印象</strong>
            <p>{{ cityHeroCaption }}</p>
          </div>
        </div>

        <div class="result-actions">
          <a-button shape="round" @click="goHome">返回规划页</a-button>
          <a-button shape="round" @click="toggleEditMode">
            {{ editMode ? "保存修改" : "编辑行程" }}
          </a-button>
          <a-button v-if="editMode" shape="round" @click="cancelEdit">取消编辑</a-button>
          <a-button shape="round" @click="exportAsImage">导出图片</a-button>
          <a-button type="primary" shape="round" @click="exportAsPDF">导出 PDF</a-button>
        </div>
      </div>
    </section>

    <section v-else class="empty-state content-card">
      <p class="section-eyebrow">No Data</p>
      <h1 class="hero-title" style="font-size: clamp(30px, 4vw, 48px)">还没有生成旅行计划</h1>
      <p class="hero-subtitle">
        先回到规划页输入城市、日期和偏好，系统会重新生成一份完整、可编辑、可导出的旅行方案。
      </p>
      <div class="action-row" style="justify-content: center; margin-top: 24px">
        <a-button type="primary" shape="round" @click="goHome">返回规划页</a-button>
      </div>
    </section>

    <div v-if="tripPlan" class="result-layout">
      <main id="trip-plan-content" class="result-main">
        <section id="overview" class="content-card">
          <div class="section-header">
            <div>
              <p class="section-eyebrow">Overview</p>
              <h2 class="section-title">行程概览</h2>
            </div>
            <span class="section-hint">先看全局，再深入每日安排、预算和地图动线</span>
          </div>
          <div class="overview-grid">
            <article class="overview-panel">
              <h3 class="subsection-title">规划摘要</h3>
              <div class="summary-copy">
                <p v-for="paragraph in overviewParagraphs" :key="paragraph">{{ paragraph }}</p>
              </div>
            </article>
            <aside class="overview-panel">
              <h3 class="subsection-title">核心亮点</h3>
              <div class="overview-list">
                <div v-for="item in overviewHighlights" :key="item.label" class="highlight-card">
                  <div class="highlight-label">{{ item.label }}</div>
                  <div class="highlight-value">{{ item.value }}</div>
                </div>
              </div>
            </aside>
          </div>
        </section>

        <section id="map" class="content-card">
          <div class="section-header">
            <div>
              <p class="section-eyebrow">Route Map</p>
              <h2 class="section-title">路线地图</h2>
            </div>
            <span class="section-hint">按天切换查看真实路线、分段路程和景点联动</span>
          </div>
          <div class="map-day-tabs">
            <button
              v-for="day in dayPlans"
              :key="day.day_index"
              class="nav-chip"
              :class="{ active: selectedMapDayIndex === day.day_index }"
              @click="selectMapDay(day.day_index)"
            >
              第 {{ day.day_index + 1 }} 天
            </button>
          </div>
          <div class="route-summary-strip">
            <div class="route-summary-item">
              <span class="muted">规划方式</span>
              <strong>{{ currentRouteModeLabel }}</strong>
            </div>
            <div class="route-summary-item">
              <span class="muted">总路程</span>
              <strong>{{ currentRouteDistanceText }}</strong>
            </div>
            <div class="route-summary-item">
              <span class="muted">预计时长</span>
              <strong>{{ currentRouteDurationText }}</strong>
            </div>
            <div class="route-summary-item">
              <span class="muted">分段数量</span>
              <strong>{{ currentRouteLegs.length }} 段</strong>
            </div>
          </div>
          <div class="map-grid">
            <section class="map-frame">
              <div v-show="mapReady" ref="mapContainer" class="map-box"></div>
              <div v-if="!mapReady" class="map-placeholder">
                <div class="map-placeholder-copy">
                  <p class="section-eyebrow">Fallback Preview</p>
                  <h3 class="subsection-title">{{ mapStatusTitle }}</h3>
                  <p class="muted">{{ mapStatusText }}</p>
                </div>
                <div class="map-placeholder-body">
                  <div class="map-placeholder-visual">
                    <div class="map-placeholder-visual-header">
                      <span class="soft-tag">第 {{ currentMapDayLabel }} 天</span>
                      <span class="soft-tag">{{ selectedMapAttractions.length }} 个景点</span>
                    </div>
                    <div class="map-placeholder-road">
                      <div
                        v-for="(item, index) in selectedMapAttractions"
                        :key="`${item.name}-${index}`"
                        class="map-placeholder-node"
                      >
                        <span class="placeholder-stop-index">{{ index + 1 }}</span>
                        <div>
                          <strong>{{ item.name }}</strong>
                          <p class="muted" style="margin: 4px 0 0">{{ item.address }}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div class="map-placeholder-route">
                    <div v-if="routeLoading" class="route-loading-card">
                      <strong>正在计算真实路线</strong>
                      <p class="muted">地图会按交通方式生成景点之间的详细路径和路程估算。</p>
                    </div>
                    <div
                      v-for="leg in currentRouteLegs"
                      :key="`${leg.fromName}-${leg.toName}-${leg.index}`"
                      class="placeholder-stop"
                    >
                      <span class="placeholder-stop-index">{{ leg.index + 1 }}</span>
                      <div>
                        <strong>{{ leg.fromName }} → {{ leg.toName }}</strong>
                        <p class="muted" style="margin: 4px 0 0">
                          {{ leg.modeLabel }} · {{ leg.distanceText }} · {{ leg.durationText }}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            <aside class="map-side">
              <div class="aside-card">
                <p class="section-eyebrow">当前线路</p>
                <h3 class="subsection-title" style="margin-bottom: 8px">第 {{ currentMapDayLabel }} 天</h3>
                <p class="muted" style="margin: 0 0 6px">{{ selectedMapDay?.date || "待生成日期" }}</p>
                <p class="muted" style="margin: 0">{{ selectedMapDay?.transportation || "交通方式待补充" }}</p>
                <div class="tag-row" style="margin-top: 12px">
                  <span class="soft-tag">{{ selectedMapAttractions.length }} 个景点</span>
                  <span class="soft-tag">{{ currentRouteModeLabel }}</span>
                </div>
              </div>

              <div class="aside-card">
                <p class="section-eyebrow">景点联动</p>
                <div class="map-stop-list">
                  <button
                    v-for="(item, index) in selectedMapAttractions"
                    :key="`${item.name}-${index}-button`"
                    class="map-stop-button"
                    :class="{ active: selectedAttractionKey === buildAttractionKey(selectedMapDayIndex, index) }"
                    @mouseenter="focusMapAttraction(selectedMapDayIndex, index, false)"
                    @click="focusMapAttraction(selectedMapDayIndex, index, true)"
                  >
                    <span class="map-stop-index">{{ index + 1 }}</span>
                    <span class="map-stop-name">{{ item.name }}</span>
                  </button>
                </div>
                <p class="muted" style="margin: 12px 0 0">
                  点击景点卡片或路线分段，地图会自动高亮对应位置和路段。
                </p>
              </div>

              <div class="aside-card route-legs-panel">
                <div class="route-legs-header">
                  <div>
                    <p class="section-eyebrow">Route Legs</p>
                    <h3 class="subsection-title" style="margin-bottom: 0">分段路书</h3>
                  </div>
                  <span v-if="routeLoading" class="soft-tag">规划中</span>
                </div>

                <p v-if="routeError" class="muted route-feedback">{{ routeError }}</p>
                <p v-else-if="routeLoading" class="muted route-feedback">
                  正在根据 {{ selectedMapDay?.transportation || "当前交通方式" }} 生成景点之间的真实路线。
                </p>

                <div v-else class="route-leg-list">
                  <button
                    v-for="leg in currentRouteLegs"
                    :key="`${leg.fromName}-${leg.toName}-${leg.index}`"
                    class="route-leg-card"
                    :class="{ active: activeRouteLegIndex === leg.index, expanded: expandedRouteLegIndex === leg.index }"
                    @mouseenter="highlightRouteLeg(leg.index)"
                    @mouseleave="highlightRouteLeg(null)"
                    @click="toggleRouteLeg(leg.index)"
                  >
                    <div class="route-leg-top">
                      <strong>{{ leg.fromName }} → {{ leg.toName }}</strong>
                      <span class="soft-tag">{{ leg.modeLabel }}</span>
                    </div>
                    <div class="route-leg-meta">
                      <span>{{ leg.distanceText }}</span>
                      <span>{{ leg.durationText }}</span>
                    </div>
                    <p class="route-leg-preview">{{ leg.instructionPreview }}</p>
                    <div v-if="expandedRouteLegIndex === leg.index" class="route-leg-details">
                      <div class="route-leg-detail-head">
                        <span>逐步导航</span>
                        <span>{{ leg.instructions.length }} 步</span>
                      </div>
                      <ol class="route-leg-steps">
                        <li v-for="step in leg.instructions" :key="`${leg.index}-${step}`">
                          {{ step }}
                        </li>
                      </ol>
                    </div>
                  </button>
                </div>
              </div>
            </aside>
          </div>
        </section>

        <section id="days" class="content-card">
          <div class="section-header">
            <div>
              <p class="section-eyebrow">Daily Plan</p>
              <h2 class="section-title">每日行程</h2>
            </div>
            <span class="section-hint">{{ dayPlans.length }} 天安排按节奏展开</span>
          </div>

          <article v-for="day in dayPlans" :key="day.day_index" class="day-card">
            <div class="day-card-header">
              <div>
                <span class="day-badge">DAY {{ day.day_index + 1 }}</span>
                <h3 class="day-title">{{ day.date }}</h3>
                <p class="muted" style="margin: 8px 0 0">{{ getWeatherSummary(day.day_index) }}</p>
              </div>

              <div class="day-header-actions">
                <div class="tag-row">
                  <span class="soft-tag">{{ day.transportation }}</span>
                  <span class="soft-tag">{{ day.accommodation }}</span>
                </div>
                <a-button size="small" @click="focusMapDay(day.day_index)">在地图查看这一天</a-button>
              </div>
            </div>

            <div class="day-grid">
              <div class="day-story">
                <div class="story-copy">
                  <h4 class="subsection-title" style="margin-top: 0">路线说明</h4>
                  <p v-for="paragraph in splitParagraphs(day.description)" :key="paragraph">{{ paragraph }}</p>
                </div>

                <div class="timeline">
                  <article
                    v-for="(attraction, attractionIndex) in day.attractions"
                    :key="`${day.day_index}-${attraction.name}-${attractionIndex}`"
                    class="timeline-item timeline-item--interactive"
                    :class="{
                      'timeline-item--active':
                        selectedAttractionKey === buildAttractionKey(day.day_index, attractionIndex),
                    }"
                    @mouseenter="focusMapAttraction(day.day_index, attractionIndex, false)"
                    @click="focusMapAttraction(day.day_index, attractionIndex, true)"
                  >
                    <div class="timeline-marker">{{ attractionIndex + 1 }}</div>

                    <div class="timeline-body" :class="{ 'timeline-body--media': Boolean(attraction.image_url) }">
                      <div class="timeline-content">
                        <div class="timeline-head">
                          <div>
                            <h4>{{ attraction.name }}</h4>
                            <p class="muted">{{ attraction.address }}</p>
                          </div>
                          <div class="timeline-meta">
                            <span>{{ attraction.visit_duration }} 分钟</span>
                            <span>门票 {{ formatCurrency(attraction.ticket_price) }}</span>
                            <span v-if="attraction.rating">评分 {{ attraction.rating }}</span>
                          </div>
                        </div>

                        <p class="timeline-desc">{{ attraction.description }}</p>

                        <div v-if="editMode" class="tag-row">
                          <a-button size="small" @click.stop="moveAttraction(day.day_index, attractionIndex, -1)">上移</a-button>
                          <a-button size="small" @click.stop="moveAttraction(day.day_index, attractionIndex, 1)">下移</a-button>
                          <a-button size="small" danger @click.stop="deleteAttraction(day.day_index, attractionIndex)">删除</a-button>
                        </div>
                      </div>

                      <div v-if="attraction.image_url" class="timeline-media">
                        <img :src="attraction.image_url" :alt="attraction.name" loading="lazy" />
                      </div>
                    </div>
                  </article>
                </div>
              </div>

              <aside class="day-side">
                <section v-if="day.hotel" class="hotel-card">
                  <div v-if="day.hotel.image_url" class="hotel-media">
                    <img :src="day.hotel.image_url" :alt="day.hotel.name" loading="lazy" />
                  </div>
                  <div class="hotel-copy">
                    <p class="section-eyebrow" style="margin-bottom: 6px">住宿建议</p>
                    <h4 class="hotel-name">{{ day.hotel.name }}</h4>
                    <p class="muted" style="margin: 6px 0 0">{{ day.hotel.address }}</p>
                    <div class="tag-row" style="margin-top: 14px">
                      <span class="soft-tag">{{ day.hotel.type }}</span>
                      <span class="soft-tag">{{ day.hotel.rating }}</span>
                      <span class="soft-tag">{{ day.hotel.distance }}</span>
                    </div>
                    <div class="hotel-price">{{ formatCurrency(day.hotel.estimated_cost) }}</div>
                  </div>
                </section>

                <section class="section-card">
                  <p class="section-eyebrow">Meals</p>
                  <h4 class="subsection-title">餐饮安排</h4>
                  <div class="meal-list">
                    <article v-for="meal in day.meals" :key="`${day.day_index}-${meal.type}-${meal.name}`" class="meal-card">
                      <div class="meal-head">
                        <strong>{{ meal.type }}</strong>
                        <span>{{ formatCurrency(meal.estimated_cost) }}</span>
                      </div>
                      <p>{{ meal.name }}</p>
                      <span class="muted">{{ meal.description || meal.address || "结合当天路线就近安排用餐" }}</span>
                    </article>
                  </div>
                </section>
              </aside>
            </div>
          </article>
        </section>

        <section id="packing" class="content-card">
          <div class="section-header">
            <div>
              <p class="section-eyebrow">Preparation</p>
              <h2 class="section-title">行前准备</h2>
            </div>
            <span class="section-hint">结合天气和路线，提前收好这些物品</span>
          </div>
          <div class="packing-grid">
            <article v-for="tip in packingTips" :key="tip" class="packing-card">
              <span class="packing-card-index">准备</span>
              <p>{{ tip }}</p>
            </article>
          </div>
        </section>
      </main>

      <aside class="result-aside">
        <div class="aside-stack">
          <section class="aside-card">
            <p class="section-eyebrow">Navigate</p>
            <h3 class="subsection-title">快速定位</h3>
            <div class="nav-stack">
              <button class="nav-chip" @click="scrollToSection('overview')">概览</button>
              <button class="nav-chip" @click="scrollToSection('map')">地图</button>
              <button class="nav-chip" @click="scrollToSection('days')">每日行程</button>
              <button class="nav-chip" @click="scrollToSection('packing')">行前准备</button>
            </div>
          </section>

          <section class="aside-card">
            <p class="section-eyebrow">Budget</p>
            <h3 class="subsection-title">预算明细</h3>
            <div class="budget-grid">
              <div class="budget-card">
                <span class="muted">景点门票</span>
                <strong>{{ formatCurrency(budget?.total_attractions) }}</strong>
              </div>
              <div class="budget-card">
                <span class="muted">酒店住宿</span>
                <strong>{{ formatCurrency(budget?.total_hotels) }}</strong>
              </div>
              <div class="budget-card">
                <span class="muted">餐饮</span>
                <strong>{{ formatCurrency(budget?.total_meals) }}</strong>
              </div>
              <div class="budget-card">
                <span class="muted">交通</span>
                <strong>{{ formatCurrency(budget?.total_transportation) }}</strong>
              </div>
            </div>
            <div class="budget-total-card">
              <span class="muted">总预算</span>
              <strong>{{ formatCurrency(budget?.total) }}</strong>
            </div>
          </section>

          <section class="aside-card">
            <p class="section-eyebrow">Weather</p>
            <h3 class="subsection-title">天气信息</h3>
            <div class="weather-list">
              <article v-for="weather in tripPlan.weather_info" :key="weather.date" class="weather-card">
                <div class="weather-visual" :class="weatherVisualClass(weather.day_weather)">
                  <span class="weather-sun"></span>
                  <span class="weather-cloud weather-cloud--one"></span>
                  <span class="weather-cloud weather-cloud--two"></span>
                  <span class="weather-drop weather-drop--one"></span>
                  <span class="weather-drop weather-drop--two"></span>
                  <span class="weather-drop weather-drop--three"></span>
                </div>
                <div class="weather-head">
                  <strong>{{ weather.date }}</strong>
                  <span>{{ weather.day_weather }}</span>
                </div>
                <div class="weather-temp-row">
                  <span class="weather-temp-pill weather-temp-pill--day">白天 {{ weather.day_temp }}°C</span>
                  <span class="weather-temp-pill weather-temp-pill--night">夜间 {{ weather.night_temp }}°C</span>
                </div>
                <div class="weather-temp-track">
                  <span class="weather-temp-fill" :style="{ width: `${weatherTemperatureWidth(weather.day_temp)}%` }"></span>
                </div>
                <p class="muted">温差 {{ weather.day_temp - weather.night_temp }}°C · {{ weatherTemperatureNote(weather.day_temp, weather.night_temp) }}</p>
                <p class="muted" style="margin-top: 6px">{{ weather.wind_direction }} {{ weather.wind_power }}</p>
              </article>
            </div>
          </section>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import AMapLoader from "@amap/amap-jsapi-loader";
import { message } from "ant-design-vue";
import html2canvas from "html2canvas";
import jsPDF from "jspdf";
import { computed, nextTick, onMounted, ref, watch } from "vue";
import { useRouter } from "vue-router";

import type { Budget, DayPlan, TripPlan } from "../types";

type PointTuple = [number, number];
type RouteMode = "walking" | "driving" | "transfer";

interface RouteLeg {
  index: number;
  fromName: string;
  toName: string;
  mode: RouteMode;
  modeLabel: string;
  distance: number;
  duration: number;
  distanceText: string;
  durationText: string;
  instructionPreview: string;
  instructions: string[];
  path: PointTuple[];
}

const STORAGE_KEY = "helloagents-trip-plan";
const router = useRouter();

const tripPlan = ref<TripPlan | null>(null);
const originalPlan = ref<TripPlan | null>(null);
const editMode = ref(false);
const selectedMapDayIndex = ref(0);
const selectedAttractionKey = ref("");
const activeRouteLegIndex = ref<number | null>(null);
const expandedRouteLegIndex = ref<number | null>(null);
const mapContainer = ref<HTMLDivElement | null>(null);
const mapReady = ref(false);
const mapStatusTitle = ref("地图预览已就绪");
const mapStatusText = ref("如果当前环境无法加载高德底图，系统也会保留可读的路线预览。");
const routeLoading = ref(false);
const routeError = ref("");
const routeCache = ref<Record<number, RouteLeg[]>>({});

let AMapRef: any = null;
let mapInstance: any = null;
let mapMarkers: any[] = [];
let routePolylines: Array<{ polyline: any; index: number }> = [];

const dayPlans = computed(() => tripPlan.value?.days ?? []);
const budget = computed<Budget | null>(() => tripPlan.value?.budget ?? null);
const packingTips = computed(() => {
  if (tripPlan.value?.packing_tips?.length) return tripPlan.value.packing_tips;
  return ["带好身份证、充电器和常用药品", "提前确认交通工具和天气变化", "为重点景点预留弹性时间"];
});
const overviewParagraphs = computed(() => splitParagraphs(tripPlan.value?.overall_suggestions || ""));
const overviewHighlights = computed(() => {
  const attractionsCount = dayPlans.value.reduce((total, day) => total + day.attractions.length, 0);
  return [
    { label: "出行时间", value: `${tripPlan.value?.start_date || "-"} 至 ${tripPlan.value?.end_date || "-"}` },
    { label: "游玩天数", value: `${dayPlans.value.length} 天` },
    { label: "景点数量", value: `${attractionsCount} 个` },
    { label: "预算总计", value: formatCurrency(budget.value?.total) },
  ];
});
const heroSummary = computed(() => {
  if (!tripPlan.value) return "";
  const firstLine = splitParagraphs(tripPlan.value.overall_suggestions)[0] || "";
  return `${firstLine} 预算约 ${formatCurrency(budget.value?.total)}，共 ${dayPlans.value.length} 天行程。`;
});
const tripFacts = computed(() => {
  const attractionsCount = dayPlans.value.reduce((total, day) => total + day.attractions.length, 0);
  return [
    { label: "出行时间", value: `${tripPlan.value?.start_date || "-"} - ${tripPlan.value?.end_date || "-"}` },
    { label: "行程天数", value: `${dayPlans.value.length} 天` },
    { label: "景点数量", value: `${attractionsCount} 个` },
    { label: "预算总计", value: formatCurrency(budget.value?.total) },
  ];
});
const cityHeroImageUrl = computed(() => {
  const plan = tripPlan.value as (TripPlan & { city_feature_image_url?: string | null }) | null;
  if (plan?.city_feature_image_url) return plan.city_feature_image_url;
  const attractionImage = plan?.days.flatMap((day) => day.attractions).find((item) => item.image_url)?.image_url;
  if (attractionImage) return attractionImage;
  return plan?.days.find((day) => day.hotel?.image_url)?.hotel?.image_url || "";
});
const cityHeroCaption = computed(() => {
  const highlight = dayPlans.value.flatMap((day) => day.attractions).find((item) => item.name.includes("博物馆") || item.name.includes("古镇") || item.name.includes("外滩") || item.name.includes("塔") || item.name.includes("城"))?.name;
  return highlight ? `主视觉自动匹配到 ${tripPlan.value?.city} 的代表地标氛围，并优先结合 ${highlight} 呈现。` : `主视觉会自动匹配 ${tripPlan.value?.city} 的代表性城市地标。`;
});
const selectedMapDay = computed<DayPlan | null>(() => {
  return dayPlans.value.find((day) => day.day_index === selectedMapDayIndex.value) ?? dayPlans.value[0] ?? null;
});
const selectedMapAttractions = computed(() => selectedMapDay.value?.attractions ?? []);
const currentMapDayLabel = computed(() => (selectedMapDay.value?.day_index ?? 0) + 1);
const currentRouteLegs = computed(() => routeCache.value[selectedMapDayIndex.value] ?? []);
const currentRouteDistance = computed(() => currentRouteLegs.value.reduce((sum, leg) => sum + leg.distance, 0));
const currentRouteDuration = computed(() => currentRouteLegs.value.reduce((sum, leg) => sum + leg.duration, 0));
const currentRouteDistanceText = computed(() => formatDistance(currentRouteDistance.value));
const currentRouteDurationText = computed(() => formatDuration(currentRouteDuration.value));
const currentRouteModeLabel = computed(() => {
  const transport = selectedMapDay.value?.transportation || "";
  if (transport.includes("打车")) return "打车路线";
  if (transport.includes("驾")) return "自驾路线";
  if (transport.includes("地铁")) return "地铁+步行";
  return "步行路线";
});

function clonePlan<T>(value: T): T { return JSON.parse(JSON.stringify(value)); }
function splitParagraphs(text: string): string[] { return text.split(/\n+/).map((item) => item.trim()).flatMap((item) => item.split(/(?<=[。！？])/)).map((item) => item.trim()).filter(Boolean); }
function formatCurrency(value: number | null | undefined): string { return `¥${Number(value || 0).toLocaleString("zh-CN")}`; }
function formatDistance(distance: number | null | undefined): string { const safeDistance = Number(distance || 0); return safeDistance >= 1000 ? `${(safeDistance / 1000).toFixed(safeDistance >= 10000 ? 0 : 1)} km` : `${Math.round(safeDistance)} m`; }
function formatDuration(duration: number | null | undefined): string { const safeDuration = Math.max(0, Number(duration || 0)); const minutes = Math.max(1, Math.round(safeDuration / 60)); if (minutes >= 60) { const hours = Math.floor(minutes / 60); const remain = minutes % 60; return remain ? `${hours} 小时 ${remain} 分钟` : `${hours} 小时`; } return `${minutes} 分钟`; }
function getWeatherSummary(dayIndex: number): string { const weather = tripPlan.value?.weather_info?.[dayIndex]; return weather ? `${weather.day_weather}，白天 ${weather.day_temp}°C，夜间 ${weather.night_temp}°C` : "天气信息待补充"; }
function buildAttractionKey(dayIndex: number, attractionIndex: number): string { return `${dayIndex}-${attractionIndex}`; }
function scrollToSection(sectionId: string) { document.getElementById(sectionId)?.scrollIntoView({ behavior: "smooth", block: "start" }); }
function weatherTemperatureWidth(dayTemp: number): number { return Math.min(100, Math.max(18, Math.round((dayTemp / 38) * 100))); }
function weatherTemperatureNote(dayTemp: number, nightTemp: number): string { const delta = dayTemp - nightTemp; if (delta >= 10) return "昼夜温差较大"; if (dayTemp >= 30) return "白天偏热"; if (nightTemp <= 10) return "夜间偏凉"; return "体感相对平稳"; }
function weatherVisualClass(weatherText: string): string {
  if (weatherText.includes("雨")) return "weather-visual--rain";
  if (weatherText.includes("云") || weatherText.includes("阴")) return "weather-visual--cloud";
  return "weather-visual--sunny";
}
function normalizePath(points: any[] | undefined): PointTuple[] { if (!Array.isArray(points)) return []; return points.map((point) => { if (!point) return null; if (Array.isArray(point) && point.length >= 2) return [Number(point[0]), Number(point[1])] as PointTuple; const longitude = Number(point.lng ?? point.longitude ?? point.KL); const latitude = Number(point.lat ?? point.latitude ?? point.kT); return Number.isFinite(longitude) && Number.isFinite(latitude) ? [longitude, latitude] as PointTuple : null; }).filter((point): point is PointTuple => Boolean(point)); }
function dedupePath(points: PointTuple[]): PointTuple[] { const result: PointTuple[] = []; let lastKey = ""; for (const point of points) { const key = `${point[0].toFixed(6)}-${point[1].toFixed(6)}`; if (key !== lastKey) { result.push(point); lastKey = key; } } return result; }
function summarizeInstructions(instructions: string[]): string { return instructions.length ? instructions.slice(0, 3).join(" → ") : "路线已生成，可点击查看地图高亮。"; }
function invalidateRouteCache(dayIndex?: number) {
  if (dayIndex === undefined) {
    routeCache.value = {};
    return;
  }
  const nextCache = { ...routeCache.value };
  delete nextCache[dayIndex];
  routeCache.value = nextCache;
}

function recalculateBudget() {
  if (!tripPlan.value) return;
  const totalAttractions = dayPlans.value.reduce((sum, day) => sum + day.attractions.reduce((daySum, attraction) => daySum + Number(attraction.ticket_price || 0), 0), 0);
  const totalHotels = dayPlans.value.reduce((sum, day) => sum + Number(day.hotel?.estimated_cost || 0), 0);
  const totalMeals = dayPlans.value.reduce((sum, day) => sum + day.meals.reduce((mealSum, meal) => mealSum + Number(meal.estimated_cost || 0), 0), 0);
  const totalTransportation = budget.value?.total_transportation || 0;
  tripPlan.value.budget = { total_attractions: totalAttractions, total_hotels: totalHotels, total_meals: totalMeals, total_transportation: totalTransportation, total: totalAttractions + totalHotels + totalMeals + totalTransportation };
}

function toggleEditMode() {
  if (!tripPlan.value) return;
  if (!editMode.value) { originalPlan.value = clonePlan(tripPlan.value); editMode.value = true; return; }
  saveChanges();
}

function moveAttraction(dayIndex: number, attractionIndex: number, offset: number) {
  const day = dayPlans.value.find((item) => item.day_index === dayIndex);
  if (!day) return;
  const targetIndex = attractionIndex + offset;
  if (targetIndex < 0 || targetIndex >= day.attractions.length) return;
  const [moved] = day.attractions.splice(attractionIndex, 1);
  day.attractions.splice(targetIndex, 0, moved);
  selectedAttractionKey.value = buildAttractionKey(dayIndex, targetIndex);
  invalidateRouteCache(dayIndex);
  if (selectedMapDayIndex.value === dayIndex) {
    void refreshEditedDay(dayIndex, targetIndex);
  }
}

function deleteAttraction(dayIndex: number, attractionIndex: number) {
  const day = dayPlans.value.find((item) => item.day_index === dayIndex);
  if (!day) return;
  day.attractions.splice(attractionIndex, 1);
  recalculateBudget();
  invalidateRouteCache(dayIndex);
  if (selectedMapDayIndex.value === dayIndex) {
    const nextSelectedIndex = Math.min(attractionIndex, Math.max(day.attractions.length - 1, 0));
    void refreshEditedDay(dayIndex, day.attractions.length ? nextSelectedIndex : null);
  }
}

function saveChanges() {
  if (!tripPlan.value) return;
  recalculateBudget();
  originalPlan.value = clonePlan(tripPlan.value);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(tripPlan.value));
  editMode.value = false;
  invalidateRouteCache();
  selectedAttractionKey.value = "";
  activeRouteLegIndex.value = null;
  expandedRouteLegIndex.value = null;
  void nextTick(() => renderCurrentMapDay());
  message.success("行程修改已保存");
}

function cancelEdit() {
  if (!originalPlan.value) return;
  tripPlan.value = clonePlan(originalPlan.value);
  editMode.value = false;
  invalidateRouteCache();
  selectedAttractionKey.value = "";
  activeRouteLegIndex.value = null;
  expandedRouteLegIndex.value = null;
  void nextTick(() => renderCurrentMapDay());
}

async function refreshEditedDay(dayIndex: number, selectedIndex: number | null) {
  invalidateRouteCache(dayIndex);
  selectedAttractionKey.value = selectedIndex === null ? "" : buildAttractionKey(dayIndex, selectedIndex);
  activeRouteLegIndex.value = selectedIndex && selectedIndex > 0 ? selectedIndex - 1 : null;
  expandedRouteLegIndex.value = null;
  await nextTick();
  await renderCurrentMapDay();
}

function selectMapDay(dayIndex: number) { selectedMapDayIndex.value = dayIndex; selectedAttractionKey.value = ""; activeRouteLegIndex.value = null; }
function focusMapDay(dayIndex: number) { selectedMapDayIndex.value = dayIndex; selectedAttractionKey.value = ""; activeRouteLegIndex.value = null; scrollToSection("map"); }
function resolvePreferredMode(transportation: string): RouteMode { if (transportation.includes("打车") || transportation.includes("驾")) return "driving"; if (transportation.includes("地铁")) return "transfer"; return "walking"; }

function focusMapAttraction(dayIndex: number, attractionIndex: number, shouldZoom = true) {
  selectedMapDayIndex.value = dayIndex;
  selectedAttractionKey.value = buildAttractionKey(dayIndex, attractionIndex);
  const attraction = dayPlans.value.find((day) => day.day_index === dayIndex)?.attractions?.[attractionIndex];
  if (!attraction || !mapInstance) return;
  if (shouldZoom) mapInstance.setZoomAndCenter(15, [attraction.location.longitude, attraction.location.latitude]);
  activeRouteLegIndex.value = attractionIndex > 0 ? attractionIndex - 1 : currentRouteLegs.value.length ? 0 : null;
  updateMarkerStyles();
  updateRouteStyles();
}

function highlightRouteLeg(index: number | null) { activeRouteLegIndex.value = index; updateRouteStyles(); }

function focusRouteLeg(index: number) {
  activeRouteLegIndex.value = index;
  const leg = currentRouteLegs.value[index];
  if (!leg || !mapInstance || !leg.path.length) return;
  mapInstance.setFitView(routePolylines.map((item) => item.polyline));
  selectedAttractionKey.value = buildAttractionKey(selectedMapDayIndex.value, index + 1);
  updateMarkerStyles();
  updateRouteStyles();
}

function toggleRouteLeg(index: number) {
  focusRouteLeg(index);
  expandedRouteLegIndex.value = expandedRouteLegIndex.value === index ? null : index;
}

async function ensureMap() {
  const mapKey = import.meta.env.VITE_AMAP_WEB_KEY;
  const securityCode = import.meta.env.VITE_AMAP_WEB_SECRET;
  if (!mapKey) { mapStatusTitle.value = "地图预览模式"; mapStatusText.value = "未配置高德 Web Key，当前展示静态路线预览。配置后会自动启用真实底图。"; mapReady.value = false; return false; }
  try {
    if (!(window as any)._AMapSecurityConfig && securityCode) (window as any)._AMapSecurityConfig = { securityJsCode: securityCode };
    if (!AMapRef) {
      AMapRef = await AMapLoader.load({ key: mapKey, version: "2.0", plugins: ["AMap.Walking", "AMap.Driving", "AMap.Transfer"] });
    }
    await nextTick();
    if (!mapContainer.value) return false;
    if (!mapInstance) mapInstance = new AMapRef.Map(mapContainer.value, { viewMode: "2D", zoom: 11, mapStyle: "amap://styles/normal", resizeEnable: true });
    mapReady.value = true;
    mapStatusTitle.value = "地图已连接";
    mapStatusText.value = "系统会根据当天交通方式渲染真实路线，并展示分段路程和预计耗时。";
    return true;
  } catch (error) {
    console.error(error);
    mapReady.value = false;
    mapStatusTitle.value = "地图暂时不可用";
    mapStatusText.value = "高德地图加载失败，页面已自动切换到可读的路线预览模式。";
    return false;
  }
}

function clearMapOverlays() {
  if (!mapInstance) return;
  if (mapMarkers.length) { mapInstance.remove(mapMarkers); mapMarkers = []; }
  if (routePolylines.length) { mapInstance.remove(routePolylines.map((item) => item.polyline)); routePolylines = []; }
}

async function searchWalking(origin: PointTuple, destination: PointTuple) {
  await new Promise((resolve) => AMapRef.plugin(["AMap.Walking"], resolve));
  return await new Promise<any>((resolve) => { const service = new AMapRef.Walking(); service.search(origin, destination, (status: string, result: any) => resolve({ status, result })); });
}

async function searchDriving(origin: PointTuple, destination: PointTuple) {
  await new Promise((resolve) => AMapRef.plugin(["AMap.Driving"], resolve));
  return await new Promise<any>((resolve) => { const service = new AMapRef.Driving({ policy: AMapRef.DrivingPolicy.LEAST_TIME }); service.search(origin, destination, (status: string, result: any) => resolve({ status, result })); });
}

async function searchTransfer(origin: PointTuple, destination: PointTuple) {
  await new Promise((resolve) => AMapRef.plugin(["AMap.Transfer"], resolve));
  return await new Promise<any>((resolve) => { const service = new AMapRef.Transfer({ city: tripPlan.value?.city || "", policy: AMapRef.TransferPolicy.LEAST_TIME }); service.search(origin, destination, (status: string, result: any) => resolve({ status, result })); });
}

function parseWalkingLeg(response: any, fromName: string, toName: string, index: number): RouteLeg | null {
  const route = response?.result?.routes?.[0];
  if (!route) return null;
  const instructions = (route.steps || []).map((step: any) => String(step.instruction || "")).filter(Boolean);
  const path = dedupePath((route.steps || []).flatMap((step: any) => normalizePath(step.path)));
  return { index, fromName, toName, mode: "walking", modeLabel: "步行", distance: Number(route.distance || 0), duration: Number(route.time || 0), distanceText: formatDistance(route.distance), durationText: formatDuration(route.time), instructionPreview: summarizeInstructions(instructions), instructions, path };
}

function parseDrivingLeg(response: any, fromName: string, toName: string, index: number, transportation: string): RouteLeg | null {
  const route = response?.result?.routes?.[0];
  if (!route) return null;
  const instructions = (route.steps || []).map((step: any) => String(step.instruction || "")).filter(Boolean);
  const path = dedupePath((route.steps || []).flatMap((step: any) => normalizePath(step.path)));
  return { index, fromName, toName, mode: "driving", modeLabel: transportation.includes("打车") ? "打车" : "自驾", distance: Number(route.distance || 0), duration: Number(route.time || 0), distanceText: formatDistance(route.distance), durationText: formatDuration(route.time), instructionPreview: summarizeInstructions(instructions), instructions, path };
}

function parseTransferLeg(response: any, fromName: string, toName: string, index: number): RouteLeg | null {
  const plan = response?.result?.plans?.[0];
  if (!plan) return null;
  const instructions = (plan.segments || []).map((segment: any) => String(segment.instruction || "")).filter(Boolean);
  const path = dedupePath(normalizePath(plan.path));
  return { index, fromName, toName, mode: "transfer", modeLabel: "地铁+步行", distance: Number(plan.distance || 0), duration: Number(plan.time || 0), distanceText: formatDistance(plan.distance), durationText: formatDuration(plan.time), instructionPreview: summarizeInstructions(instructions), instructions, path };
}

async function createRouteLeg(fromAttraction: DayPlan["attractions"][number], toAttraction: DayPlan["attractions"][number], transportation: string, index: number): Promise<RouteLeg> {
  const origin: PointTuple = [fromAttraction.location.longitude, fromAttraction.location.latitude];
  const destination: PointTuple = [toAttraction.location.longitude, toAttraction.location.latitude];
  const preferredMode = resolvePreferredMode(transportation);

  if (preferredMode === "transfer") {
    const transfer = parseTransferLeg(await searchTransfer(origin, destination), fromAttraction.name, toAttraction.name, index);
    if (transfer) return transfer;
    const walking = parseWalkingLeg(await searchWalking(origin, destination), fromAttraction.name, toAttraction.name, index);
    if (walking) return walking;
  }

  if (preferredMode === "driving") {
    const driving = parseDrivingLeg(await searchDriving(origin, destination), fromAttraction.name, toAttraction.name, index, transportation);
    if (driving) return driving;
  }

  const walking = parseWalkingLeg(await searchWalking(origin, destination), fromAttraction.name, toAttraction.name, index);
  if (walking) return walking;

  const fallbackDriving = parseDrivingLeg(await searchDriving(origin, destination), fromAttraction.name, toAttraction.name, index, transportation);
  if (fallbackDriving) return fallbackDriving;

  return {
    index,
    fromName: fromAttraction.name,
    toName: toAttraction.name,
    mode: preferredMode === "transfer" ? "walking" : preferredMode,
    modeLabel: preferredMode === "transfer" ? "步行" : preferredMode === "driving" ? "驾车" : "步行",
    distance: 0,
    duration: 0,
    distanceText: "待补充",
    durationText: "待补充",
    instructionPreview: "当前路段暂未获取到详细路线，已保留景点联动。",
    instructions: [],
    path: [origin, destination],
  };
}

async function buildDayRoutes(day: DayPlan): Promise<RouteLeg[]> {
  if (day.attractions.length < 2) return [];
  const legs: RouteLeg[] = [];
  for (let index = 0; index < day.attractions.length - 1; index += 1) {
    legs.push(await createRouteLeg(day.attractions[index], day.attractions[index + 1], day.transportation, index));
  }
  return legs;
}

async function ensureRouteData(day: DayPlan | null) {
  if (!day) return;
  if (routeCache.value[day.day_index]) return;
  routeLoading.value = true;
  routeError.value = "";
  try {
    routeCache.value[day.day_index] = await buildDayRoutes(day);
  } catch (error) {
    console.error(error);
    routeError.value = "当前日程的详细路线暂时获取失败，已保留地图定位和景点联动。";
    routeCache.value[day.day_index] = [];
  } finally {
    routeLoading.value = false;
  }
}

function createMarkerContent(index: number, active: boolean): string {
  return `<div class="map-pin${active ? " active" : ""}"><span>${index + 1}</span></div>`;
}

function updateMarkerStyles() {
  mapMarkers.forEach((marker, index) => {
    const active = selectedAttractionKey.value === buildAttractionKey(selectedMapDayIndex.value, index);
    marker.setContent(createMarkerContent(index, active));
  });
}

function updateRouteStyles() {
  routePolylines.forEach((item) => {
    const active = activeRouteLegIndex.value === item.index;
    item.polyline.setOptions({ strokeColor: active ? "#d97706" : "#0f4c5c", strokeWeight: active ? 8 : 5, strokeOpacity: active ? 0.96 : 0.76, zIndex: active ? 120 : 90 });
  });
}

async function renderCurrentMapDay() {
  const day = selectedMapDay.value;
  if (!day || !selectedMapAttractions.value.length) return;
  const available = await ensureMap();
  await ensureRouteData(day);
  if (!available || !mapInstance || !AMapRef) return;

  clearMapOverlays();

  mapMarkers = selectedMapAttractions.value.map((item, index) => {
    const marker = new AMapRef.Marker({
      position: [item.location.longitude, item.location.latitude],
      title: item.name,
      content: createMarkerContent(index, selectedAttractionKey.value === buildAttractionKey(selectedMapDayIndex.value, index)),
      offset: new AMapRef.Pixel(-18, -18),
    });
    marker.on("click", () => focusMapAttraction(selectedMapDayIndex.value, index, true));
    return marker;
  });

  mapInstance.add(mapMarkers);

  routePolylines = currentRouteLegs.value.filter((leg) => leg.path.length > 1).map((leg) => {
    const polyline = new AMapRef.Polyline({
      path: leg.path,
      strokeColor: activeRouteLegIndex.value === leg.index ? "#d97706" : "#0f4c5c",
      strokeWeight: activeRouteLegIndex.value === leg.index ? 8 : 5,
      strokeOpacity: activeRouteLegIndex.value === leg.index ? 0.96 : 0.76,
      lineJoin: "round",
      lineCap: "round",
      showDir: true,
      zIndex: activeRouteLegIndex.value === leg.index ? 120 : 90,
    });
    polyline.on("mouseover", () => highlightRouteLeg(leg.index));
    polyline.on("mouseout", () => highlightRouteLeg(null));
    polyline.on("click", () => focusRouteLeg(leg.index));
    mapInstance.add(polyline);
    return { polyline, index: leg.index };
  });

  const fitTargets = [...mapMarkers, ...routePolylines.map((item) => item.polyline)];
  if (fitTargets.length) mapInstance.setFitView(fitTargets, false, [70, 70, 70, 70]);

  updateMarkerStyles();
  updateRouteStyles();
}

async function exportAsImage() {
  const container = document.getElementById("trip-plan-content");
  if (!container) return;
  const canvas = await html2canvas(container, { useCORS: true, backgroundColor: "#f8f5ef", scale: 2, windowWidth: document.documentElement.scrollWidth });
  const link = document.createElement("a");
  link.download = `${tripPlan.value?.city || "trip-plan"}-travel-plan.png`;
  link.href = canvas.toDataURL("image/png");
  link.click();
}

async function exportAsPDF() {
  const container = document.getElementById("trip-plan-content");
  if (!container) return;
  const canvas = await html2canvas(container, { useCORS: true, backgroundColor: "#f8f5ef", scale: 2, windowWidth: document.documentElement.scrollWidth });
  const imageData = canvas.toDataURL("image/png");
  const pdf = new jsPDF("p", "mm", "a4");
  const pageWidth = 210;
  const pageHeight = 297;
  const imageWidth = pageWidth;
  const imageHeight = (canvas.height * imageWidth) / canvas.width;
  let heightLeft = imageHeight;
  let position = 0;
  pdf.addImage(imageData, "PNG", 0, position, imageWidth, imageHeight);
  heightLeft -= pageHeight;
  while (heightLeft > 0) { position = heightLeft - imageHeight; pdf.addPage(); pdf.addImage(imageData, "PNG", 0, position, imageWidth, imageHeight); heightLeft -= pageHeight; }
  pdf.save(`${tripPlan.value?.city || "trip-plan"}-travel-plan.pdf`);
}

function loadTripPlan() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return;
  try {
    tripPlan.value = JSON.parse(raw) as TripPlan;
    originalPlan.value = clonePlan(tripPlan.value);
    selectedMapDayIndex.value = tripPlan.value.days?.[0]?.day_index ?? 0;
  } catch (error) {
    console.error(error);
    message.error("旅行计划读取失败，请重新生成");
  }
}

function goHome() { void router.push("/"); }

watch(selectedMapDayIndex, async () => { activeRouteLegIndex.value = null; expandedRouteLegIndex.value = null; await nextTick(); await renderCurrentMapDay(); });
watch(selectedAttractionKey, () => { updateMarkerStyles(); });
watch(activeRouteLegIndex, () => { updateRouteStyles(); });

onMounted(async () => {
  loadTripPlan();
  await nextTick();
  await renderCurrentMapDay();
});
</script>
