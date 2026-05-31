<template>
  <div class="dashboard-page">
    <div class="stats-grid">
      <div class="stat-card today">
        <div class="stat-icon"><el-icon :size="28"><Coin /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">¥{{ summary.today_sales?.toFixed(2) || '0.00' }}</div>
          <div class="stat-label">今日收入</div>
        </div>
        <div class="stat-extra">{{ summary.today_count || 0 }} 笔订单</div>
      </div>
      <div class="stat-card week">
        <div class="stat-icon"><el-icon :size="28"><TrendCharts /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">¥{{ summary.week_sales?.toFixed(2) || '0.00' }}</div>
          <div class="stat-label">本周收入</div>
        </div>
      </div>
      <div class="stat-card month">
        <div class="stat-icon"><el-icon :size="28"><Calendar /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">¥{{ summary.month_sales?.toFixed(2) || '0.00' }}</div>
          <div class="stat-label">本月收入</div>
        </div>
      </div>
      <div class="stat-card total">
        <div class="stat-icon"><el-icon :size="28"><DataAnalysis /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">¥{{ summary.total_sales?.toFixed(2) || '0.00' }}</div>
          <div class="stat-label">累计总收入</div>
        </div>
      </div>
    </div>

    <div class="info-row">
      <div class="info-card">
        <h3>
          <el-icon><Goods /></el-icon> 商品概况
        </h3>
        <div class="info-items">
          <div class="info-item">
            <span class="info-label">在售商品</span>
            <span class="info-value">{{ summary.total_products || 0 }} 种</span>
          </div>
          <div class="info-item warning">
            <span class="info-label">库存预警</span>
            <span class="info-value">{{ summary.low_stock || 0 }} 种</span>
          </div>
        </div>
      </div>

      <div class="info-card chart-card">
        <h3>
          <el-icon><TrendCharts /></el-icon> 近7天销售趋势
        </h3>
        <div class="chart-area">
          <div class="bar-chart">
            <div
              v-for="day in summary.daily_sales || []"
              :key="day.date"
              class="bar-item"
            >
              <div class="bar-wrapper">
                <div class="bar" :style="{ height: barHeight(day.amount) + '%' }"></div>
              </div>
              <div class="bar-label">{{ day.date }}</div>
              <div class="bar-value">{{ day.amount > 0 ? '¥' + day.amount : '' }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../utils/api'

const summary = ref({})

const maxSales = computed(() => {
  const daily = summary.value.daily_sales || []
  return Math.max(...daily.map(d => d.amount), 1)
})

function barHeight(amount) {
  return Math.max((amount / maxSales.value) * 100, 2)
}

async function loadSummary() {
  try {
    summary.value = await api.get('/cashier/summary')
  } catch {}
}

onMounted(() => loadSummary())
</script>

<style scoped lang="scss">
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;

  .stat-card {
    background: #fff;
    border-radius: 14px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    position: relative;
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
    }

    &.today::before { background: linear-gradient(90deg, #667eea, #764ba2); }
    &.week::before { background: linear-gradient(90deg, #f093fb, #f5576c); }
    &.month::before { background: linear-gradient(90deg, #4facfe, #00f2fe); }
    &.total::before { background: linear-gradient(90deg, #43e97b, #38f9d7); }

    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
    }

    &.today .stat-icon { background: linear-gradient(135deg, #667eea, #764ba2); }
    &.week .stat-icon { background: linear-gradient(135deg, #f093fb, #f5576c); }
    &.month .stat-icon { background: linear-gradient(135deg, #4facfe, #00f2fe); }
    &.total .stat-icon { background: linear-gradient(135deg, #43e97b, #38f9d7); }

    .stat-value {
      font-size: 24px;
      font-weight: 700;
      color: #303133;
    }

    .stat-label {
      font-size: 13px;
      color: #909399;
    }

    .stat-extra {
      font-size: 12px;
      color: #c0c4cc;
    }
  }
}

.info-row {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 16px;

  .info-card {
    background: #fff;
    border-radius: 14px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

    h3 {
      font-size: 15px;
      color: #303133;
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .info-items {
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .info-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 16px;
      background: #f5f7fa;
      border-radius: 8px;

      .info-label { font-size: 14px; color: #606266; }
      .info-value { font-size: 18px; font-weight: 600; color: #303133; }

      &.warning {
        background: #fff3f3;
        .info-value { color: #f56c6c; }
      }
    }
  }

  .chart-card {
    .chart-area {
      height: 200px;
      display: flex;
      align-items: flex-end;
    }

    .bar-chart {
      display: flex;
      align-items: flex-end;
      justify-content: space-around;
      width: 100%;
      height: 100%;
      padding-bottom: 30px;
      position: relative;
    }

    .bar-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      flex: 1;
      height: 100%;
      position: relative;

      .bar-wrapper {
        flex: 1;
        width: 100%;
        display: flex;
        align-items: flex-end;
        justify-content: center;
      }

      .bar {
        width: 32px;
        background: linear-gradient(180deg, #667eea, #764ba2);
        border-radius: 6px 6px 0 0;
        transition: height 0.5s ease;
        min-height: 4px;
      }

      .bar-label {
        font-size: 11px;
        color: #909399;
        margin-top: 8px;
        position: absolute;
        bottom: 0;
      }

      .bar-value {
        font-size: 10px;
        color: #667eea;
        position: absolute;
        bottom: 16px;
        white-space: nowrap;
      }
    }
  }
}
</style>
