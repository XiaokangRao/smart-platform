
<script setup>
import { onMounted, onBeforeUnmount, ref, nextTick } from 'vue'
import * as Cesium from 'cesium'
import AccelerationPanel from './components/AccelerationPanel.vue'
import ImuDataPanel from './components/ImuDataPanel.vue'

// ========================================
// API Status
// ========================================
const apiStatus = ref('Connecting Python API...')
const apiError = ref('')

// ========================================
// Navigation
// ========================================
const activePage = ref('Dashboard')

const navItems = [
  'Dashboard',
  'Assets',
  'Sensors',
  'Data Management',
  'Settings'
]

async function switchPage(page) {
  activePage.value = page

  // Return to Dashboard: restore Cesium rendering
  if (page === 'Dashboard') {
    await nextTick()

    if (viewer && !viewer.isDestroyed()) {
      viewer.resize()
      viewer.scene.requestRender()
    }
  }
}

// ========================================
// Cesium Viewer
// ========================================
let viewer = null

onMounted(async () => {

  // 1. Initialize Cesium
  viewer = new Cesium.Viewer('cesiumContainer', {
    animation: false,
    timeline: false,
    baseLayerPicker: false,
    geocoder: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    baseLayer: false
  })

  // 2. Add OpenStreetMap imagery
  viewer.imageryLayers.addImageryProvider(
    new Cesium.UrlTemplateImageryProvider({
      url: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
      credit: '© OpenStreetMap contributors'
    })
  )

  // 3. Request Python FastAPI
  try {
    const response = await fetch(
      'http://127.0.0.1:8000/api/masts'
    )

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }

    const masts = await response.json()

    if (!Array.isArray(masts) || masts.length === 0) {
      apiStatus.value = 'API Connected, but no light pole data'
      return
    }

    // 4. Add mast markers to Cesium
    for (const mast of masts) {
      const longitude = Number(mast.longitude)
      const latitude = Number(mast.latitude)
      const height = Number(mast.height ?? 0)
      const health = Number(mast.health ?? 0)

      if (
        !Number.isFinite(longitude) ||
        !Number.isFinite(latitude) ||
        !Number.isFinite(height) ||
        longitude < -180 ||
        longitude > 180 ||
        latitude < -90 ||
        latitude > 90
      ) {
        console.warn('Invalid light pole coordinates:', mast)
        continue
      }

      const markerColor =
        health >= 80
          ? Cesium.Color.LIME
          : health >= 60
            ? Cesium.Color.ORANGE
            : Cesium.Color.RED

      viewer.entities.add({
        id: mast.id,
        name: mast.name,

        position: Cesium.Cartesian3.fromDegrees(
          longitude,
          latitude,
          height
        ),

        point: {
          pixelSize: 12,
          color: markerColor,
          outlineColor: Cesium.Color.WHITE,
          outlineWidth: 2
        },

        label: {
          text: mast.name,
          font: '14px sans-serif',
          fillColor: Cesium.Color.WHITE,
          showBackground: true,
          backgroundColor: Cesium.Color.BLACK.withAlpha(0.7),
          pixelOffset: new Cesium.Cartesian2(0, -20),
          distanceDisplayCondition:
            new Cesium.DistanceDisplayCondition(0, 100000)
        },

        description: `
          <h3>${mast.name}</h3>
          <p>Device ID: ${mast.id}</p>
          <p>Health: ${health}%</p>
          <p>Longitude: ${longitude}</p>
          <p>Latitude: ${latitude}</p>
        `
      })
    }

    // 5. Zoom to all masts
    await viewer.zoomTo(viewer.entities)

    apiStatus.value = `API Connected · ${masts.length} masts`

  } catch (error) {
    console.error('Failed to retrieve masts data:', error)

    apiStatus.value = 'API Connection failed'

    apiError.value =
      'Please check whether the Python backend is running on port 8000.'
  }
})

// ========================================
// Cleanup
// ========================================
onBeforeUnmount(() => {
  if (viewer && !viewer.isDestroyed()) {
    viewer.destroy()
    viewer = null
  }
})
</script>

