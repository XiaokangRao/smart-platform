
<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import FFT from 'fft.js'

const API_URL = 'http://127.0.0.1:8000/api/imu-data?limit=1000'

// IMU data
const imuData = ref([])
const loading = ref(false)
const error = ref('')
const chartRoot = ref(null)

// Six IMU channels
const channels = [
  { key: 'acc_x_g', label: 'Acc X', unit: 'g' },
  { key: 'acc_y_g', label: 'Acc Y', unit: 'g' },
  { key: 'acc_z_g', label: 'Acc Z', unit: 'g' },
  { key: 'gyro_x_dps', label: 'Gyro X', unit: '°/s' },
  { key: 'gyro_y_dps', label: 'Gyro Y', unit: '°/s' },
  { key: 'gyro_z_dps', label: 'Gyro Z', unit: '°/s' }
]

const charts = {}

// Convert date + elapsed_ms into a timestamp
function getTimestamp(item) {
  const midnight = new Date(`${item.date}T00:00:00`).getTime()
  return midnight + Number(item.elapsed_ms)
}

// Sort data chronologically
function getSortedData() {
  return [...imuData.value].sort(
    (a, b) => getTimestamp(a) - getTimestamp(b)
  )
}

// Estimate sampling frequency from timestamps
function getSamplingFrequency(data) {
  if (data.length < 2) return 50

  const intervals = []

  for (let i = 1; i < data.length; i++) {
    const dt = getTimestamp(data[i]) - getTimestamp(data[i - 1])

    if (dt > 0) {
      intervals.push(dt)
    }
  }

  if (!intervals.length) return 50

  intervals.sort((a, b) => a - b)

  const median = intervals[Math.floor(intervals.length / 2)]

  return 1000 / median
}

// FFT calculation using a Hann window
function calculateFFT(values, samplingRate) {
  const originalLength = values.length

  if (originalLength < 8) return []

  // Zero-pad to the next power of two
  const n = 2 ** Math.ceil(Math.log2(originalLength))

  const fft = new FFT(n)
  const input = new Array(n).fill(0)
  const output = fft.createComplexArray()

  // Remove DC component
  const mean =
    values.reduce((sum, value) => sum + value, 0) /
    originalLength

  // Apply Hann window
  let windowSum = 0

  for (let i = 0; i < originalLength; i++) {
    const window =
      0.5 * (1 - Math.cos(2 * Math.PI * i / (originalLength - 1)))

    input[i] = (values[i] - mean) * window
    windowSum += window
  }

  fft.realTransform(output, input)
  fft.completeSpectrum(output)

  const spectrum = []

  // One-sided amplitude spectrum
  for (let k = 0; k <= n / 2; k++) {
    const real = output[2 * k]
    const imaginary = output[2 * k + 1]

    let amplitude = Math.sqrt(
      real * real + imaginary * imaginary
    ) / windowSum

    if (k !== 0 && k !== n / 2) {
      amplitude *= 2
    }

    spectrum.push({
      frequency: k * samplingRate / n,
      amplitude
    })
  }

  return spectrum
}

// Initialise one ECharts instance
function createChart(id, option) {
  const element = chartRoot.value?.querySelector(`#${id}`)

  if (!element) return

  if (charts[id]) {
    charts[id].dispose()
  }

  charts[id] = echarts.init(element)
  charts[id].setOption(option)
}

// Time-domain chart
function createTimeOption(channel, data) {
  const points = data.map(item => [
    getTimestamp(item),
    Number(item[channel.key])
  ]).filter(point => Number.isFinite(point[1]))

  return {
    animation: false,
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: 55,
      right: 15,
      top: 25,
      bottom: 35
    },
    xAxis: {
      type: 'time',
      axisLabel: {
        color: '#91a2b8'
      },
      axisLine: {
        lineStyle: { color: '#526174' }
      }
    },
    yAxis: {
      type: 'value',
      name: channel.unit,
      nameTextStyle: { color: '#91a2b8' },
      scale: true,
      axisLabel: {
        color: '#91a2b8'
      },
      splitLine: {
        lineStyle: { color: '#344255' }
      }
    },
    series: [{
      type: 'line',
      data: points,
      showSymbol: false,
      smooth: false,
      lineStyle: {
        width: 1.3,
        color: channel.key.endsWith('_x_g') || channel.key.endsWith('_x_dps')
          ? '#36a2eb'
          : channel.key.endsWith('_y_g') || channel.key.endsWith('_y_dps')
            ? '#2ecc71'
            : '#f39c12'
      }
    }]
  }
}

