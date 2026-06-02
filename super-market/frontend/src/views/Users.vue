<template>
  <div class="users-page">
    <div class="page-header">
      <div class="header-left">
        <h3 style="margin: 0; font-size: 16px; color: #303133;">用户列表</h3>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="openAdd">
          <el-icon><Plus /></el-icon>添加用户
        </el-button>
      </div>
    </div>

    <div class="page-body">
      <el-table :data="users" stripe v-loading="loading" class="user-table">
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="display_name" label="显示名称" min-width="120" />
        <el-table-column label="角色" min-width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'info'" size="small">
              {{ row.role === 'admin' ? '管理员' : '收银员' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="菜单权限" min-width="200">
          <template #default="{ row }">
            <template v-if="row.role === 'admin'">
              <el-tag size="small" type="success">全部权限</el-tag>
            </template>
            <template v-else>
              <el-tag
                v-for="perm in row.permissions"
                :key="perm"
                size="small"
                class="perm-tag"
              >{{ menuLabelMap[perm] || perm }}</el-tag>
              <span v-if="!row.permissions || row.permissions.length === 0" class="no-perm">默认（仅收银台、交易记录）</span>
            </template>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除该用户？" @confirm="deleteUser(row.id)">
              <template #reference>
                <el-button type="danger" link size="small" :disabled="row.id === currentUserId">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="formVisible" :title="editingId ? '编辑用户' : '添加用户'" width="520px">
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="85px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" :disabled="!!editingId" placeholder="用于登录的账号" />
        </el-form-item>
        <el-form-item label="显示名称" prop="display_name">
          <el-input v-model="form.display_name" placeholder="用户昵称" />
        </el-form-item>
        <el-form-item :label="editingId ? '新密码' : '密码'" :prop="editingId ? '' : 'password'">
          <el-input v-model="form.password" type="password" show-password :placeholder="editingId ? '留空则不修改' : '请输入密码'" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-radio-group v-model="form.role">
            <el-radio value="admin">管理员</el-radio>
            <el-radio value="cashier">收银员</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="form.role === 'cashier'" label="菜单权限">
          <el-checkbox-group v-model="form.permissions">
            <el-checkbox v-for="item in allMenus" :key="item.value" :value="item.value">
              {{ item.label }}
            </el-checkbox>
          </el-checkbox-group>
          <div class="perm-hint">收银台和交易记录默认可见，勾选额外开放的菜单</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../utils/api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const currentUserId = computed(() => userStore.user?.id)

const users = ref([])
const loading = ref(false)
const formVisible = ref(false)
const editingId = ref(null)
const saving = ref(false)
const formRef = ref(null)

const allMenus = [
  { value: 'products', label: '商品管理' },
  { value: 'stock', label: '进销存' },
  { value: 'dashboard', label: '经营概况' }
]

const menuLabelMap = {
  products: '商品管理',
  stock: '进销存',
  dashboard: '经营概况',
  cashier: '收银台',
  transactions: '交易记录'
}

const form = reactive({
  username: '',
  display_name: '',
  password: '',
  role: 'cashier',
  permissions: []
})

const formRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

async function loadUsers() {
  loading.value = true
  try {
    users.value = await api.get('/auth/users')
  } finally {
    loading.value = false
  }
}

function openAdd() {
  editingId.value = null
  Object.assign(form, {
    username: '', display_name: '', password: '',
    role: 'cashier', permissions: []
  })
  formVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  Object.assign(form, {
    username: row.username,
    display_name: row.display_name,
    password: '',
    role: row.role,
    permissions: row.permissions || []
  })
  formVisible.value = true
}

async function handleSave() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    if (editingId.value) {
      const data = {
        display_name: form.display_name,
        role: form.role,
        permissions: form.role === 'cashier' ? form.permissions : []
      }
      if (form.password) data.password = form.password
      await api.put(`/auth/users/${editingId.value}`, data)
      ElMessage.success('修改成功')
    } else {
      await api.post('/auth/users', {
        username: form.username,
        display_name: form.display_name,
        password: form.password,
        role: form.role,
        permissions: form.role === 'cashier' ? form.permissions : []
      })
      ElMessage.success('添加成功')
    }
    formVisible.value = false
    loadUsers()
  } finally {
    saving.value = false
  }
}

async function deleteUser(id) {
  await api.delete(`/auth/users/${id}`)
  ElMessage.success('已删除')
  loadUsers()
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return dateStr.replace('T', ' ').substring(0, 19)
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped lang="scss">
.users-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

  .user-table {
    flex: 1;
  }

  .perm-tag {
    margin-right: 4px;
    margin-bottom: 4px;
  }

  .no-perm {
    color: #909399;
    font-size: 12px;
  }
}

.perm-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>
