<template>
  <div class="page-shell">
    <section class="hero-card">
      <div class="hero-copy">
        <p class="eyebrow">Campus Event Scheduler</p>
        <h1>Plan, book, and track every campus event</h1>
        <p class="muted">
          Keep venues organized and avoid conflicts with live data from the scheduling backend.
        </p>
      </div>
      <div class="hero-actions">
        <el-button type="primary" size="large" @click="openBooking">Book Event</el-button>
        <el-button plain :icon="Refresh" :loading="loadingEvents" @click="fetchEvents">
          Refresh Events
        </el-button>
      </div>
    </section>

    <section class="table-card">
      <el-card class="search-card" shadow="never">
        <el-form :inline="true" :model="searchForm" class="search-form">
          <el-form-item label="Keyword">
            <el-input v-model="searchForm.keyword" placeholder="Search title..." clearable />
          </el-form-item>
          <el-form-item label="Venue">
            <el-select v-model="searchForm.venueId" placeholder="All venues" clearable filterable>
              <el-option
                v-for="venue in venues"
                :key="venue.venue_id || venue.id"
                :label="venue.name"
                :value="venue.venue_id || venue.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="Status">
            <el-select v-model="searchForm.status" placeholder="All" clearable class="status-select">
              <el-option label="APPROVED" value="APPROVED" />
              <el-option label="PENDING" value="PENDING" />
              <el-option label="REJECTED" value="REJECTED" />
            </el-select>
          </el-form-item>
          <el-form-item label="Date Range">
            <el-date-picker
              v-model="searchForm.dateRange"
              type="daterange"
              range-separator="to"
              start-placeholder="Start date"
              end-placeholder="End date"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item>
            <el-checkbox v-model="searchForm.ownOnly">Only my events</el-checkbox>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :icon="Search" @click="fetchEvents">Search</el-button>
            <el-button plain :icon="Refresh" @click="resetSearch">Reset</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <div class="table-head">
        <div>
          <h3>Current Events</h3>
        </div>
        <el-button plain :icon="Refresh" :loading="loadingEvents" @click="fetchEvents">
          Refresh Events
        </el-button>
      </div>

      <el-table
        :data="pagedEvents"
        v-loading="loadingEvents"
        border
        stripe
        style="width: 100%"
        empty-text="No events yet"
      >
        <el-table-column prop="title" label="Title" min-width="160" />
        <el-table-column prop="venue_name" label="Venue" min-width="100" />
        <el-table-column prop="user_name" label="Organizer" min-width="100" />
        <el-table-column prop="start_time_display" label="Start Time" min-width="160" />
        <el-table-column prop="end_time_display" label="End Time" min-width="160" />
        <el-table-column prop="status" label="Status" min-width="120" align="center">
          <template #default="{ row }">
            <el-tag
              :type="row.status === 'APPROVED' ? 'success' : row.status === 'REJECTED' ? 'danger' : 'info'"
              effect="plain"
            >
              {{ row.status || "PENDING" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column v-if="isAdmin" label="Details" width="110" align="center">
          <template #default="{ row }">
            <el-button size="small" @click="viewResources(row)">Detail</el-button>
          </template>
        </el-table-column>
        <el-table-column v-if="isAdmin" label="Actions" min-width="180" align="center">
          <template #default="{ row }">
            <template v-if="row.status === 'PENDING'">
              <el-button size="small" type="success" @click="approveEvent(row.event_id)">
                Approve
              </el-button>
              <el-button size="small" type="danger" @click="rejectEvent(row.event_id)">
                Reject
              </el-button>
            </template>
            <template v-else-if="row.status === 'APPROVED'">
              <el-button size="small" type="danger" @click="rejectEvent(row.event_id)">
                Reject
              </el-button>
            </template>
          </template>
        </el-table-column>
        <el-table-column v-else label="Actions" min-width="160" align="center">
          <template #default="{ row }">
            <template v-if="row.isOwner">
              <el-button
                v-if="row.status === 'REJECTED' || row.status === 'CANCELLED'"
                size="small"
                type="primary"
                plain
                @click="openResubmit(row)"
              >
                Resubmit
              </el-button>
              <el-button
                v-if="row.status === 'PENDING' || row.status === 'APPROVED'"
                size="small"
                type="danger"
                plain
                @click="cancelEvent(row.event_id)"
              >
                Cancel
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-bar">
        <el-pagination
          background
          layout="prev, pager, next, jumper, sizes, total"
          :total="events.length"
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[5,10,20,50]"
        />
      </div>
    </section>

    <el-dialog v-model="dialogVisible" title="Book Event" width="520px">
      <el-form :model="form" label-width="120px" class="form-grid">
        <el-form-item label="Title">
          <el-input v-model="form.title" placeholder="Event title" />
        </el-form-item>
        <el-form-item label="Venue">
          <el-select
            v-model="form.venueId"
            placeholder="Select venue"
            filterable
            :loading="loadingVenues"
          >
            <el-option
              v-for="venue in venues"
              :key="venue.venue_id || venue.id"
              :label="venue.name"
              :value="venue.venue_id || venue.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Date & Time">
          <el-date-picker
            v-model="form.dateRange"
            type="datetimerange"
            start-placeholder="Start"
            end-placeholder="End"
            align="right"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <div class="resource-section">
          <div class="resource-header">
            <span>Equipment Needs (Optional)</span>
            <el-tag type="info" effect="plain" size="small">Borrowed per request</el-tag>
          </div>
          <el-table
            v-if="resourceList.length"
            :data="resourceList"
            size="small"
            border
            :loading="loadingResources"
            style="width: 100%"
          >
            <el-table-column prop="name" label="Resource" min-width="180" />
            <el-table-column prop="total_stock" label="Total Stock" width="120" align="center" />
            <el-table-column label="Select" width="120" align="center">
              <template #default="{ row }">
                <el-checkbox v-model="form.resources[row.resource_id].checked" />
              </template>
            </el-table-column>
            <el-table-column label="Quantity" width="160" align="center">
              <template #default="{ row }">
                <el-input-number
                  v-model="form.resources[row.resource_id].quantity"
                  :min="1"
                  :max="row.total_stock || 9999"
                  :disabled="!form.resources[row.resource_id].checked"
                  size="small"
                />
              </template>
            </el-table-column>
          </el-table>
          <div v-else class="muted">No resources available.</div>
        </div>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">Cancel</el-button>
          <el-button type="primary" :loading="submitting" :disabled="!canSubmit" @click="handleSubmit">
            Submit
          </el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailsDialogVisible" :title="`Resources - ${detailTitle}`" width="420px">
      <el-table
        v-if="resourceDetails.length"
        :data="resourceDetails"
        size="small"
        border
        :loading="detailLoading"
        style="width: 100%"
      >
        <el-table-column prop="name" label="Resource" min-width="180" />
        <el-table-column prop="quantity" label="Quantity" width="100" align="center" />
      </el-table>
      <div v-else class="muted">No resources for this event.</div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailsDialogVisible = false">Close</el-button>
        </span>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import axios from "axios";
import { ElMessage } from "element-plus";
import { Refresh, Search } from "@element-plus/icons-vue";

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
  timeout: 8000,
});

