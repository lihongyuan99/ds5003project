<template>
  <el-container class="layout-shell">
    <el-aside width="230px" class="layout-aside">
      <div class="aside-header">
        <div class="brand">UniScheduler</div>
        <div class="user-chip">
          <span class="dot"></span>
          <div class="user-lines">
            <span class="user-name">{{ userInfo?.real_name || userInfo?.username || "User" }}</span>
            <span class="user-role">{{ userRole || "USER" }}</span>
          </div>
        </div>
      </div>
      <el-menu
        class="aside-menu"
        router
        :default-active="route.path"
        background-color="transparent"
        :unique-opened="true"
      >
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <span>Dashboard</span>
        </el-menu-item>
        <el-menu-item index="/events">
          <el-icon><Calendar /></el-icon>
          <span>Event Management</span>
        </el-menu-item>
        <el-menu-item v-if="isAdmin" index="/admin-assets">
          <el-icon><Box /></el-icon>
          <span>Venues & Resources</span>
        </el-menu-item>
      </el-menu>
      <div class="aside-footer">
        <el-button type="danger" plain size="small" class="logout-btn" @click="logout">
          Logout
        </el-button>
      </div>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="header-title">Campus Event Scheduler</div>
        <div class="header-actions">
          <el-button type="primary" @click="toggleDestination">
            {{ isEventsPage ? "Back to Dashboard" : "Go to Events" }}
          </el-button>
        </div>
      </el-header>
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { Odometer, Calendar, Box } from "@element-plus/icons-vue";

const router = useRouter();
const route = useRoute();

const userInfo = computed(() => {
  const info = localStorage.getItem("user_info");
  return info ? JSON.parse(info) : null;
});
const userRole = computed(() => localStorage.getItem("user_role") || userInfo.value?.role || "");
const isAdmin = computed(() => userRole.value === "ADMIN");

const logout = () => {
  localStorage.removeItem("token");
  localStorage.removeItem("user_info");
  localStorage.removeItem("user_role");
  router.push("/login");
};

const goto = (path) => {
  router.push(`/${path}`);
};

const isEventsPage = computed(() => route.path.startsWith("/events"));
const toggleDestination = () => {
  if (isEventsPage.value) {
    router.push("/dashboard");
  } else {
    router.push("/events");
  }
};
</script>

<style scoped>
.layout-shell {
  min-height: 100vh;
  background: #f5f7fb;
}

.layout-aside {
  background: #f1f5f9;
  padding: 14px 12px;
  border-right: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.brand {
  font-size: 18px;
  font-weight: 800;
  color: #0f172a;
}

.aside-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 6px 4px 10px;
}

.user-chip {
  display: flex;
  gap: 10px;
  align-items: center;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 8px 10px;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
}

.user-lines {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 12px;
}

.user-name {
  font-weight: 700;
}

.user-role {
  color: #6b7280;
  font-size: 11px;
  letter-spacing: 0.5px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #22c55e;
}

.aside-menu {
  flex: 1;
  border-right: none;
}

.aside-footer {
  padding: 8px 4px;
  display: flex;
  justify-content: flex-start;
}

.logout-btn {
  width: 100%;
}

.layout-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 18px;
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
}

.header-title {
  font-size: 18px;
  font-weight: 700;
  color: #0f172a;
}

.layout-main {
  padding: 20px;
  background: linear-gradient(135deg, #f8fbff 0%, #eef2ff 28%, #f9fafb 60%);
  min-height: calc(100vh - 110px);
}
</style>
