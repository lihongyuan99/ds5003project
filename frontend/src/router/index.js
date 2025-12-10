import { createRouter, createWebHistory } from "vue-router";
import MainLayout from "../layout/MainLayout.vue";
import LoginView from "../views/LoginView.vue";
import DashboardView from "../views/DashboardView.vue";
import EventListView from "../views/EventListView.vue";
import AdminAssetsView from "../views/AdminAssetsView.vue";

const routes = [
  {
    path: "/login",
    name: "Login",
    component: LoginView,
  },
  {
    path: "/",
    component: MainLayout,
    redirect: "/dashboard",
    meta: { requiresAuth: true },
    children: [
      {
        path: "dashboard",
        name: "Dashboard",
        component: DashboardView,
        meta: { requiresAuth: true },
      },
      {
        path: "events",
        name: "Events",
        component: EventListView,
        meta: { requiresAuth: true },
      },
      {
        path: "admin-assets",
        name: "AdminAssets",
        component: AdminAssetsView,
        meta: { requiresAuth: true, adminOnly: true },
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("user_role");
  if (to.meta.requiresAuth && !token) {
    next({ path: "/login" });
  } else if (to.path === "/login" && token) {
    next({ path: "/dashboard" });
  } else if (to.meta.adminOnly && role !== "ADMIN") {
    next({ path: "/dashboard" });
  } else {
    next();
  }
});

export default router;
