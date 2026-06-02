<template>
  <div class="cashier-page">
    <div class="cashier-left">
      <div class="scan-area">
        <el-input
          ref="barcodeInput"
          v-model="barcode"
          placeholder="扫描条形码 / 输入商品编码后回车"
          size="large"
          clearable
          @keyup.enter="handleScan"
          class="scan-input"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleScan" type="primary">查找</el-button>
          </template>
        </el-input>
      </div>

      <div class="cart-area">
        <el-table
          :data="cart"
          stripe
          class="cart-table"
          empty-text="购物车为空，请扫码添加商品"
        >
          <el-table-column type="index" width="45" label="#" />
          <el-table-column prop="name" label="商品名称" min-width="160" show-overflow-tooltip />
          <el-table-column prop="barcode" label="条码" min-width="130" show-overflow-tooltip />
          <el-table-column label="单价" min-width="80" align="right">
            <template #default="{ row }">¥{{ (row.sell_price || 0).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="数量" min-width="120" align="center">
            <template #default="{ row, $index }">
              <el-input-number
                v-model="row.quantity"
                :min="1"
                :max="row.stock_quantity || 9999"
                size="small"
                controls-position="right"
                @change="updateSubtotal($index)"
              />
            </template>
          </el-table-column>
          <el-table-column label="小计" min-width="90" align="right">
            <template #default="{ row }">
              <span class="subtotal">¥{{ (row.subtotal || 0).toFixed(2) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="" width="50" align="center">
            <template #default="{ $index }">
              <el-button type="danger" link size="small" @click="removeItem($index)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <div class="cashier-right">
      <div class="total-area">
        <div class="total-label">应收金额</div>
        <div class="total-amount">¥{{ totalAmount.toFixed(2) }}</div>
        <div class="item-count">共 {{ cart.length }} 件商品</div>
      </div>

      <div class="payment-area">
        <div class="payment-label">支付方式</div>
        <div class="payment-methods">
          <div
            v-for="m in paymentMethods"
            :key="m.value"
            class="payment-item"
            :class="{ active: paymentMethod === m.value }"
            @click="paymentMethod = m.value"
          >
            <el-icon :size="24"><component :is="m.icon" /></el-icon>
            <span>{{ m.label }}</span>
          </div>
        </div>
      </div>

      <div class="action-area">
        <el-button
          type="primary"
          size="large"
          class="checkout-btn"
          :disabled="cart.length === 0"
          :loading="checkoutLoading"
          @click="handleCheckout"
        >
          <el-icon><Check /></el-icon>
          结 算
        </el-button>
        <el-button
          size="large"
          class="clear-btn"
          @click="clearCart"
          :disabled="cart.length === 0"
        >
          <el-icon><RefreshLeft /></el-icon>
          清空
        </el-button>
      </div>

      <div class="shortcut-area">
        <div class="shortcut-title">快捷键</div>
        <div class="shortcut-list">
          <span><kbd>Enter</kbd> 扫码/查找</span>
          <span><kbd>F2</kbd> 结算</span>
          <span><kbd>F4</kbd> 清空</span>
        </div>
      </div>
    </div>

    <el-dialog v-model="receiptVisible" title="交易完成" width="400px" center>
      <div class="receipt-info">
        <el-icon :size="48" color="#67c23a"><CircleCheck /></el-icon>
        <h3>收款成功</h3>
        <p class="receipt-amount">¥{{ lastTransaction?.total_amount?.toFixed(2) }}</p>
        <p class="receipt-no">单号: {{ lastTransaction?.transaction_no }}</p>
      </div>
      <template #footer>
        <el-button type="primary" @click="receiptVisible = false">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const barcodeInput = ref(null)
const barcode = ref('')
const cart = ref([])
const paymentMethod = ref('cash')
const checkoutLoading = ref(false)
const receiptVisible = ref(false)
const lastTransaction = ref(null)

const paymentMethods = [
  { value: 'cash', label: '现金', icon: 'Wallet' },
  { value: 'wechat', label: '微信', icon: 'ChatDotRound' },
  { value: 'alipay', label: '支付宝', icon: 'CreditCard' }
]

const totalAmount = computed(() => {
  return cart.value.reduce((sum, item) => sum + item.subtotal, 0)
})

async function handleScan() {
  const code = barcode.value.trim()
  if (!code) return

  try {
    const product = await api.get('/products/search', { params: { barcode: code } })
    const existing = cart.value.find(item => item.barcode === product.barcode)
    if (existing) {
      existing.quantity++
      existing.subtotal = existing.quantity * existing.sell_price
    } else {
      cart.value.push({
        ...product,
        quantity: 1,
        subtotal: product.sell_price
      })
    }
    barcode.value = ''
  } catch (e) {
    // error already shown by interceptor
  }

  nextTick(() => barcodeInput.value?.focus())
}

function updateSubtotal(index) {
  const item = cart.value[index]
  item.subtotal = Math.round(item.quantity * item.sell_price * 100) / 100
}

function removeItem(index) {
  cart.value.splice(index, 1)
}

function clearCart() {
  cart.value = []
  nextTick(() => barcodeInput.value?.focus())
}

async function handleCheckout() {
  if (cart.value.length === 0) return

  checkoutLoading.value = true
  try {
    const items = cart.value.map(item => ({
      product_id: item.id,
      quantity: item.quantity
    }))
    const res = await api.post('/cashier/checkout', {
      items,
      payment_method: paymentMethod.value
    })
    lastTransaction.value = res
    receiptVisible.value = true
    cart.value = []
    ElMessage.success('收款成功')
  } finally {
    checkoutLoading.value = false
  }
}

function handleKeyboard(e) {
  if (e.key === 'F2') {
    e.preventDefault()
    handleCheckout()
  } else if (e.key === 'F4') {
    e.preventDefault()
    clearCart()
  }
}

onMounted(() => {
  barcodeInput.value?.focus()
  document.addEventListener('keydown', handleKeyboard)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeyboard)
})
</script>

<style scoped lang="scss">
.cashier-page {
  display: flex;
  gap: 20px;
  height: calc(100vh - 100px);
}

.cashier-left {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;

  .scan-area {
    .scan-input {
      :deep(.el-input__wrapper) {
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
      }
    }
  }

  .cart-area {
    flex: 1;
    min-height: 0;
    background: #fff;
    border-radius: 12px;
    overflow: auto;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

    .cart-table {
      :deep(.el-table__header th) {
        background: #fafbfc;
        font-weight: 600;
      }
    }

    .subtotal {
      color: #f56c6c;
      font-weight: 600;
    }
  }
}

.cashier-right {
  width: 300px;
  display: flex;
  flex-direction: column;
  gap: 16px;

  .total-area {
    background: linear-gradient(135deg, #667eea, #764ba2);
    border-radius: 16px;
    padding: 28px 24px;
    color: #fff;
    text-align: center;

    .total-label {
      font-size: 14px;
      opacity: 0.8;
      margin-bottom: 8px;
    }
    .total-amount {
      font-size: 36px;
      font-weight: 700;
      margin-bottom: 8px;
    }
    .item-count {
      font-size: 13px;
      opacity: 0.7;
    }
  }

  .payment-area {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

    .payment-label {
      font-size: 13px;
      color: #909399;
      margin-bottom: 12px;
    }

    .payment-methods {
      display: flex;
      gap: 10px;

      .payment-item {
        flex: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 6px;
        padding: 12px 8px;
        border-radius: 10px;
        border: 2px solid #ebeef5;
        cursor: pointer;
        transition: all 0.2s;
        font-size: 12px;
        color: #606266;

        &:hover { border-color: #c0c4cc; }
        &.active {
          border-color: #667eea;
          background: #f0f0ff;
          color: #667eea;
        }
      }
    }
  }

  .action-area {
    display: flex;
    flex-direction: column;
    gap: 10px;

    .checkout-btn {
      height: 52px;
      font-size: 18px;
      border-radius: 12px;
      background: linear-gradient(135deg, #667eea, #764ba2);
      border: none;
      &:hover:not(:disabled) { opacity: 0.9; }
    }

    .clear-btn {
      height: 40px;
      border-radius: 10px;
    }
  }

  .shortcut-area {
    background: #fff;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

    .shortcut-title {
      font-size: 12px;
      color: #909399;
      margin-bottom: 8px;
    }

    .shortcut-list {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 12px;
      color: #606266;

      kbd {
        background: #f5f7fa;
        padding: 2px 6px;
        border-radius: 4px;
        border: 1px solid #e4e7ed;
        font-size: 11px;
        margin-right: 4px;
      }
    }
  }
}

.receipt-info {
  text-align: center;
  padding: 20px 0;

  h3 {
    margin: 16px 0 8px;
    font-size: 20px;
    color: #303133;
  }

  .receipt-amount {
    font-size: 32px;
    font-weight: 700;
    color: #67c23a;
    margin: 12px 0;
  }

  .receipt-no {
    font-size: 13px;
    color: #909399;
  }
}
</style>