const token = ref(localStorage.getItem("token") || "");
const userRole = ref(localStorage.getItem("user_role") || "");
const isAdmin = computed(() => userRole.value === "ADMIN");
const storedUser = localStorage.getItem("user_info");
const currentUserId = storedUser ? Number(JSON.parse(storedUser).user_id) : null;

const events = ref([]);
const pagedEvents = computed(() => {
  const start = (pagination.page - 1) * pagination.pageSize;
  const end = start + pagination.pageSize;
  return events.value.slice(start, end);
});
const venues = ref([]);
const searchForm = reactive({
  keyword: "",
  venueId: null,
  status: "",
  dateRange: [],
  ownOnly: false,
});
const resourceList = ref([]);
const loadingEvents = ref(false);
const loadingVenues = ref(false);
const loadingResources = ref(false);
const dialogVisible = ref(false);
const submitting = ref(false);
const editingEventId = ref(null);
const detailsDialogVisible = ref(false);
const detailLoading = ref(false);
const resourceDetails = ref([]);
const detailTitle = ref("");
const pagination = reactive({
  page: 1,
  pageSize: 10,
});

const form = reactive({
  title: "",
  venueId: null,
  dateRange: [],
  resources: {},
});

const canSubmit = computed(
  () => form.title.trim() && form.venueId && form.dateRange.length === 2
);