// Frequency-domain chart
function createFFTOption(channel, data, samplingRate) {
  const values = data
    .map(item => Number(item[channel.key]))
    .filter(Number.isFinite)
  
  const spectrum = calculateFFT(values, samplingRate)

  return {
    animation: false,
    tooltip: {
      trigger: 'axis',
      formatter(params) {
        if (!params.length) return ''

        const point = params[0]

        return `Frequency: ${point.value[0].toFixed(3)} Hz<br/>
                Amplitude: ${point.value[1].toFixed(6)} ${channel.unit}`
      }
    },
    grid: {
      left: 55,
      right: 15,
      top: 25,
      bottom: 35
    },
    xAxis: {
      type: 'value',
      name: 'Hz',
      min: 0,
      max: samplingRate / 2,
      nameTextStyle: { color: '#91a2b8' },
      axisLabel: {
        color: '#91a2b8'
      },
      axisLine: {
        lineStyle: { color: '#526174' }
      }
    },
    yAxis: {
      type: 'value',
      name: channel.unit,
      nameTextStyle: { color: '#91a2b8' },
      min: 0,
      axisLabel: {
        color: '#91a2b8'
      },
      splitLine: {
        lineStyle: { color: '#344255' }
      }
    },
    series: [{
      type: 'line',
      data: spectrum.map(item => [
        item.frequency,
        item.amplitude
      ]),
      showSymbol: false,
      smooth: false,
      lineStyle: {
        width: 1.3,
        color: channel.key.endsWith('_x_g') || channel.key.endsWith('_x_dps')
          ? '#36a2eb'
          : channel.key.endsWith('_y_g') || channel.key.endsWith('_y_dps')
            ? '#2ecc71'
            : '#f39c12'
      },
      areaStyle: {
        opacity: 0.12
      }
    }]
  }
}

async function updateCharts() {
  await nextTick()

  const data = getSortedData()
  const samplingRate = getSamplingFrequency(data)


  for (const channel of channels) {
    const timeId = `time-${channel.key}`
    const fftId = `fft-${channel.key}`

    createChart(timeId, createTimeOption(channel, data))
    createChart(fftId, createFFTOption(channel, data, samplingRate))
  }
}

// Fetch PostgreSQL IMU data
async function fetchImuData() {
  loading.value = true
  error.value = ''

  try {
    const response = await fetch(API_URL)

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }

    const result = await response.json()

    imuData.value = result
    currentPage.value = 1

    await nextTick()

    await updateCharts()

  } catch (err) {
    console.error('获取 IMU 数据失败:', err)
    error.value = `获取 IMU 数据失败：${err.message}`
  } finally {
    loading.value = false
  }
}

// Resize charts when browser window changes
function handleResize() {
  Object.values(charts).forEach(chart => chart.resize())
}

onMounted(async () => {
  await fetchImuData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)

  Object.values(charts).forEach(chart => chart.dispose())
})

const currentPage = ref(1)
const pageSize = 50

const totalPages = computed(() =>
  Math.ceil(imuData.value.length / pageSize)
)

const paginatedData = computed(() => {
  const sorted = getSortedData().slice().reverse()
  const start = (currentPage.value - 1) * pageSize

  return sorted.slice(start, start + pageSize)
})
</script>

