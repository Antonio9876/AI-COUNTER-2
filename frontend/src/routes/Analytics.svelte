<script>
  import { onMount, onDestroy, tick } from 'svelte';
  import { t } from '../lib/i18n/index.js';
  import { device } from '../lib/stores/device.js';
  import { statsApi } from '../lib/api.js';
  import Chart from 'chart.js/auto';
  
  let genderChartCanvas;
  let hourlyChartCanvas;
  let genderChart = null;
  let hourlyChart = null;
  
  let loading = true;
  let timeRange = 'day';
  let chartData = null;
  let totalMales = 0;
  let totalFemales = 0;
  let peakHour = 'N/A';
  let avgPerHour = 0;

  // New Date Selection Variables
  let startDate = '';
  let endDate = '';
  
  async function loadAnalyticsData() {
    if (!$device.deviceId) return;
    
    loading = true;
    
    try {
      let response;
      if (timeRange === 'custom' && startDate && endDate) {
        const startISO = new Date(startDate).toISOString();
        const endObj = new Date(endDate);
        endObj.setHours(23, 59, 59);
        const endISO = endObj.toISOString();
        response = await statsApi.chart($device.deviceId, 'custom', startISO, endISO);
      } else {
        response = await statsApi.chart($device.deviceId, timeRange);
      }

      chartData = response.data;
      
      // Calculate totals
      totalMales = chartData.reduce((sum, d) => sum + d.males, 0);
      totalFemales = chartData.reduce((sum, d) => sum + d.females, 0);
      
      // Find peak
      const maxPoint = chartData.reduce((max, d) => 
        d.total > max.total ? d : max, { total: 0, label: 'N/A' }
      );
      peakHour = maxPoint.label;
      
      // Calculate average
      avgPerHour = chartData.length > 0 ? Math.round((totalMales + totalFemales) / chartData.length) : 0;
      
    } catch (err) {
      console.error('Failed to load analytics data:', err);
    } finally {
      loading = false;
      await tick();
      // Ensure charts are initialized or updated
      if (!genderChart || !hourlyChart) {
        initCharts();
      } else {
        updateCharts();
      }
    }
  }
  
  function initCharts() {
    // Gender distribution pie chart
    if (genderChartCanvas && !genderChart) {
      const ctx = genderChartCanvas.getContext('2d');
      genderChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['Male', 'Female'],
          datasets: [{
            data: [totalMales, totalFemales], // Use current data
            backgroundColor: ['#6366f1', '#ec4899'],
            borderWidth: 0,
            hoverOffset: 4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '70%',
          plugins: {
            legend: {
              position: 'bottom',
              labels: {
                color: '#8b949e',
                usePointStyle: true,
                padding: 20
              }
            }
          }
        }
      });
    }
    
    // Hourly/Trend bar chart
    if (hourlyChartCanvas && !hourlyChart) {
      const ctx = hourlyChartCanvas.getContext('2d');
      hourlyChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: chartData ? chartData.map(d => d.label) : [],
          datasets: [
            {
              label: 'Male',
              data: chartData ? chartData.map(d => d.males) : [],
              backgroundColor: 'rgba(99, 102, 241, 0.8)',
              borderRadius: 4
            },
            {
              label: 'Female',
              data: chartData ? chartData.map(d => d.females) : [],
              backgroundColor: 'rgba(236, 72, 153, 0.8)',
              borderRadius: 4
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'top',
              align: 'end',
              labels: {
                color: '#8b949e',
                usePointStyle: true,
                padding: 15
              }
            }
          },
          scales: {
            x: {
              stacked: true,
              grid: {
                display: false
              },
              ticks: {
                color: '#6b7280'
              }
            },
            y: {
              stacked: true,
              beginAtZero: true,
              grid: {
                color: 'rgba(99, 102, 241, 0.1)'
              },
              ticks: {
                color: '#6b7280'
              }
            }
          }
        }
      });
    }
  }
  
  function updateCharts() {
    if (!chartData) return;
    
    // Update gender chart
    if (genderChart) {
      genderChart.data.datasets[0].data = [totalMales, totalFemales];
      genderChart.update();
    }
    
    // Update hourly/trend chart
    if (hourlyChart) {
      hourlyChart.data.labels = chartData.map(d => d.label);
      hourlyChart.data.datasets[0].data = chartData.map(d => d.males);
      hourlyChart.data.datasets[1].data = chartData.map(d => d.females);
      hourlyChart.update();
    }
  }
  
  function changeTimeRange(range) {
    timeRange = range;
    loadAnalyticsData();
  }

  function applyCustomRange() {
    if (startDate && endDate) {
      timeRange = 'custom';
      loadAnalyticsData();
    }
  }
  
  onMount(() => {
    const today = new Date();
    const lastWeek = new Date();
    lastWeek.setDate(today.getDate() - 7);
    endDate = today.toISOString().split('T')[0];
    startDate = lastWeek.toISOString().split('T')[0];

    loadAnalyticsData();
  });
  
  onDestroy(() => {
    if (genderChart) genderChart.destroy();
    if (hourlyChart) hourlyChart.destroy();
  });