const setAuthHeader = () => {
  if (token.value) {
    api.defaults.headers.common.Authorization = `Bearer ${token.value}`;
  } else {
    delete api.defaults.headers.common.Authorization;
  }
};
setAuthHeader();

const formatForDisplay = (value) => {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
};

const fetchVenues = async () => {
  loadingVenues.value = true;
  try {
    const { data } = await api.get("/api/venues");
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
    form.resources = {};
    resourceList.value.forEach((res) => {
      form.resources[res.resource_id] = { checked: false, quantity: 1 };
    });
  } catch (error) {
    ElMessage.error("Failed to load resources");
  } finally {
    loadingResources.value = false;
  }
};

const fetchEvents = async () => {
  loadingEvents.value = true;
  try {
    const params = {};
    if (searchForm.keyword) params.keyword = searchForm.keyword;
    if (searchForm.venueId) params.venue_id = searchForm.venueId;
    if (searchForm.status) params.status = searchForm.status;
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.date_start = searchForm.dateRange[0];
      params.date_end = searchForm.dateRange[1];
    }
    if (searchForm.ownOnly) params.own_only = true;

    const { data } = await api.get("/api/events", { params });
    events.value = data.map((row) => {
      const start = row.start_time || row.start;
      const end = row.end_time || row.end;
      return {
        ...row,
        venue_name: row.venue_name || row.venue,
        venue_id: row.venue_id || row.venueId,
        user_name: row.user_name || row.organizer,
        isOwner: row.user_id !== undefined ? Number(row.user_id) === currentUserId : false,
        start_time_display: formatForDisplay(start),
        end_time_display: formatForDisplay(end),
      };
    });
    pagination.page = 1;
  } catch (error) {
    ElMessage.error("Failed to load events");
  } finally {
    loadingEvents.value = false;
  }
};

const resetSearch = () => {
  searchForm.keyword = "";
  searchForm.venueId = null;
  searchForm.status = "";
  searchForm.dateRange = [];
  searchForm.ownOnly = false;
  fetchEvents();
};

const openBooking = async () => {
  editingEventId.value = null;
  dialogVisible.value = true;
  if (!venues.value.length) {
    await fetchVenues();
  }
  if (!resourceList.value.length) {
    await fetchResources();
  }
};

const resetForm = () => {
  form.title = "";
  form.venueId = null;
  form.dateRange = [];
  editingEventId.value = null;
  Object.keys(form.resources || {}).forEach((rid) => {
    form.resources[rid].checked = false;
    form.resources[rid].quantity = 1;
  });
};

const emitStatsRefresh = () => {
  window.dispatchEvent(new CustomEvent("stats-refresh"));
};

