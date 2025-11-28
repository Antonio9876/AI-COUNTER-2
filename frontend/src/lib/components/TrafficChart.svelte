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
  
  const ranges = ['minute', 'hour', 'day', 'month', 'year'];
  
  async function loadChartData() {
    if (!$device.deviceId) return;
    
    loading = true;
    try {
      const response = await statsApi.chart($device.deviceId, selectedRange);
      updateChart(response.data);
    } catch (err) {
      console.error('Failed to load chart data:', err);
    } finally {
      loading = false;
    }
  }
  
  function updateChart(data) {
    if (!chart) return;
    
    const labels = data.map(d => d.label);
    const males = data.map(d => d.males);
    const females = data.map(d => d.females);
    
    chart.data.labels = labels;
    chart.data.datasets[0].data = males;
    chart.data.datasets[1].data = females;
    chart.update('none');
  }
  
  function initChart() {
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    
    // Create gradient for male line
    const maleGradient = ctx.createLinearGradient(0, 0, 0, 250);
    maleGradient.addColorStop(0, 'rgba(99, 102, 241, 0.3)');
    maleGradient.addColorStop(1, 'rgba(99, 102, 241, 0.0)');
    
    // Create gradient for female line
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
            pointRadius: 0,
            pointHoverRadius: 6,
            pointHoverBackgroundColor: '#6366f1',
            borderWidth: 2
          },
          {
            label: 'Female',
            data: [],
            borderColor: '#ec4899',
            backgroundColor: femaleGradient,
            fill: true,
            tension: 0.4,
            pointRadius: 0,
            pointHoverRadius: 6,
            pointHoverBackgroundColor: '#ec4899',
            borderWidth: 2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
          mode: 'index',
          intersect: false
        },
        plugins: {
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: 'rgba(13, 17, 23, 0.9)',
            titleColor: '#f0f6fc',
            bodyColor: '#8b949e',
            borderColor: 'rgba(99, 102, 241, 0.3)',
            borderWidth: 1,
            padding: 12,
            displayColors: true
          }
        },
        scales: {
          x: {
            grid: {
              color: 'rgba(99, 102, 241, 0.1)',
              drawBorder: false
            },
            ticks: {
              color: '#6b7280',
              font: {
                size: 11
              },
              maxTicksLimit: 8
            }
          },
          y: {
            beginAtZero: true,
            grid: {
              color: 'rgba(99, 102, 241, 0.1)',
              drawBorder: false
            },
            ticks: {
              color: '#6b7280',
              font: {
                size: 11
              },
              stepSize: 3
            }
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
    loadChartData();
  });
  
  onDestroy(() => {
    if (chart) {
      chart.destroy();
    }
  });
  
  // Reload when device changes
  $: if ($device.deviceId && chart) {
    loadChartData();
  }
  
  // Export for external updates
  export function addDataPoint(males, females) {
    if (!chart) return;
    
    const now = new Date();
    const label = selectedRange === 'minute' 
      ? now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
      : now.toLocaleDateString();
    
    chart.data.labels.push(label);
    chart.data.datasets[0].data.push(males);
    chart.data.datasets[1].data.push(females);
    
    // Keep last 20 points
    if (chart.data.labels.length > 20) {
      chart.data.labels.shift();
      chart.data.datasets[0].data.shift();
      chart.data.datasets[1].data.shift();
    }
    
    chart.update('none');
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
  
  .range-btn:hover {
    color: #f0f6fc;
  }
  
  .range-btn.active {
    background: #6366f1;
    color: white;
  }
  
  .chart-wrapper {
    position: relative;
    height: 250px;
  }
  
  .chart-wrapper.loading canvas {
    opacity: 0.5;
  }
  
  .loading-overlay {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
  }
  
  .spinner {
    width: 32px;
    height: 32px;
    border: 3px solid rgba(99, 102, 241, 0.3);
    border-top-color: #6366f1;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
</style>