</script>

<div class="analytics">
  <header class="analytics-header">
    <div class="header-left">
      <h1>{$t('analytics')}</h1>
      <p class="subtitle">{$t('historicalData')}</p>
    </div>
    <div class="header-right">
      <!-- Standard Ranges -->
      <div class="time-range-selector">
        <button 
          class:active={timeRange === 'minute'}
          on:click={() => changeTimeRange('minute')}
        >
          {$t('minute')}
        </button>
        <button 
          class:active={timeRange === 'hour'}
          on:click={() => changeTimeRange('hour')}
        >
          {$t('hour')}
        </button>
        <button 
          class:active={timeRange === 'day'}
          on:click={() => changeTimeRange('day')}
        >
          {$t('day')}
        </button>
        <button 
          class:active={timeRange === 'month'}
          on:click={() => changeTimeRange('month')}
        >
          {$t('month')}
        </button>
        <button 
          class:active={timeRange === 'year'}
          on:click={() => changeTimeRange('year')}
        >
          {$t('year')}
        </button>
      </div>
    </div>
  </header>

  <!-- Custom Date Picker Row -->
  <div class="date-picker-row">
    <div class="custom-inputs">
      <span class="label">Custom:</span>
      <input type="date" bind:value={startDate} class="date-input" />
      <span class="separator">to</span>
      <input type="date" bind:value={endDate} class="date-input" />
      <button 
        class="apply-btn" 
        class:active={timeRange === 'custom'}
        on:click={applyCustomRange}
      >
        Apply
      </button>
    </div>
  </div>
  
  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p>Loading analytics data...</p>
    </div>
  {:else}
    <div class="analytics-grid">
      <div class="summary-cards">
        <div class="summary-card">
          <span class="card-label">Total People</span>
          <span class="card-value">{totalMales + totalFemales}</span>
        </div>
        <div class="summary-card">
          <span class="card-label">Total Males</span>
          <span class="card-value male">{totalMales}</span>
        </div>
        <div class="summary-card">
          <span class="card-label">Total Females</span>
          <span class="card-value female">{totalFemales}</span>
        </div>
        <div class="summary-card">
          <span class="card-label">Peak Time</span>
          <span class="card-value">{peakHour}</span>
        </div>
        <div class="summary-card">
          <span class="card-label">Avg per Period</span>
          <span class="card-value">{avgPerHour}</span>
        </div>
      </div>
      
      <div class="charts-row">
        <div class="chart-card gender-chart">
          <h3>{$t('genderDistribution')}</h3>
          <div class="chart-container">
            <canvas bind:this={genderChartCanvas}></canvas>
          </div>
          <div class="gender-legend">
            <div class="legend-item">
              <span class="dot male"></span>
              <span class="label">{$t('male')}</span>
              <span class="value">{totalMales} ({totalMales + totalFemales > 0 ? Math.round(totalMales / (totalMales + totalFemales) * 100) : 0}%)</span>
            </div>
            <div class="legend-item">
              <span class="dot female"></span>
              <span class="label">{$t('female')}</span>
              <span class="value">{totalFemales} ({totalMales + totalFemales > 0 ? Math.round(totalFemales / (totalMales + totalFemales) * 100) : 0}%)</span>
            </div>
          </div>
        </div>
        
        <div class="chart-card hourly-chart">
          <h3>{$t('trafficTrend')}</h3>
          <div class="chart-container tall">
            <canvas bind:this={hourlyChartCanvas}></canvas>
          </div>
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .analytics {
    flex: 1;
    padding: 1.5rem;
    overflow-y: auto;
  }
  
  .analytics-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 1rem;
  }
  
  .header-left h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: #f0f6fc;
    margin: 0;
  }
  
  .subtitle {
    color: #8b949e;
    font-size: 0.9rem;
    margin: 0.25rem 0 0 0;
  }
  
  .time-range-selector {
    display: flex;
    gap: 0.25rem;
    background: rgba(0, 0, 0, 0.3);
    padding: 0.25rem;
    border-radius: 8px;
  }
  
  .time-range-selector button {
    padding: 0.5rem 1rem;
    background: transparent;
    border: none;
    border-radius: 6px;
    color: #8b949e;
    font-size: 0.8rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  .time-range-selector button:hover {
    color: #f0f6fc;
  }
  
  .time-range-selector button.active {
    background: #6366f1;
    color: white;
  }

  /* Date Picker Styles */
  .date-picker-row {
    background: rgba(30, 41, 59, 0.5);
    padding: 0.75rem;
    border-radius: 8px;
    margin-bottom: 1.5rem;
    border: 1px solid rgba(99, 102, 241, 0.1);
    display: flex;
    align-items: center;
  }

  .custom-inputs {
    display: flex;
    align-items: center;
    gap: 0.75rem;
  }

  .label {
    color: #8b949e;
    font-size: 0.9rem;
  }

  .date-input {
    background: #0d1117;
    border: 1px solid #30363d;
    color: #c9d1d9;
    padding: 0.4rem 0.6rem;
    border-radius: 6px;
    font-family: inherit;
    color-scheme: dark;
  }

  .date-input:focus {
    border-color: #6366f1;
    outline: none;
  }

  .apply-btn {
    background: #6366f1;
    color: white;
    border: none;
    padding: 0.4rem 1rem;
    border-radius: 6px;
    font-size: 0.9rem;
    cursor: pointer;
    transition: background 0.2s;
  }

  .apply-btn:hover {
    background: #4f46e5;
  }

  .apply-btn.active {
    background: #22c55e; /* Green to indicate custom is active */
  }
  
  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 300px;
    gap: 1rem;
    color: #8b949e;
  }
  
  .spinner {
    width: 40px;
    height: 40px;
    border: 3px solid rgba(99, 102, 241, 0.3);
    border-top-color: #6366f1;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
  
  .analytics-grid {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
  }
  
  .summary-cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 1rem;
  }
  
  .summary-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .card-label {
    font-size: 0.8rem;
    color: #8b949e;
  }
  
  .card-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: #f0f6fc;
  }
  
  .card-value.male {
    color: #6366f1;
  }
  
  .card-value.female {
    color: #ec4899;
  }
  
  .charts-row {
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 1rem;
  }
  
  .chart-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem;
  }
  
  .chart-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0 0 1rem 0;
  }
  
  .chart-container {
    height: 200px;
    position: relative;
  }
  
  .chart-container.tall {
    height: 300px;
  }
  
  .gender-legend {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    margin-top: 1rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .legend-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  
  .legend-item .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }
  
  .legend-item .dot.male {
    background: #6366f1;
  }
  
  .legend-item .dot.female {
    background: #ec4899;
  }
  
  .legend-item .label {
    flex: 1;
    color: #8b949e;
    font-size: 0.85rem;
  }
  
  .legend-item .value {
    color: #f0f6fc;
    font-weight: 600;
    font-size: 0.85rem;
  }
  
  @media (max-width: 1200px) {
    .summary-cards {
      grid-template-columns: repeat(3, 1fr);
    }
    
    .charts-row {
      grid-template-columns: 1fr;
    }
  }
  
  @media (max-width: 768px) {
    .analytics-header {
      flex-direction: column;
      gap: 1rem;
    }
    
    .time-range-selector {
      flex-wrap: wrap;
    }
    
    .summary-cards {
      grid-template-columns: repeat(2, 1fr);
    }
    
    .date-picker-row {
      flex-direction: column;
      align-items: flex-start;
    }
    
    .custom-inputs {
      flex-wrap: wrap;
    }
  }
</style>