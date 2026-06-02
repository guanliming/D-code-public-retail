<template>
  <div class="admin-page">
    <div class="header">
      <h1>管理后台</h1>
      <div style="display:flex;gap:8px">
        <router-link to="/" class="btn" style="background:#eee">顾客端</router-link>
        <router-link to="/kitchen" class="btn" style="background:#eee">厨房端</router-link>
      </div>
    </div>

    <div class="container">
      <!-- 今日统计 -->
      <div class="card stats-card">
        <div class="stat-item">
          <div class="stat-value">{{ stats.order_count }}</div>
          <div class="stat-label">今日订单</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">¥{{ stats.revenue.toFixed(2) }}</div>
          <div class="stat-label">今日营收</div>
        </div>
      </div>

      <!-- 添加菜品 -->
      <div class="card">
        <h3 style="margin-bottom:12px">{{ editingDish ? '编辑菜品' : '添加菜品' }}</h3>
        <div class="form-grid">
          <input v-model="form.name" placeholder="菜品名称" />
          <input v-model.number="form.price" type="number" step="0.01" placeholder="价格" />
          <input v-model="form.category" placeholder="分类" />
          <input v-model="form.description" placeholder="描述" />
        </div>
        <div style="margin-top:12px;display:flex;gap:8px">
          <button class="btn btn-primary" @click="saveDish">{{ editingDish ? '保存修改' : '添加菜品' }}</button>
          <button v-if="editingDish" class="btn" style="background:#eee" @click="cancelEdit">取消</button>
        </div>
      </div>

      <!-- 菜品列表 -->
      <div class="card">
        <h3 style="margin-bottom:12px">菜品管理</h3>
        <div v-if="!dishes.length" style="color:#999;text-align:center">暂无菜品</div>
        <div v-for="dish in dishes" :key="dish.id" class="dish-row">
          <div class="dish-info">
            <span class="dish-name">{{ dish.name }}</span>
            <span class="dish-price">¥{{ dish.price.toFixed(2) }}</span>
            <span class="dish-category">{{ dish.category }}</span>
            <span :class="['badge', dish.is_available ? 'badge-completed' : 'badge-pending']">
              {{ dish.is_available ? '上架' : '下架' }}
            </span>
          </div>
          <div class="dish-actions">
            <button class="btn btn-primary" style="padding:4px 8px;font-size:12px" @click="editDish(dish)">编辑</button>
            <button
              :class="['btn', dish.is_available ? 'btn-warning' : 'btn-success']"
              style="padding:4px 8px;font-size:12px"
              @click="toggleAvailability(dish)"
            >
              {{ dish.is_available ? '下架' : '上架' }}
            </button>
            <button class="btn btn-danger" style="padding:4px 8px;font-size:12px" @click="deleteDish(dish.id)">删除</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const dishes = ref([])
const stats = ref({ order_count: 0, revenue: 0 })
const form = ref({ name: '', price: '', category: '', description: '' })
const editingDish = ref(null)

onMounted(async () => {
  await loadDishes()
  await loadStats()
})

async function loadDishes() {
  const { data } = await axios.get('/api/dishes')
  dishes.value = data
}

async function loadStats() {
  const { data } = await axios.get('/api/orders/today-stats')
  stats.value = data
}

async function saveDish() {
  if (!form.value.name || !form.value.price) return
  if (editingDish.value) {
    await axios.put(`/api/dishes/${editingDish.value.id}`, form.value)
    editingDish.value = null
  } else {
    await axios.post('/api/dishes', form.value)
  }
  form.value = { name: '', price: '', category: '', description: '' }
  await loadDishes()
}

function editDish(dish) {
  editingDish.value = dish
  form.value = { name: dish.name, price: dish.price, category: dish.category, description: dish.description }
}

function cancelEdit() {
  editingDish.value = null
  form.value = { name: '', price: '', category: '', description: '' }
}

async function toggleAvailability(dish) {
  await axios.put(`/api/dishes/${dish.id}`, { is_available: dish.is_available ? 0 : 1 })
  await loadDishes()
}

async function deleteDish(id) {
  if (!confirm('确定删除此菜品?')) return
  await axios.delete(`/api/dishes/${id}`)
  await loadDishes()
}
</script>

<style scoped>
.admin-page {
  min-height: 100vh;
}
.stats-card {
  display: flex;
  gap: 32px;
}
.stat-item {
  text-align: center;
  flex: 1;
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1677ff;
}
.stat-label {
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.dish-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
  flex-wrap: wrap;
  gap: 8px;
}
.dish-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.dish-name {
  font-weight: 500;
}
.dish-price {
  color: #ff4d4f;
}
.dish-category {
  color: #999;
  font-size: 12px;
}
.dish-actions {
  display: flex;
  gap: 4px;
}
</style>
