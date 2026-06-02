<template>
  <div class="customer-page">
    <div class="header">
      <h1>点餐</h1>
      <div style="display:flex;align-items:center;gap:8px">
        <input v-model="tableNo" placeholder="桌号/号码牌" style="width:100px" />
        <button class="btn btn-primary" @click="submitOrder" :disabled="!cart.length || !tableNo">
          下单 ({{ cart.length }})
        </button>
      </div>
    </div>

    <div class="container">
      <div v-if="orderSuccess" class="card" style="background:#f6ffed;text-align:center">
        <p style="font-size:16px;color:#389e0d">下单成功！请等待上菜</p>
        <button class="btn btn-primary" style="margin-top:8px" @click="orderSuccess=false">继续点餐</button>
      </div>

      <div v-else>
        <div v-if="cart.length" class="card">
          <h3 style="margin-bottom:8px">已选菜品</h3>
          <div v-for="(item, idx) in cart" :key="idx" class="cart-item">
            <div class="cart-item-header">
              <span>{{ item.dish_name }} x{{ item.quantity }} — ¥{{ (item.price * item.quantity).toFixed(2) }}</span>
              <button class="btn btn-danger" style="padding:2px 8px;font-size:12px" @click="cart.splice(idx,1)">删除</button>
            </div>
            <div class="cart-item-detail" v-if="item.flavor || item.remark">
              <small>口味: {{ item.flavor || '默认' }} | 备注: {{ item.remark || '无' }}</small>
            </div>
          </div>
          <div style="text-align:right;margin-top:8px;font-weight:bold">
            合计: ¥{{ totalPrice.toFixed(2) }}
          </div>
        </div>

        <div class="menu-grid">
          <div v-for="dish in dishes" :key="dish.id" class="card dish-card" @click="openAdd(dish)">
            <div class="dish-name">{{ dish.name }}</div>
            <div class="dish-meta">
              <span class="dish-category">{{ dish.category }}</span>
              <span class="dish-price">¥{{ dish.price.toFixed(2) }}</span>
            </div>
            <div v-if="dish.description" class="dish-desc">{{ dish.description }}</div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="showModal=false">
      <div class="modal">
        <h3>{{ currentDish.name }}</h3>
        <div style="margin:12px 0">
          <label>数量</label>
          <input type="number" v-model.number="addForm.quantity" min="1" style="width:80px;margin-top:4px" />
        </div>
        <div style="margin:12px 0">
          <label>口味</label>
          <input v-model="addForm.flavor" placeholder="如：微辣、不辣、多醋" style="margin-top:4px" />
        </div>
        <div style="margin:12px 0">
          <label>备注（忌口）</label>
          <textarea v-model="addForm.remark" placeholder="如：不要香菜、花生过敏" rows="2" style="margin-top:4px"></textarea>
        </div>
        <div style="display:flex;gap:8px;justify-content:flex-end">
          <button class="btn" style="background:#eee" @click="showModal=false">取消</button>
          <button class="btn btn-primary" @click="addToCart">加入</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const dishes = ref([])
const cart = ref([])
const tableNo = ref('')
const orderSuccess = ref(false)
const showModal = ref(false)
const currentDish = ref({})
const addForm = ref({ quantity: 1, flavor: '', remark: '' })

const totalPrice = computed(() => cart.value.reduce((s, i) => s + i.price * i.quantity, 0))

onMounted(async () => {
  const { data } = await axios.get('/api/dishes?available_only=true')
  dishes.value = data
})

function openAdd(dish) {
  currentDish.value = dish
  addForm.value = { quantity: 1, flavor: '', remark: '' }
  showModal.value = true
}

function addToCart() {
  cart.value.push({
    dish_id: currentDish.value.id,
    dish_name: currentDish.value.name,
    price: currentDish.value.price,
    quantity: addForm.value.quantity,
    flavor: addForm.value.flavor,
    remark: addForm.value.remark,
  })
  showModal.value = false
}

async function submitOrder() {
  if (!tableNo.value || !cart.value.length) return
  await axios.post('/api/orders', { table_no: tableNo.value, items: cart.value })
  cart.value = []
  orderSuccess.value = true
}
</script>

<style scoped>
.customer-page {
  min-height: 100vh;
}
.menu-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 12px;
}
.dish-card {
  cursor: pointer;
  transition: transform 0.15s;
}
.dish-card:hover {
  transform: translateY(-2px);
}
.dish-name {
  font-size: 16px;
  font-weight: 600;
}
.dish-meta {
  display: flex;
  justify-content: space-between;
  margin-top: 6px;
}
.dish-category {
  font-size: 12px;
  color: #999;
}
.dish-price {
  color: #ff4d4f;
  font-weight: 600;
}
.dish-desc {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}
.cart-item {
  padding: 6px 0;
  border-bottom: 1px solid #f0f0f0;
}
.cart-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.cart-item-detail {
  color: #999;
  margin-top: 2px;
}
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}
.modal {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  width: 320px;
  max-width: 90vw;
}
</style>
