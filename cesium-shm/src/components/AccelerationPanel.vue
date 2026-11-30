
<template>
  <section class="acc-panel">
    <div class="panel-header">
      <h2>Acceleration Monitoring</h2>

      <button :disabled="loading" @click="loadData">
        {{ loading ? 'Loading...' : 'Refresh' }}
      </button>
    </div>

    <div class="filters">
      <label>
        Node
        <select v-model="node">
          <option value="1">Node 1</option>
          <option value="2">Node 2</option>
          <option value="3">Node 3</option>
        </select>
      </label>

      <label>
        Time range
        <select v-model.number="minutes">
          <option :value="1">Last 1 minute</option>
          <option :value="5">Last 5 minutes</option>
          <option :value="15">Last 15 minutes</option>
          <option :value="60">Last 1 hour</option>
          <option :value="1440">Last 24 hours</option>
          <option :value="10080">Last 7 days</option>
        </select>
      </label>
    </div>

    
<div class="data-content">
  <p v-if="error" class="error">{{ error }}</p>

  <template v-else>
    <div class="summary">
      <span>Node: {{ result?.node ?? node }}</span>
      <span>Records: {{ result?.count ?? 0 }}</span>
      <span>Range: {{ result?.minutes ?? minutes }} min</span>
      <span v-if="loading" class="updating">Updating...</span>
    </div>

    <p v-if="!result">
      Loading acceleration data...
    </p>

    <p v-else-if="!result.count">
      No acceleration data found.
    </p>

    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>Node</th>
            <th>Acc X (g)</th>
            <th>Acc Y (g)</th>
            <th>Acc Z (g)</th>
            <th>Gyro X (°/s)</th>
            <th>Gyro Y (°/s)</th>
            <th>Gyro Z (°/s)</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="(item, index) in result.data"
            :key="`${item.time}-${item.node}-${index}`"
          >
            <td>{{ formatTime(item.time) }}</td>
            <td>{{ item.node }}</td>
            <td>{{ item.acc_x }}</td>
            <td>{{ item.acc_y }}</td>
            <td>{{ item.acc_z }}</td>
            <td>{{ item.gyro_x }}</td>
            <td>{{ item.gyro_y }}</td>
            <td>{{ item.gyro_z }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <p v-if="result" class="footer">
      Showing {{ result.data.length }} returned records.
    </p>
  </template>
</div>
</section>
</template>



<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { getAcceleration } from '../api/acceleration'

const node = ref('1')
const minutes = ref(15)

const result = ref(null)
const loading = ref(false)
const error = ref('')

let requestId = 0
let refreshTimer = null

function formatTime(value) {
  return new Date(value).toLocaleString()
}


async function loadData() {
  // 避免上一次请求尚未完成时重复发起请求
  if (loading.value) return

  loading.value = true
  error.value = ''

  try {
    const data = await getAcceleration({
      minutes: minutes.value,
      node: node.value,
      limit: 2000,
    })

    // 只更新数据，不重建整个面板
    result.value = data
  } catch (err) {
    error.value = err.message || 'Failed to load acceleration data.'
  } finally {
    loading.value = false
  }
}


watch([node, minutes], loadData)

onMounted(() => {
  loadData()
  refreshTimer = setInterval(loadData, 15000)
})

onBeforeUnmount(() => {
  requestId++
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped>
.data-content {
  min-height: 120px;
}

.updating {
  color: #94a3b8;
  font-size: 12px;
}

.acc-panel {
  padding: 20px;
  color: #e5e7eb;
  background: #172033;
  border-radius: 10px;
}

.panel-header,
.filters,
.summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.panel-header h2 {
  margin: 0;
  font-size: 20px;
}

button,
select {
  padding: 8px 12px;
  border: 1px solid #475569;
  border-radius: 5px;
}

button {
  cursor: pointer;
}

button:disabled {
  cursor: wait;
  opacity: 0.6;
}

.filters {
  justify-content: flex-start;
  margin: 20px 0;
}

.filters label {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary {
  justify-content: flex-start;
  margin-bottom: 12px;
  color: #cbd5e1;
  font-size: 13px;
}

.table-wrap {
  max-height: 420px;
  overflow: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th,
td {
  padding: 9px 10px;
  text-align: left;
  border-bottom: 1px solid #334155;
  white-space: nowrap;
}

th {
  position: sticky;
  top: 0;
  background: #243047;
}

.error {
  color: #fca5a5;
}

.footer {
  margin-bottom: 0;
  color: #94a3b8;
  font-size: 12px;
}
</style>
