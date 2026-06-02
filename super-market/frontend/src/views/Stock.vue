<template>
  <div class="stock-page">
    <div class="page-header">
      <el-radio-group v-model="activeTab" size="default">
        <el-radio-button value="in">进货入库</el-radio-button>
        <el-radio-button value="records">出入库记录</el-radio-button>
      </el-radio-group>
    </div>

    <!-- Stock In Form -->
    <div v-if="activeTab === 'in'" class="stock-in-section">
      <div class="stock-form-card">
        <h3>进货入库</h3>
        <el-form :model="stockForm" :rules="stockRules" ref="stockFormRef" label-width="80px">
          <el-form-item label="商品" prop="product_id">
            <el-select
              v-model="stockForm.product_id"
              filterable
              remote
              :remote-method="searchProducts"
              placeholder="输入条码或名称搜索商品"
              style="width: 100%"
              @change="onProductSelect"
            >
              <el-option
                v-for="p in productOptions"
                :key="p.id"
                :label="`${p.name} (${p.barcode})`"
                :value="p.id"
              />
            </el-select>
          </el-form-item>
          <el-row :gutter="16" v-if="selectedProduct">
            <el-col :span="8">
              <el-form-item label="进货数量" prop="quantity">
                <el-input-number v-model="stockForm.quantity" :min="1" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="进货单位">
                <el-input :model-value="selectedProduct.purchase_unit" disabled />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="进货单价">
                <el-input-number v-model="stockForm.unit_price" :min="0" :precision="2" style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>
          <div v-if="selectedProduct" class="conversion-hint">
            <el-icon><InfoFilled /></el-icon>
            换算: {{ stockForm.quantity }} {{ selectedProduct.purchase_unit }}
            = {{ stockForm.quantity * selectedProduct.conversion_rate }} {{ selectedProduct.sell_unit }}
            | 进货总价: ¥{{ (stockForm.quantity * stockForm.unit_price).toFixed(2) }}
          </div>
          <el-form-item label="备注">
            <el-input v-model="stockForm.note" placeholder="可选" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="stockLoading" @click="handleStockIn">确认入库</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>

    <!-- Records -->
    <div v-else class="records-section">
      <div class="filter-bar">
        <el-select v-model="filterType" placeholder="全部类型" clearable style="width:120px" @change="loadRecords">
          <el-option label="进货" value="in" />
          <el-option label="退货" value="out" />
          <el-option label="调整" value="adjust" />
        </el-select>
      </div>
      <el-table :data="records" stripe v-loading="recordsLoading" class="records-table">
        <el-table-column prop="created_at" label="时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="类型" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="typeMap[row.type]?.type" size="small">{{ typeMap[row.type]?.label }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="product_name" label="商品" min-width="150" show-overflow-tooltip />
        <el-table-column prop="product_barcode" label="条码" width="130" />
        <el-table-column label="数量" width="120">
          <template #default="{ row }">{{ row.quantity }} {{ row.unit }}</template>
        </el-table-column>
        <el-table-column label="换算后" width="120">
          <template #default="{ row }">
            <span :class="{ 'text-green': row.converted_quantity > 0, 'text-red': row.converted_quantity < 0 }">
              {{ row.converted_quantity > 0 ? '+' : '' }}{{ row.converted_quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="金额" width="100" align="right">
          <template #default="{ row }">¥{{ (row.total_price || 0).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="operator" label="操作人" width="90" />
        <el-table-column prop="note" label="备注" min-width="120" show-overflow-tooltip />
      </el-table>
      <el-pagination
        v-if="recordsTotal > 50"
        class="pagination"
        layout="total, prev, pager, next"
        :total="recordsTotal"
        :page-size="50"
        v-model:current-page="recordsPage"
        @current-change="loadRecords"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const activeTab = ref('in')
const stockFormRef = ref(null)
const stockLoading = ref(false)
const productOptions = ref([])
const selectedProduct = ref(null)

const stockForm = reactive({
  product_id: null,
  quantity: 1,
  unit_price: 0,
  note: ''
})

const stockRules = {
  product_id: [{ required: true, message: '请选择商品', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }]
}

const filterType = ref('')
const records = ref([])
const recordsLoading = ref(false)
const recordsPage = ref(1)
const recordsTotal = ref(0)

const typeMap = {
  in: { label: '进货', type: 'success' },
  out: { label: '退货', type: 'warning' },
  adjust: { label: '调整', type: 'info' }
}

async function searchProducts(query) {
  if (!query) return
  try {
    const res = await api.get('/products', { params: { keyword: query, per_page: 20 } })
    productOptions.value = res.items
  } catch {}
}

function onProductSelect(id) {
  const p = productOptions.value.find(x => x.id === id)
  selectedProduct.value = p
  if (p) stockForm.unit_price = p.purchase_price
}

async function handleStockIn() {
  const valid = await stockFormRef.value.validate().catch(() => false)
  if (!valid) return

  stockLoading.value = true
  try {
    await api.post('/stock/in', stockForm)
    ElMessage.success('入库成功')
    stockForm.product_id = null
    stockForm.quantity = 1
    stockForm.unit_price = 0
    stockForm.note = ''
    selectedProduct.value = null
  } finally {
    stockLoading.value = false
  }
}

async function loadRecords() {
  recordsLoading.value = true
  try {
    const res = await api.get('/stock/records', {
      params: { page: recordsPage.value, per_page: 50, type: filterType.value }
    })
    records.value = res.items
    recordsTotal.value = res.total
  } finally {
    recordsLoading.value = false
  }
}

function formatTime(iso) {
  if (!iso) return ''
  return iso.replace('T', ' ').slice(0, 19)
}

onMounted(() => {
  loadRecords()
})
</script>

<style scoped lang="scss">
.stock-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: calc(100vh - 100px);
}

.stock-form-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  max-width: 700px;

  h3 {
    margin-bottom: 20px;
    font-size: 16px;
    color: #303133;
  }
}

.conversion-hint {
  background: #f0f9ff;
  border-radius: 8px;
  padding: 10px 16px;
  margin-bottom: 16px;
  font-size: 13px;
  color: #409eff;
  display: flex;
  align-items: center;
  gap: 6px;
}

.records-section {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;

  .filter-bar {
    margin-bottom: 16px;
  }

  .records-table { flex: 1; }

  .pagination {
    margin-top: 16px;
    justify-content: flex-end;
  }
}

.text-green { color: #67c23a; font-weight: 600; }
.text-red { color: #f56c6c; font-weight: 600; }
</style>
