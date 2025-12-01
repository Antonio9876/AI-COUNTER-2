<script>
  import { onMount, onDestroy } from 'svelte';
  import { t } from '../i18n/index.js';
  import { statsApi } from '../api.js';
  import { device } from '../stores/device.js';
  import Chart from 'chart.js/auto';

  let canvas;
  let chart = null;
  let selectedRange = 'minute';
  let loading = false;
  let isEmpty = true;
  let safetyTimer;
  
  const ranges = ['minute', 'hour', 'day', 'month', 'year'];
  let dataBuckets = {}; 

  async function loadChartData() {
    if (!$device.deviceId) return;
    
    // Set loading ONLY if we are empty (prevents spinner flickering on live updates)
    if (isEmpty) loading = true;
    
    // Safety Switch: Kill spinner after 5 seconds no matter what
    clearTimeout(safetyTimer);
    safetyTimer = setTimeout(() => {
        loading = false;
    }, 5000);

    try {
      const response = await statsApi.chart($device.deviceId, selectedRange);
      
      if (response.data && response.data.length > 0) {
          processHistoricalData(response.data);
          isEmpty = false;
      } else {
          // Keep buckets for live data even if history is empty
          if (chart) {
              // Only clear if we really have nothing
              if (Object.keys(dataBuckets).length === 0) {
                  chart.data.labels = [];
                  chart.data.datasets[0].data = [];
                  chart.data.datasets[1].data = [];
                  chart.update();
              }
          }
      }
      updateChart();
    } catch (err) {
      console.error('Failed to load chart data:', err);
    } finally {
      loading = false;
    }
  }

  function processHistoricalData(data) {
      // Don't wipe dataBuckets entirely if we want to keep live data
      // But for a fresh load (range change), we usually clear.
      dataBuckets = {}; 
      data.forEach(point => {
          if (!dataBuckets[point.label]) {
              dataBuckets[point.label] = { males: 0, females: 0 };
          }
          dataBuckets[point.label].males = point.males;
          dataBuckets[point.label].females = point.females;
      });
  }
  
  function updateChart() {
    if (!chart) return;
    
    loading = false; // Force spinner off when updating

    // Sort labels to ensure time flows left-to-right
    const labels = Object.keys(dataBuckets).sort();
    const males = labels.map(l => dataBuckets[l].males);
    const females = labels.map(l => dataBuckets[l].females);
    
    const totalCount = males.reduce((a, b) => a + b, 0) + females.reduce((a, b) => a + b, 0);
    if (totalCount > 0) isEmpty = false;

    chart.data.labels = labels;
    chart.data.datasets[0].data = males;
    chart.data.datasets[1].data = females;
    chart.update('none'); 
  }
  
  function initChart() {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    const maleGradient = ctx.createLinearGradient(0, 0, 0, 250);
    maleGradient.addColorStop(0, 'rgba(99, 102, 241, 0.3)');
    maleGradient.addColorStop(1, 'rgba(99, 102, 241, 0.0)');
    
    const femaleGradient = ctx.createLinearGradient(0, 0, 0, 250);
    femaleGradient.addColorStop(0, 'rgba(236, 72, 153, 0.3)');
    femaleGradient.addColorStop(1, 'rgba(236, 72, 153, 0.0)');
    
    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: [],
        datasets: [
          {
            label: 'Male',
            data: [],
            borderColor: '#6366f1',
            backgroundColor: maleGradient,
            fill: true,
            tension: 0.4,
            pointRadius: 3,
            borderWidth: 2
          },
          {
            label: 'Female',
            data: [],
            borderColor: '#ec4899',
            backgroundColor: femaleGradient,
            fill: true,
            tension: 0.4,
            pointRadius: 3,
            borderWidth: 2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          x: {
            grid: { color: 'rgba(99, 102, 241, 0.1)', drawBorder: false },
            ticks: { color: '#6b7280', maxTicksLimit: 8 }
          },
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(99, 102, 241, 0.1)', drawBorder: false },
            ticks: { color: '#6b7280', stepSize: 1, precision: 0 }
          }
        }
      }
    });
  }
  
  function selectRange(range) {
    selectedRange = range;
    loadChartData();
  }
  
  onMount(() => {
    initChart();
    // Removed loadChartData() from here to prevent race condition.
    // The reactive statement below ($: ...) will trigger it automatically.
  });
  
  onDestroy(() => {
    clearTimeout(safetyTimer);
    if (chart) chart.destroy();
  });
  
  // This reacts to device changes OR chart initialization
  $: if ($device.deviceId && chart) {
    loadChartData();
  }
  
  export function addDataPoint(gender) {
    if (!chart) return;
    
    // Kill spinner immediately on live data
    loading = false;
    isEmpty = false;

    const now = new Date();
    let label = selectedRange === 'minute' 
      ? now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false })
      : now.toLocaleDateString();
    
    if (!dataBuckets[label]) dataBuckets[label] = { males: 0, females: 0 };

    if (gender.toLowerCase() === 'male') dataBuckets[label].males += 1;
    else dataBuckets[label].females += 1;
    
    updateChart();
  }
</script>

<div class="chart-container">
  <div class="chart-header">
    <h3>{$t('trafficTrend')}</h3>
    <div class="range-selector">
      {#each ranges as range}
        <button 
          class="range-btn"
          class:active={selectedRange === range}
          on:click={() => selectRange(range)}
        >
          {$t(range)}
        </button>
      {/each}
    </div>
  </div>
  
  <div class="chart-wrapper" class:loading>
    <canvas bind:this={canvas}></canvas>
    
    {#if loading}
      <div class="loading-overlay">
        <div class="spinner"></div>
      </div>
    {:else if isEmpty}
        <div class="empty-message">
            <span>Waiting for traffic data...</span>
        </div>
    {/if}
  </div>
</div>

<style>
  .chart-container {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem;
    backdrop-filter: blur(10px);
  }
  
  .chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
  }
  
  .chart-header h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0;
  }
  
  .range-selector {
    display: flex;
    gap: 0.25rem;
    background: rgba(0, 0, 0, 0.2);
    padding: 0.25rem;
    border-radius: 6px;
  }
  
  .range-btn {
    padding: 0.4rem 0.75rem;
    background: transparent;
    border: none;
    border-radius: 4px;
    color: #8b949e;
    font-size: 0.7rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    text-transform: uppercase;
  }
  
  .range-btn:hover { color: #f0f6fc; }
  .range-btn.active { background: #6366f1; color: white; }
  
  .chart-wrapper { position: relative; height: 250px; }
  .chart-wrapper.loading canvas { opacity: 0.5; }
  
  .loading-overlay, .empty-message {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    color: #8b949e;
    font-size: 0.9rem;
    text-align: center;
  }
  
  .spinner {
    width: 32px;
    height: 32px;
    border: 3px solid rgba(99, 102, 241, 0.3);
    border-top-color: #6366f1;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin { to { transform: rotate(360deg); } }
</style>