<template>
  <div class="auth-wrapper">
    <el-card class="auth-card" shadow="hover">
      <div class="auth-header">
        <h2>UniScheduler</h2>
        <p class="muted">Sign in to book and manage campus events.</p>
      </div>
      <el-tabs v-model="activeAuthTab">
        <el-tab-pane label="Login" name="login">
          <el-form label-position="top" class="auth-form">
            <el-form-item label="Username">
              <el-input v-model="loginForm.username" placeholder="Enter username" />
            </el-form-item>
            <el-form-item label="Password">
              <el-input v-model="loginForm.password" placeholder="Enter password" show-password />
            </el-form-item>
          </el-form>
          <el-button type="primary" size="large" class="full-btn" @click="handleLogin">
            Login
          </el-button>
        </el-tab-pane>
        <el-tab-pane label="Register" name="register">
          <el-form label-position="top" class="auth-form">
            <el-form-item label="Username">
              <el-input v-model="registerForm.username" placeholder="Choose a username" />
            </el-form-item>
            <el-form-item label="Real Name">
              <el-input v-model="registerForm.real_name" placeholder="Your full name" />
            </el-form-item>
            <el-form-item label="Password">
              <el-input v-model="registerForm.password" placeholder="Create a password" show-password />
            </el-form-item>
          </el-form>
          <el-button type="primary" size="large" class="full-btn" @click="handleRegister">
            Create Account
          </el-button>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import { ElMessage } from "element-plus";

const router = useRouter();

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
  timeout: 8000,
});

const activeAuthTab = ref("login");
const loginForm = reactive({
  username: "",
  password: "",
});

const registerForm = reactive({
  username: "",
  password: "",
  real_name: "",
  role: "student",
});

const setAuth = (accessToken, user) => {
  localStorage.setItem("token", accessToken);
  localStorage.setItem("user_info", JSON.stringify(user));
  localStorage.setItem("user_role", user?.role || "");
  api.defaults.headers.common.Authorization = `Bearer ${accessToken}`;
};

const handleLogin = async () => {
  if (!loginForm.username || !loginForm.password) {
    ElMessage.warning("Enter username and password");
    return;
  }
  try {
    const { data } = await api.post("/api/login", {
      username: loginForm.username,
      password: loginForm.password,
    });
    const accessToken = data.access_token;
    const user = data.user || data.user_info;
    setAuth(accessToken, user);
    ElMessage.success("Welcome back");
    router.push("/dashboard");
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Login failed");
  }
};

const handleRegister = async () => {
  if (!registerForm.username || !registerForm.password || !registerForm.real_name) {
    ElMessage.warning("Please fill all fields");
    return;
  }
  try {
    await api.post("/api/register", registerForm);
    ElMessage.success("Account created, please login");
    activeAuthTab.value = "login";
    loginForm.username = registerForm.username;
    loginForm.password = "";
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Registration failed");
  }
};
</script>

<style scoped>
.auth-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: linear-gradient(135deg, #f5f7ff 0%, #eef2ff 28%, #f8fafc 60%);
}

.auth-card {
  width: 420px;
  max-width: 92vw;
  border-radius: 14px;
}

.auth-header h2 {
  margin: 0;
  font-size: 24px;
}

.auth-header .muted {
  margin: 4px 0 12px;
}

.auth-form {
  margin-top: 8px;
}

.full-btn {
  width: 100%;
  margin-top: 6px;
}

.muted {
  color: #6b7280;
}
</style>
