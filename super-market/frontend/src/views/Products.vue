<template>
  <div class="products-page">
    <div class="page-header">
      <div class="header-left">
        <el-input
          v-model="keyword"
          placeholder="搜索商品名称/条码"
          clearable
          style="width: 260px"
          @keyup.enter="loadProducts"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="category" placeholder="全部分类" clearable style="width: 140px" @change="loadProducts">
          <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
        </el-select>
      </div>
      <div class="header-right">
        <el-button type="success" @click="importVisible = true">
          <el-icon><Upload /></el-icon>批量导入
        </el-button>
        <el-button type="primary" @click="openAdd">
          <el-icon><Plus /></el-icon>添加商品
        </el-button>
      </div>
    </div>

    <div class="page-body">
      <el-table :data="products" stripe v-loading="loading" class="product-table">
        <el-table-column prop="barcode" label="条形码" min-width="130" show-overflow-tooltip />
        <el-table-column prop="name" label="商品名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" min-width="90" />
        <el-table-column label="单位换算" min-width="130">
          <template #default="{ row }">
            <span>1{{ row.purchase_unit }} = {{ row.conversion_rate }}{{ row.sell_unit }}</span>
          </template>
        </el-table-column>
        <el-table-column label="进货价" min-width="85" align="right">
          <template #default="{ row }">¥{{ (row.purchase_price || 0).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="售价" min-width="85" align="right">
          <template #default="{ row }">
            <span class="price">¥{{ (row.sell_price || 0).toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="库存" min-width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.stock_quantity <= row.min_stock ? 'danger' : 'success'" size="small">
              {{ row.stock_quantity }} {{ row.sell_unit }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除该商品？" @confirm="deleteProduct(row.id)">
              <template #reference>
                <el-button type="danger" link size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="total > perPage"
        class="pagination"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="perPage"
        v-model:current-page="page"
        @current-change="loadProducts"
      />
    </div>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="formVisible" :title="editingId ? '编辑商品' : '添加商品'" width="60%">
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="85px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="条形码" prop="barcode">
              <el-input v-model="form.barcode" :disabled="!!editingId" placeholder="扫码或手动输入" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品名称" prop="name">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="分类">
              <el-input v-model="form.category" placeholder="如：饮料、零食" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="售价" prop="sell_price">
              <el-input-number v-model="form.sell_price" :min="0" :precision="2" :step="0.5" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="进货单位">
              <el-input v-model="form.purchase_unit" placeholder="箱" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="销售单位">
              <el-input v-model="form.sell_unit" placeholder="瓶" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="换算比例">
              <el-input-number v-model="form.conversion_rate" :min="1" :step="1" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="进货价">
              <el-input-number v-model="form.purchase_price" :min="0" :precision="2" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最低库存">
              <el-input-number v-model="form.min_stock" :min="0" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- Import Dialog -->
    <el-dialog v-model="importVisible" title="批量导入商品" width="500px">
      <div class="import-content">
        <el-alert type="info" :closable="false" class="import-tip">
          <p>请上传 Excel (.xlsx) 或 CSV 文件，必须包含以下列：</p>
          <p><strong>必填：</strong>条形码、商品名称</p>
          <p><strong>可选：</strong>分类、进货单位、销售单位、换算比例、进货价、售价、库存、最低库存</p>
        </el-alert>
        <el-upload
          ref="uploadRef"
          action="/api/products/import"
          :headers="{ Authorization: 'Bearer ' + token }"
          :on-success="handleImportSuccess"
          :on-error="handleImportError"
          :before-upload="beforeUpload"
          accept=".xlsx,.xls,.csv"
          :auto-upload="false"
          :limit="1"
          drag
        >
          <el-icon :size="40"><UploadFilled /></el-icon>
          <div>拖拽文件到此处或 <em>点击上传</em></div>
        </el-upload>
      </div>
      <template #footer>
        <el-button @click="importVisible = false">取消</el-button>
        <el-button type="primary" @click="submitUpload">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const keyword = ref('')
const category = ref('')
const categories = ref([])
const products = ref([])
const loading = ref(false)
const page = ref(1)
const perPage = 20
const total = ref(0)

const formVisible = ref(false)
const importVisible = ref(false)
const editingId = ref(null)
const saving = ref(false)
const formRef = ref(null)
const uploadRef = ref(null)
const token = localStorage.getItem('token')

const form = reactive({
  barcode: '', name: '', category: '',
  purchase_unit: '箱', sell_unit: '瓶', conversion_rate: 1,
  purchase_price: 0, sell_price: 0, min_stock: 0
})

const formRules = {
  barcode: [{ required: true, message: '请输入条形码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  sell_price: [{ required: true, message: '请输入售价', trigger: 'blur' }]
}

async function loadProducts() {
  loading.value = true
  try {
    const res = await api.get('/products', {
      params: { page: page.value, per_page: perPage, keyword: keyword.value, category: category.value }
    })
    products.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

async function loadCategories() {
  try {
    categories.value = await api.get('/products/categories')
  } catch {}
}

function openAdd() {
  editingId.value = null
  Object.assign(form, {
    barcode: '', name: '', category: '',
    purchase_unit: '箱', sell_unit: '瓶', conversion_rate: 1,
    purchase_price: 0, sell_price: 0, min_stock: 0
  })
  formVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  Object.assign(form, {
    barcode: row.barcode, name: row.name, category: row.category,
    purchase_unit: row.purchase_unit, sell_unit: row.sell_unit,
    conversion_rate: row.conversion_rate, purchase_price: row.purchase_price,
    sell_price: row.sell_price, min_stock: row.min_stock
  })
  formVisible.value = true
}

async function handleSave() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    if (editingId.value) {
      await api.put(`/products/${editingId.value}`, form)
      ElMessage.success('修改成功')
    } else {
      await api.post('/products', form)
      ElMessage.success('添加成功')
    }
    formVisible.value = false
    loadProducts()
    loadCategories()
  } finally {
    saving.value = false
  }
}

async function deleteProduct(id) {
  await api.delete(`/products/${id}`)
  ElMessage.success('已删除')
  loadProducts()
}

function beforeUpload(file) {
  const valid = /\.(xlsx|xls|csv)$/i.test(file.name)
  if (!valid) ElMessage.error('仅支持 Excel 或 CSV 文件')
  return valid
}

function submitUpload() {
  uploadRef.value.submit()
}

function handleImportSuccess(res) {
  ElMessage.success(res.message)
  importVisible.value = false
  loadProducts()
  loadCategories()
}

function handleImportError() {
  ElMessage.error('导入失败')
}

onMounted(() => {
  loadProducts()
  loadCategories()
})
</script>

<style scoped lang="scss">
.products-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;

  .header-left {
    display: flex;
    gap: 12px;
  }
}

.page-body {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;

  .product-table {
    flex: 1;
  }

  .price {
    color: #f56c6c;
    font-weight: 600;
  }

  .pagination {
    margin-top: 16px;
    justify-content: flex-end;
  }
}

.import-content {
  .import-tip {
    margin-bottom: 16px;
    p { margin: 2px 0; font-size: 13px; }
  }
}
</style>