<template>
  <div class="imu-panel" ref="chartRoot">

    <!-- Header -->
    <div class="panel-header">
      <div>
        <h2>IMU Data Analysis</h2>
        <p>PostgreSQL · shm.public.imu_data</p>
      </div>

      <button @click="fetchImuData" :disabled="loading">
        {{ loading ? 'Loading...' : 'Refresh' }}
      </button>
    </div>

    <p v-if="loading">Loading IMU data...</p>
    <p v-if="error" class="error">{{ error }}</p>

    <template v-else-if="imuData.length > 0">

      <!-- Charts -->
      <div class="analysis-grid">

        <!-- Left: Time domain -->
        <section class="chart-section">
          <h3>Time Domain</h3>
          <p class="section-description">
            Acceleration and angular velocity time histories
          </p>

          <div
            v-for="channel in channels"
            :key="channel.key"
            class="chart-card"
          >
            <h4>{{ channel.label }} ({{ channel.unit }})</h4>
            <div
              :id="`time-${channel.key}`"
              class="chart"
            ></div>
          </div>
        </section>

        <!-- Right: Frequency domain -->
        <section class="chart-section">
          <h3>Frequency Domain (FFT)</h3>
          <p class="section-description">
            Single-sided amplitude spectra
          </p>

          <div
            v-for="channel in channels"
            :key="channel.key"
            class="chart-card"
          >
            <h4>{{ channel.label }} FFT</h4>
            <div
              :id="`fft-${channel.key}`"
              class="chart"
            ></div>
          </div>
        </section>

      </div>

      <!-- Data table -->
      <section class="data-section">
        <h3>IMU Data Table</h3>

        <div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Elapsed (ms)</th>
                <th>Acc X (g)</th>
                <th>Acc Y (g)</th>
                <th>Acc Z (g)</th>
                <th>Gyro X (°/s)</th>
                <th>Gyro Y (°/s)</th>
                <th>Gyro Z (°/s)</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="(item,index) in paginatedData" :key="item.elapsed_ms">
                <td>{{ item.date }}</td>
                <td>{{ item.elapsed_ms }}</td>
                <td>{{ Number(item.acc_x_g).toFixed(5) }}</td>
                <td>{{ Number(item.acc_y_g).toFixed(5) }}</td>
                <td>{{ Number(item.acc_z_g).toFixed(5) }}</td>
                <td>{{ Number(item.gyro_x_dps).toFixed(3) }}</td>
                <td>{{ Number(item.gyro_y_dps).toFixed(3) }}</td>
                <td>{{ Number(item.gyro_z_dps).toFixed(3) }}</td>
              </tr>
            </tbody>
          </table>
          <div class="pagination">
            <span>
              Showing
              {{ (currentPage - 1) * pageSize + 1 }} -
              {{ Math.min(currentPage * pageSize, imuData.length) }}
              of {{ imuData.length }} records
            </span>

            <div class="pagination-controls">
              <button
                :disabled="currentPage === 1"
                @click="currentPage--"
              >
                Previous
              </button>

              <span>Page {{ currentPage }} / {{ totalPages }}</span>

              <button
                :disabled="currentPage >= totalPages"
                @click="currentPage++"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </section>

    </template>

    <p v-else-if="!loading">No IMU records found.</p>

    <div class="record-count">
      Records: {{ imuData.length }}
    </div>

  </div>
</template>

<style scoped>
.imu-panel {
  padding: 24px;
  color: #e5edf7;
  min-width: 0;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.panel-header h2 {
  margin: 0;
}

.panel-header p {
  color: #91a2b8;
  font-size: 13px;
}

button {
  padding: 9px 18px;
  border: 0;
  border-radius: 5px;
  background: #2878d0;
  color: white;
  cursor: pointer;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.analysis-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.chart-section,
.data-section {
  min-width: 0;
}

.chart-section h3,
.data-section h3 {
  margin: 8px 0;
  font-size: 17px;
  color: #9fc7f5;
}

.section-description {
  margin: 0 0 12px;
  color: #91a2b8;
  font-size: 12px;
}

.chart-card {
  background: #1d2a3a;
  border: 1px solid #344255;
  border-radius: 6px;
  padding: 8px 10px;
  margin-bottom: 12px;
  min-width: 0;
}

.chart-card h4 {
  margin: 2px 0;
  font-size: 12px;
  color: #cbd8e8;
}

.chart {
  width: 100%;
  height: 155px;
}

.data-section {
  margin-top: 25px;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  white-space: nowrap;
}

th,
td {
  padding: 12px;
  text-align: right;
  border-bottom: 1px solid #344255;
}

th {
  background: #263548;
  color: #9fc7f5;
}

td:first-child,
th:first-child {
  text-align: left;
}

.error {
  color: #ff7373;
}

.record-count {
  margin-top: 15px;
  color: #91a2b8;
  font-size: 13px;
}

.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 12px 4px;
  color: #91a2b8;
  font-size: 13px;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pagination button {
  padding: 6px 14px;
  background: #26374b;
  color: #e5edf7;
  border: 1px solid #526174;
  border-radius: 4px;
  cursor: pointer;
}

.pagination button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination button:not(:disabled):hover {
  background: #344b65;
}

@media (max-width: 900px) {
  .analysis-grid {
    grid-template-columns: 1fr;
  }
}
</style>
