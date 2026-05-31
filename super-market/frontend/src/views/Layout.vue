<template>
  <el-container class="layout-container">
    <el-aside :width="isCollapsed ? '64px' : '220px'" class="layout-aside">
      <div class="aside-header">
        <el-icon :size="24" color="#fff"><ShoppingCart /></el-icon>
        <span v-show="!isCollapsed" class="aside-title">收银系统</span>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        :collapse="isCollapsed"
        background-color="#1e1e2d"
        text-color="#a2a3b7"
        active-text-color="#fff"
        class="aside-menu"
      >
        <template v-for="item in menuItems" :key="item.path">
          <el-menu-item :index="'/' + item.path">
            <el-icon><component :is="item.meta.icon" /></el-icon>
            <template #title>{{ item.meta.title }}</template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon
            class="collapse-btn"
            @click="isCollapsed = !isCollapsed"
            :size="20"
          >
            <Fold v-if="!isCollapsed" />
            <Expand v-else />
          </el-icon>
          <span class="page-title">{{ currentTitle }}</span>
        </div>
        <div class="header-right">
          <el-tag :type="userStore.isAdmin ? 'danger' : 'info'" size="small" class="role-tag">
            {{ userStore.isAdmin ? '管理员' : '收银员' }}
          </el-tag>
          <el-dropdown trigger="click" @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" class="user-avatar">
                {{ userStore.displayName.charAt(0) }}
              </el-avatar>
              <span class="user-name">{{ userStore.displayName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapsed = ref(false)

const menuItems = computed(() => {
  const allRoutes = router.options.routes
    .find(r => r.path === '/')?.children || []
  return allRoutes.filter(r => {
    if (r.meta?.adminOnly && !userStore.isAdmin) return false
    return true
  })
})

const currentTitle = computed(() => {
  return route.meta?.title || '收银台'
})

function handleCommand(command) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped lang="scss">
.layout-container {
  height: 100vh;
}

.layout-aside {
  background: #1e1e2d;
  transition: width 0.3s;
  overflow: hidden;

  .aside-header {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  }

  .aside-title {
    color: #fff;
    font-size: 16px;
    font-weight: 600;
    white-space: nowrap;
  }

  .aside-menu {
    border-right: none;

    :deep(.el-menu-item) {
      margin: 4px 8px;
      border-radius: 8px;
      height: 44px;

      &.is-active {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
      }

      &:hover:not(.is-active) {
        background: rgba(255, 255, 255, 0.05) !important;
      }
    }
  }
}

.layout-header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  z-index: 10;

  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;

    .collapse-btn {
      cursor: pointer;
      color: #606266;
      &:hover { color: #409eff; }
    }

    .page-title {
      font-size: 16px;
      font-weight: 500;
      color: #303133;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;

    .role-tag {
      border-radius: 12px;
    }

    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      color: #606266;

      .user-avatar {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: #fff;
        font-size: 14px;
      }

      .user-name {
        font-size: 14px;
      }
    }
  }
}

.layout-main {
  background: #f0f2f5;
  padding: 20px;
}
</style>
