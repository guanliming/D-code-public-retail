<template>
  <div class="transactions-page">
    <div class="page-header">
      <div class="filter-bar">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          @change="loadTransactions"
          style="width: 260px"
        />
      </div>
    </div>

    <div class="page-body">
      <el-table :data="transactions" stripe v-loading="loading" class="trans-table">
        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="expand-items">
              <el-table :data="row.items" size="small">
                <el-table-column prop="product_name" label="商品" min-width="140" />
                <el-table-column prop="barcode" label="条码" min-width="130" />
                <el-table-column prop="quantity" label="数量" min-width="70" align="center" />
                <el-table-column label="单价" min-width="85" align="right">
                  <template #default="{ row: item }">¥{{ (item.unit_price || 0).toFixed(2) }}</template>
                </el-table-column>
                <el-table-column label="小计" min-width="90" align="right">
                  <template #default="{ row: item }">
                    <span class="text-red">¥{{ (item.subtotal || 0).toFixed(2) }}</span>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="transaction_no" label="单号" min-width="200" show-overflow-tooltip />
        <el-table-column prop="created_at" label="时间" min-width="160">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="金额" min-width="100" align="right">
          <template #default="{ row }">
            <span class="amount">¥{{ (row.total_amount || 0).toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="支付方式" min-width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="payMap[row.payment_method]?.type">
              {{ payMap[row.payment_method]?.label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="cashier" label="收银员" min-width="90" />
        <el-table-column label="商品数" min-width="75" align="center">
          <template #default="{ row }">{{ row.items.length }}</template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="total > 20"
        class="pagination"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="20"
        v-model:current-page="page"
        @current-change="loadTransactions"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../utils/api'

const transactions = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)
const dateRange = ref(null)

const payMap = {
  cash: { label: '现金', type: 'info' },
  wechat: { label: '微信', type: 'success' },
  alipay: { label: '支付宝', type: 'primary' }
}

async function loadTransactions() {
  loading.value = true
  try {
    const params = { page: page.value, per_page: 20 }
    if (dateRange.value) {
      params.date_from = dateRange.value[0]
      params.date_to = dateRange.value[1]
    }
    const res = await api.get('/cashier/transactions', { params })
    transactions.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function formatTime(iso) {
  if (!iso) return ''
  return iso.replace('T', ' ').slice(0, 19)
}

onMounted(() => loadTransactions())
</script>

<style scoped lang="scss">
.transactions-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
}

.page-header {
  margin-bottom: 16px;
}

.page-body {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;

  .trans-table { flex: 1; }

  .amount {
    color: #f56c6c;
    font-weight: 600;
    font-size: 15px;
  }

  .pagination {
    margin-top: 16px;
    justify-content: flex-end;
  }
}

.expand-items {
  padding: 12px 48px;
}

.text-red { color: #f56c6c; font-weight: 600; }
</style>