const handleSubmit = async () => {
  if (!canSubmit.value) {
    ElMessage.warning("Please complete all fields");
    return;
  }

  submitting.value = true;
  try {
    const [start, end] = form.dateRange;
    const selectedResources = Object.entries(form.resources || {})
      .filter(([, val]) => val.checked && val.quantity > 0)
      .map(([resource_id, val]) => ({
        resource_id: Number(resource_id),
        quantity: val.quantity,
      }));

    const payload = {
      venue_id: form.venueId,
      title: form.title.trim(),
      start_time: start,
      end_time: end,
      resources: selectedResources,
    };

    if (editingEventId.value) {
      await api.put(`/api/events/${editingEventId.value}/resubmit`, payload, {
        headers: { Authorization: `Bearer ${token.value}` },
      });
      ElMessage.success("Resubmitted");
    } else {
      await api.post("/api/book", payload, {
        headers: { Authorization: `Bearer ${token.value}` },
      });
      ElMessage.success("Success");
    }
    dialogVisible.value = false;
    resetForm();
    fetchEvents();
    emitStatsRefresh();
  } catch (error) {
    if (error?.response?.status === 409) {
      ElMessage.error("Time conflict detected! Please choose another time.");
    } else if (error?.response?.status === 401) {
      ElMessage.error("Session expired. Please login again.");
    } else {
      ElMessage.error("Failed to create booking");
    }
  } finally {
    submitting.value = false;
  }
};

const openResubmit = async (row) => {
  editingEventId.value = row.event_id;
  form.title = row.title;
  form.venueId = row.venue_id || row.venueId || row.venue;
  form.dateRange = [row.start || row.start_time, row.end || row.end_time];
  dialogVisible.value = true;
  if (!venues.value.length) {
    await fetchVenues();
  }
  if (!resourceList.value.length) {
    await fetchResources();
  }
};

const approveEvent = async (eventId) => {
  if (!isAdmin.value) return;
  try {
    await api.put(`/api/events/${eventId}/approve`, null, {
      headers: { Authorization: `Bearer ${token.value}` },
    });
    ElMessage.success("Event approved");
    fetchEvents();
    emitStatsRefresh();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to approve event");
  }
};

const rejectEvent = async (eventId) => {
  if (!isAdmin.value) return;
  try {
    await api.put(`/api/events/${eventId}/reject`, null, {
      headers: { Authorization: `Bearer ${token.value}` },
    });
    ElMessage.success("Event rejected");
    fetchEvents();
    emitStatsRefresh();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to reject event");
  }
};

const cancelEvent = async (eventId) => {
  try {
    await api.put(`/api/events/${eventId}/cancel`, null, {
      headers: { Authorization: `Bearer ${token.value}` },
    });
    ElMessage.success("Cancelled");
    fetchEvents();
    emitStatsRefresh();
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to cancel");
  }
};

const viewResources = async (row) => {
  if (!isAdmin.value) return;
  detailTitle.value = row.title || "Resources";
  detailsDialogVisible.value = true;
  detailLoading.value = true;
  resourceDetails.value = [];
  try {
    const { data } = await api.get(`/api/events/${row.event_id}/resources`, {
      headers: { Authorization: `Bearer ${token.value}` },
    });
    resourceDetails.value = data || [];
  } catch (error) {
    ElMessage.error(error?.response?.data?.error || "Failed to load resources");
  } finally {
    detailLoading.value = false;
  }
};

onMounted(() => {
  fetchEvents();
  fetchVenues();
  fetchResources();
});
</script>

<style scoped>
.page-shell {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-card,
.table-card {
  background: #ffffff;
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
}

.hero-card {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 16px;
  align-items: center;
}

.hero-copy h1 {
  margin: 4px 0;
  font-size: 24px;
}

.hero-actions {
  display: flex;
  gap: 10px;
  align-items: center;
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

.table-card .table-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.search-card {
  margin-bottom: 12px;
}
.search-form :deep(.status-select) {
  width: 180px;
}

.table-card h3 {
  margin: 0;
  font-size: 18px;
}

.table-card :deep(.el-table) {
  font-size: 13px;
}

.table-card :deep(.el-table th),
.table-card :deep(.el-table td) {
  padding: 10px 8px;
}

.table-card :deep(.el-table .cell) {
  white-space: nowrap;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.resource-section {
  margin-top: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 12px;
  background: #f9fafb;
}

.resource-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-weight: 600;
  color: #0f172a;
}

@media (max-width: 820px) {
  .hero-card {
    grid-template-columns: 1fr;
  }
  .hero-actions {
    justify-content: flex-start;
  }
}
</style>