<template>
  <div class="app">

    <!-- ================================= -->
    <!-- Header                            -->
    <!-- ================================= -->
    <header class="topbar">

      <div class="brand">
        <h1>SHM Monitoring Platform</h1>
        <p>Vue 3 · CesiumJS · Python FastAPI</p>
      </div>

      <div class="api-status">
        <span
          class="status-dot"
          :class="{ error: apiError }"
        ></span>

        {{ apiStatus }}
      </div>

    </header>

    <!-- ================================= -->
    <!-- Top Navigation                    -->
    <!-- ================================= -->
    <nav class="navbar">

      <button
        v-for="item in navItems"
        :key="item"
        :class="{ active: activePage === item }"
        @click="switchPage(item)"
      >
        {{ item }}
      </button>

    </nav>

    <!-- ================================= -->
    <!-- Main Workspace                    -->
    <!-- ================================= -->
    <main class="workspace">

      <!-- Dashboard -->
      <!-- v-show keeps Cesium DOM alive -->
      <div
        v-show="activePage === 'Dashboard'"
        class="dashboard-page"
      >

        <section class="map-panel">

          <div id="cesiumContainer"></div>

          <div
            v-if="apiError"
            class="error-panel"
          >
            {{ apiError }}
          </div>

        </section>

        <section class="acceleration-section">
          <AccelerationPanel />
        </section>

      </div>

      <!-- Assets -->
      <div v-if="activePage === 'Assets'" class="assets-page">
        <ImuDataPanel />
      </div>

      <!-- Sensors -->
      <section
        v-if="activePage === 'Sensors'"
        class="page-panel"
      >
        <h2>Sensors</h2>

        <p>
          Sensor inventory, configuration and installation details.
        </p>
      </section>

      <!-- Data Management -->
      <section
        v-if="activePage === 'Data Management'"
        class="page-panel"
      >
        <h2>Data Management</h2>

        <p>
          Historical monitoring data and data management.
        </p>
      </section>

      <!-- Settings -->
      <section
        v-if="activePage === 'Settings'"
        class="page-panel"
      >
        <h2>Settings</h2>

        <p>
          Platform configuration and system settings.
        </p>
      </section>

    </main>

  </div>
</template>

<style>
/* ========================================
   Global
======================================== */
html,
body,
#app {
  width: 100%;
  height: 100%;
  margin: 0;
}

* {
  box-sizing: border-box;
}

body {
  font-family: Arial, sans-serif;
  background: #101722;
  color: #e8edf5;
}

/* ========================================
   App Layout
======================================== */
.app {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ========================================
   Header
======================================== */
.topbar {
  min-height: 76px;
  padding: 12px 24px;

  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;

  background: #172231;
  border-bottom: 1px solid #2d3a4c;

  flex-shrink: 0;
}

.topbar h1 {
  font-size: 20px;
  margin: 0 0 5px;
}

.topbar p {
  font-size: 12px;
  color: #9eafc5;
  margin: 0;
}

.api-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.status-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #5ce0a0;
  flex-shrink: 0;
}

.status-dot.error {
  background: #ff6262;
}

/* ========================================
   Navigation
======================================== */
.navbar {
  min-height: 48px;

  display: flex;
  align-items: stretch;

  padding: 0 24px;
  gap: 8px;

  background: #1c2939;
  border-bottom: 1px solid #2d3a4c;

  flex-shrink: 0;
}

.navbar button {
  padding: 0 20px;

  border: none;
  border-bottom: 3px solid transparent;

  background: transparent;
  color: #aebdd0;

  font-size: 13px;
  font-weight: 500;

  cursor: pointer;
  white-space: nowrap;

  transition: all 0.2s ease;
}

.navbar button:hover {
  color: #ffffff;
  background: #26364a;
}

.navbar button.active {
  color: #65a9ff;
  border-bottom-color: #3b91f7;
  font-weight: 600;
}

/* ========================================
   Workspace
======================================== */
.workspace {
  flex: 1;
  min-height: 0;

  display: flex;
  flex-direction: column;

  overflow-y: auto;
}

/* ========================================
   Dashboard
======================================== */
.dashboard-page {
  display: flex;
  flex-direction: column;

  flex: 1;
  min-height: 0;
}

.map-panel {
  position: relative;

  flex: 0 0 60vh;
  min-height: 320px;
}

#cesiumContainer {
  width: 100%;
  height: 100%;
}

.acceleration-section {
  flex: 0 0 auto;
  padding: 16px;

  background: #101722;
}

/* ========================================
   Other Pages
======================================== */
.page-panel {
  flex: 1;
  min-height: 500px;

  margin: 20px;
  padding: 28px;

  background: #172231;
  border: 1px solid #2d3a4c;
  border-radius: 8px;
}

.page-panel h2 {
  margin: 0 0 12px;
  font-size: 22px;
  color: #e8edf5;
}

.page-panel p {
  color: #9eafc5;
  font-size: 14px;
}

/* ========================================
   Error
======================================== */
.error-panel {
  position: absolute;
  top: 16px;
  left: 16px;

  padding: 12px 16px;

  background: #542c30;
  border-radius: 6px;

  z-index: 10;
  font-size: 13px;
}

/* ========================================
   Responsive
======================================== */
@media (max-width: 768px) {

  .topbar {
    padding: 12px 15px;
  }

  .topbar h1 {
    font-size: 17px;
  }

  .navbar {
    padding: 0 8px;
    gap: 0;
    overflow-x: auto;
  }

  .navbar button {
    padding: 0 13px;
  }

  .map-panel {
    flex-basis: 50vh;
  }

  .page-panel {
    margin: 12px;
    padding: 20px;
  }
}
</style>
