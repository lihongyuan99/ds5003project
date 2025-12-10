<template>
  <div class="page-shell">
    <section class="hero-card">
      <div class="hero-copy">
        <p class="eyebrow">Admin Module</p>
        <h1>Manage Venues & Resources</h1>
        <p class="muted">Create, update, and delete venues and equipment.</p>
      </div>
    </section>

    <section class="table-card">
      <el-row :gutter="12">
        <el-col :span="12">
          <div class="section-head">
            <h3>Venues</h3>
            <el-button type="primary" size="small" @click="openVenueDialog()">Add Venue</el-button>
          </div>
          <el-table :data="venues" size="small" border height="320px" v-loading="loadingVenues">
            <el-table-column prop="name" label="Venue" min-width="140" />
            <el-table-column prop="capacity" label="Capacity" width="90" align="center" />
            <el-table-column prop="type" label="Type" width="120" />
            <el-table-column prop="is_active" label="Active" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? 'Yes' : 'No' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Actions" width="140" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" plain @click="openVenueDialog(row)">Edit</el-button>
                <el-button size="small" type="danger" plain @click="deleteVenue(row.venue_id)">Delete</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-col>
        <el-col :span="12">
          <div class="section-head">
            <h3>Resources</h3>
            <el-button type="primary" size="small" @click="openResourceDialog()">Add Resource</el-button>
          </div>
          <el-table :data="resourceList" size="small" border height="320px" v-loading="loadingResources">
            <el-table-column prop="name" label="Resource" min-width="140" />
            <el-table-column prop="total_stock" label="Total" width="90" align="center" />
            <el-table-column label="Actions" width="140" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" plain @click="openResourceDialog(row)">Edit</el-button>
                <el-button size="small" type="danger" plain @click="deleteResource(row.resource_id)">Delete</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-col>
      </el-row>
    </section>

    <el-dialog v-model="venueDialogVisible" :title="venueForm.venue_id ? 'Edit Venue' : 'Add Venue'" width="420px">
      <el-form :model="venueForm" label-width="120px">
        <el-form-item label="Name">
          <el-input v-model="venueForm.name" />
        </el-form-item>
        <el-form-item label="Capacity">
          <el-input-number v-model="venueForm.capacity" :min="0" />
        </el-form-item>
        <el-form-item label="Type">
          <el-select v-model="venueForm.type" placeholder="Select type" filterable clearable>
            <el-option
              v-for="opt in venueTypeOptions"
              :key="opt"
              :label="opt"
              :value="opt"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Active">
          <el-switch v-model="venueForm.is_active" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="venueDialogVisible = false">Cancel</el-button>
          <el-button type="primary" @click="saveVenue">Save</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="resourceDialogVisible" :title="resourceForm.resource_id ? 'Edit Resource' : 'Add Resource'" width="420px">
      <el-form :model="resourceForm" label-width="120px">
        <el-form-item label="Name">
          <el-input v-model="resourceForm.name" />
        </el-form-item>
        <el-form-item label="Total Stock">
          <el-input-number v-model="resourceForm.total_stock" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="resourceDialogVisible = false">Cancel</el-button>
          <el-button type="primary" @click="saveResource">Save</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import axios from "axios";
import { ElMessage } from "element-plus";

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
  timeout: 8000,
});

const venueDialogVisible = ref(false);
const resourceDialogVisible = ref(false);
const venues = ref([]);
const resourceList = ref([]);
const loadingVenues = ref(false);
const loadingResources = ref(false);
const venueTypeOptions = ["Classroom", "Lab", "Auditorium", "Hall", "Sports", "Other"];

const venueForm = reactive({
  venue_id: null,
  name: "",
  capacity: null,
  type: "",
  is_active: 1,
});

const resourceForm = reactive({
  resource_id: null,
  name: "",
  total_stock: null,
});

const setAuthHeader = () => {
  const token = localStorage.getItem("token");
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
  } else {
    delete api.defaults.headers.common.Authorization;
  }
};

const fetchVenues = async () => {
  loadingVenues.value = true;
  try {
    const { data } = await api.get("/api/venues", { params: { all: true } });
    venues.value = data;
  } catch (error) {
    ElMessage.error("Failed to load venues");
  } finally {
    loadingVenues.value = false;
  }
};

const fetchResources = async () => {
  loadingResources.value = true;
  try {
    const { data } = await api.get("/api/resources");
    resourceList.value = data || [];
  } catch (error) {
    ElMessage.error("Failed to load resources");
  } finally {
    loadingResources.value = false;
  }
};

const openVenueDialog = (row = null) => {
  venueForm.venue_id = row?.venue_id || null;
  venueForm.name = row?.name || "";
  venueForm.capacity = row?.capacity || null;
  venueForm.type = row?.type || "";
  venueForm.is_active = row?.is_active !== undefined ? row.is_active : 1;
  venueDialogVisible.value = true;
};

const saveVenue = async () => {
  if (!venueForm.name) {
    ElMessage.warning("Please enter name");
    return;
  }
  try {
    if (venueForm.venue_id) {
      await api.put(`/api/venues/${venueForm.venue_id}`, {
        name: venueForm.name,
        capacity: venueForm.capacity,
        type: venueForm.type,
        is_active: venueForm.is_active,
      }, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
      ElMessage.success("Venue updated");
    } else {
      await api.post("/api/venues", {
        name: venueForm.name,
        capacity: venueForm.capacity,
        type: venueForm.type,
        is_active: venueForm.is_active,
      }, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
      ElMessage.success("Venue created");
    }
    venueDialogVisible.value = false;
    fetchVenues();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to save venue");
  }
};

const deleteVenue = async (venueId) => {
  if (!window.confirm("Delete this venue?")) return;
  try {
    await api.delete(`/api/venues/${venueId}`, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
    ElMessage.success("Venue deleted");
    fetchVenues();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to delete venue");
  }
};

const openResourceDialog = (row = null) => {
  resourceForm.resource_id = row?.resource_id || null;
  resourceForm.name = row?.name || "";
  resourceForm.total_stock = row?.total_stock || null;
  resourceDialogVisible.value = true;
};

const saveResource = async () => {
  if (!resourceForm.name || resourceForm.total_stock === null) {
    ElMessage.warning("Please enter name and total stock");
    return;
  }
  try {
    if (resourceForm.resource_id) {
      await api.put(`/api/resources/${resourceForm.resource_id}`, {
        name: resourceForm.name,
        total_stock: resourceForm.total_stock,
      }, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
      ElMessage.success("Resource updated");
    } else {
      await api.post("/api/resources", {
        name: resourceForm.name,
        total_stock: resourceForm.total_stock,
      }, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
      ElMessage.success("Resource created");
    }
    resourceDialogVisible.value = false;
    fetchResources();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to save resource");
  }
};

const deleteResource = async (resourceId) => {
  if (!window.confirm("Delete this resource?")) return;
  try {
    await api.delete(`/api/resources/${resourceId}`, { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
    ElMessage.success("Resource deleted");
    fetchResources();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to delete resource");
  }
};

onMounted(() => {
  setAuthHeader();
  fetchVenues();
  fetchResources();
});
</script>

<style scoped>
.page-shell {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.hero-card,
.table-card {
  background: #ffffff;
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
}

.hero-copy h1 {
  margin: 4px 0;
  font-size: 24px;
}

.eyebrow {
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-size: 12px;
  color: #3b82f6;
  font-weight: 700;
}

.muted {
  margin: 2px 0 0;
  color: #64748b;
  font-size: 13px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
