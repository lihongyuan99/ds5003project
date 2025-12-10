<template>
  <div class="dashboard-shell">
    <el-row :gutter="20" class="summary-row">
      <el-col :span="6" v-for="item in summaryCards" :key="item.key">
        <el-card shadow="hover">
          <div class="card-title">{{ item.label }}</div>
          <el-statistic :value="item.value" />
        </el-card>
      </el-col>
      <el-col :span="6" :key="fourthMetric.key">
        <el-card shadow="hover">
          <div class="card-title metric-icon">
            <el-icon><component :is="fourthMetric.icon" /></el-icon>
            <span>{{ fourthMetric.label }}</span>
          </div>
          <el-statistic :value="fourthMetric.value" :value-style="{ color: fourthMetric.color }" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <div class="card-title">7-Day Booking Trend</div>
          <v-chart :option="trendOptions" autoresize style="height: 320px" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <div class="card-title">Booking Status Distribution</div>
          <v-chart :option="pieOptions" autoresize style="height: 320px" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <div class="card-title">Top 5 Popular Venues</div>
          <v-chart :option="barOptions" autoresize style="height: 320px" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <div class="card-title with-icon">
            <el-icon><Box /></el-icon>
            <span>Real-time Resource Monitor</span>
          </div>
          <el-table :data="stats.resource_monitor" border size="small" style="width: 100%" empty-text="No data">
            <el-table-column prop="name" label="Resource Name" min-width="180" />
            <el-table-column prop="total" label="Total Stock" width="120" align="center" />
            <el-table-column label="Currently In Use" width="140" align="center">
              <template #default="{ row }">
                <span :class="['inuse-badge', row.in_use > 0 ? 'inuse-hot' : '']">
                  {{ row.in_use }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="Availability Status" min-width="220">
              <template #default="{ row }">
                <el-progress
                  :percentage="calcPercent(row)"
                  :status="calcStatus(row)"
                  :stroke-width="12"
                  :format="() => `${row.remaining} / ${row.total} left`"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, reactive, computed } from "vue";
import axios from "axios";
import { ElMessage } from "element-plus";
import VChart from "vue-echarts";
import { use } from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { LineChart, BarChart, PieChart } from "echarts/charts";
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  DatasetComponent,
} from "echarts/components";
import { Box, User, Timer } from "@element-plus/icons-vue";

use([
  CanvasRenderer,
  LineChart,
  BarChart,
  PieChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  DatasetComponent,
]);

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
  timeout: 8000,
});

const stats = reactive({
  summary: {
    total_events: 0,
    today_events: 0,
    pending_events: 0,
    active_users: 0,
  },
  trend_7_days: { dates: [], counts: [] },
  status_pie: [],
  top_venues_bar: { names: [], counts: [] },
  resource_monitor: [],
});

const trendOptions = reactive({
  tooltip: { trigger: "axis" },
  grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
  xAxis: { type: "category", data: [] },
  yAxis: { type: "value", name: "Bookings" },
  series: [
    {
      name: "Bookings",
      type: "line",
      smooth: true,
      areaStyle: { color: "rgba(59,130,246,0.1)" },
      lineStyle: { color: "#3b82f6" },
      data: [],
    },
  ],
});

const pieOptions = reactive({
  tooltip: { trigger: "item" },
  legend: { orient: "horizontal", top: "top" },
  series: [
    {
      name: "Status",
      type: "pie",
      radius: ["30%", "60%"],
      center: ["50%", "55%"],
      avoidLabelOverlap: false,
      label: { show: true, formatter: "{b}: {d}%" },
      data: [],
    },
  ],
});

const barOptions = reactive({
  tooltip: { trigger: "axis" },
  grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
  xAxis: {
    type: "category",
    data: [],
    axisLabel: { interval: 0 },
  },
  yAxis: { type: "value", name: "Bookings" },
  series: [
    {
      type: "bar",
      data: [],
      itemStyle: { color: "#10b981" },
      barWidth: "40%",
    },
  ],
});

const summaryCards = computed(() => [
  { key: "total", label: "Total Bookings", value: stats.summary.total_events || 0 },
  { key: "today", label: "Events Today", value: stats.summary.today_events || 0 },
  { key: "pending", label: "Pending Approval", value: stats.summary.pending_events || 0 },
]);

const fourthMetric = computed(() => {
  if (stats.summary.active_users !== undefined && stats.summary.active_users !== null) {
    return {
      key: "active",
      label: "Active Users",
      value: stats.summary.active_users,
      icon: User,
      color: "#3b82f6",
    };
  }
  return {
    key: "upcoming",
    label: "Upcoming Events",
    value: stats.summary.upcoming_events || 0,
    icon: Timer,
    color: "#e6a23c",
  };
});

const calcPercent = (row) => {
  if (!row || !row.total) return 0;
  const remaining = row.remaining ?? row.total - (row.in_use || 0);
  return Math.max(0, Math.round((remaining / row.total) * 100));
};

const calcStatus = (row) => {
  const pct = calcPercent(row);
  if (pct < 20) return "exception";
  if (pct > 50) return "success";
  return "";
};

const setAuthHeader = () => {
  const token = localStorage.getItem("token");
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
  } else {
    delete api.defaults.headers.common.Authorization;
  }
};

const applyStatsToCharts = () => {
  trendOptions.xAxis.data = stats.trend_7_days.dates || [];
  trendOptions.series[0].data = stats.trend_7_days.counts || [];

  pieOptions.series[0].data = stats.status_pie || [];

  barOptions.xAxis.data = stats.top_venues_bar.names || [];
  barOptions.series[0].data = stats.top_venues_bar.counts || [];
};

const fetchStats = async () => {
  setAuthHeader();
  try {
    const { data } = await api.get("/api/stats");
    stats.summary = data.summary || stats.summary;
    stats.trend_7_days = data.trend_7_days || stats.trend_7_days;
    stats.status_pie = data.status_pie || [];
    stats.top_venues_bar = data.top_venues_bar || stats.top_venues_bar;
    stats.resource_monitor = data.resource_monitor || [];
    applyStatsToCharts();
  } catch (error) {
    ElMessage.error("Failed to load stats");
  }
};

const handleStatsRefresh = () => fetchStats();

onMounted(() => {
  fetchStats();
  window.addEventListener("stats-refresh", handleStatsRefresh);
});

onUnmounted(() => {
  window.removeEventListener("stats-refresh", handleStatsRefresh);
});
</script>

<style scoped>
.dashboard-shell {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-title {
  font-weight: 700;
  margin-bottom: 8px;
}

.metric-icon {
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-title.with-icon {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-row {
  margin-bottom: 4px;
}

.chart-row {
  margin-bottom: 4px;
}

.inuse-badge {
  display: inline-block;
  min-width: 26px;
  padding: 3px 8px;
  border-radius: 12px;
  background: #e5e7eb;
  color: #111827;
  font-weight: 700;
}

.inuse-hot {
  background: #fee2e2;
  color: #b91c1c;
}
</style>
