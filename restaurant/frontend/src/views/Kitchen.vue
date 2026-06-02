<template>
  <div class="kitchen-page">
    <div class="header">
      <h1>厨房/服务员端</h1>
      <span class="badge badge-pending">待处理: {{ pendingOrders.length }}</span>
    </div>

    <div class="container">
      <div v-if="!pendingOrders.length && !completedOrders.length" class="card" style="text-align:center;color:#999">
        暂无订单
      </div>

      <h3 v-if="pendingOrders.length" style="margin-bottom:8px">待处理订单</h3>
      <div v-for="order in pendingOrders" :key="order.id" class="card order-card pending">
        <div class="order-header">
          <div>
            <span class="table-badge">桌号: {{ order.table_no }}</span>
            <span class="order-id">#{{ order.id }}</span>
          </div>
          <button class="btn btn-success" @click="completeOrder(order.id)">送餐完成</button>
        </div>
        <div class="order-time">{{ order.created_at }}</div>
        <div class="order-items">
          <div v-for="item in order.items" :key="item.id" class="order-item">
            <span class="item-name">{{ item.dish_name }} x{{ item.quantity }}</span>
            <span v-if="item.flavor" class="item-tag">{{ item.flavor }}</span>
            <span v-if="item.remark" class="item-remark">忌口: {{ item.remark }}</span>
          </div>
        </div>
      </div>

      <h3 v-if="completedOrders.length" style="margin:16px 0 8px">已完成</h3>
      <div v-for="order in completedOrders" :key="order.id" class="card order-card completed">
        <div class="order-header">
          <div>
            <span class="table-badge">桌号: {{ order.table_no }}</span>
            <span class="order-id">#{{ order.id }}</span>
          </div>
          <span class="badge badge-completed">已完成</span>
        </div>
        <div class="order-time">{{ order.created_at }}</div>
        <div class="order-items">
          <div v-for="item in order.items" :key="item.id" class="order-item">
            <span class="item-name">{{ item.dish_name }} x{{ item.quantity }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const orders = ref([])
let ws = null

const pendingOrders = computed(() => orders.value.filter(o => o.status === 'pending'))
const completedOrders = computed(() => orders.value.filter(o => o.status === 'completed'))

onMounted(async () => {
  const { data } = await axios.get('/api/orders')
  orders.value = data
  connectWs()
})

onUnmounted(() => {
  if (ws) ws.close()
})

function connectWs() {
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  ws = new WebSocket(`${protocol}//${location.host}/ws`)
  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data)
    if (msg.type === 'new_order') {
      orders.value.unshift(msg.order)
    } else if (msg.type === 'order_completed') {
      const order = orders.value.find(o => o.id === msg.order_id)
      if (order) order.status = 'completed'
    }
  }
  ws.onclose = () => {
    setTimeout(connectWs, 3000)
  }
}

async function completeOrder(id) {
  await axios.put(`/api/orders/${id}/complete`)
  const order = orders.value.find(o => o.id === id)
  if (order) order.status = 'completed'
}
</script>

<style scoped>
.kitchen-page {
  min-height: 100vh;
}
.order-card {
  border-left: 4px solid #faad14;
}
.order-card.completed {
  border-left-color: #52c41a;
  opacity: 0.7;
}
.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.table-badge {
  background: #1677ff;
  color: #fff;
  padding: 2px 10px;
  border-radius: 4px;
  font-weight: 600;
  font-size: 14px;
}
.order-id {
  margin-left: 8px;
  color: #999;
  font-size: 13px;
}
.order-time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}
.order-items {
  margin-top: 10px;
}
.order-item {
  padding: 4px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.item-name {
  font-weight: 500;
}
.item-tag {
  background: #fff7e6;
  color: #d46b08;
  padding: 1px 6px;
  border-radius: 4px;
  font-size: 12px;
}
.item-remark {
  color: #ff4d4f;
  font-size: 12px;
}
</style>
