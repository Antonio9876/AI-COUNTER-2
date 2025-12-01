<script>
  import { onMount, onDestroy } from 'svelte';
  import { t } from '../lib/i18n/index.js';
  import { device } from '../lib/stores/device.js';
  import { stats, totalDetected, genderDistribution } from '../lib/stores/stats.js';
  import { auth } from '../lib/stores/auth.js';
  import { statsApi, eventsApi, deviceApi } from '../lib/api.js';
  
  import StatCard from '../lib/components/StatCard.svelte';
  import TrafficChart from '../lib/components/TrafficChart.svelte';
  import LiveFeed from '../lib/components/LiveFeed.svelte';
  import AIReportModal from '../lib/components/AIReportModal.svelte';
  
  let ws = null;
  let showAIModal = false;
  let trafficChart;
  
  // Load initial data from API
  async function loadData() {
    if (!$device.deviceId) return;
    
    try {
      // 1. Get Device Status (Online/Offline) explicitly
      const deviceInfo = await deviceApi.get($device.deviceId);
      device.updateStatus(deviceInfo.is_online, deviceInfo.camera_resolution);

      // 2. Get Current Stats (Active people, FPS)
      const currentStats = await statsApi.current($device.deviceId);
      stats.updateStats(currentStats);
      
      // 3. Get Recent Events (Fill the feed)
      const events = await eventsApi.recent($device.deviceId);
      // Clear existing events before adding new ones to avoid duplicates on re-render
      stats.reset(); 
      events.reverse().forEach(event => {
        stats.addEvent(event);
      });
      // Re-apply current stats after reset
      stats.updateStats(currentStats);

    } catch (err) {
      console.error('Failed to load data:', err);
    }
  }
  
  function connectWebSocket() {
    if (!$device.deviceId || !$auth.token) return;
    
    // Close existing connection if any
    if (ws) ws.close();

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/${$device.deviceId}?token=${$auth.token}`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
      console.log('WebSocket connected');
    };
    
    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        handleWebSocketMessage(message);
      } catch (err) {
        console.error('Failed to parse WebSocket message:', err);
      }
    };
    
    ws.onclose = () => {
      console.log('WebSocket disconnected');
      // Only reconnect if we are still on this page
      if (window.location.pathname === '/' || window.location.pathname === '/dashboard') {
          setTimeout(connectWebSocket, 3000);
      }
    };
    
    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
    };
  }
  
  function handleWebSocketMessage(message) {
    if (message.type === 'statistics') {
      stats.updateStats(message.data);
      // If we are getting stats, the device is definitely online
      device.updateStatus(true); 
    } 
    else if (message.type === 'events' || message.type === 'event' || message.type === 'person_detected') {
      stats.addEvent(message.data);
      if (trafficChart) {
          // Update chart in real-time (optional, usually handled by stats update)
      }
    } 
    else if (message.type === 'status') {
      device.updateStatus(
        message.data.status === 'online',
        message.data.camera_resolution
      );
    }
  }
  
  onMount(() => {
    loadData();
    connectWebSocket();
  });
  
  onDestroy(() => {
    if (ws) {
      ws.onclose = null; // Prevent reconnect loop after destroy
      ws.close();
    }
  });
</script>

<div class="dashboard">
  <header class="dashboard-header">
    <div class="header-left">
      <h1>{$t('dashboard')}</h1>
      <div class="status-badges">
        {#if $device.isOnline}
          <span class="badge online">
            <span class="status-dot"></span>
            {$t('online')}
          </span>
        {:else}
          <span class="badge offline">
            <span class="status-dot"></span>
            {$t('offline')}
          </span>
        {/if}
        <span class="badge resolution">{$device.cameraResolution}</span>
      </div>
    </div>
    <div class="header-right">
      <button class="ai-btn" on:click={() => showAIModal = true}>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/>
          <path d="M12 6v6l4 2"/>
        </svg>
        {$t('generateAiReport')}
      </button>
    </div>
  </header>
  
  <div class="stats-grid">
    <StatCard 
      title={$t('activeNow')} 
      value={$stats.activePeople} 
      subtitle={$t('liveTracking')}
      icon="people"
    />
    <StatCard 
      title={$t('totalDetected')} 
      value={$totalDetected} 
      subtitle={$t('uniqueIdsSinceBoot')}
      icon="counter"
      trend="up"
    />
    <StatCard 
      title={$t('genderDistribution')} 
      value="{$genderDistribution}%" 
      subtitle={$t('maleFemale')}
      icon="gender"
    />
    <StatCard 
      title={$t('fps')} 
      value={$stats.fps.toFixed(1)} 
      subtitle={$t('inferenceSpeed')}
      icon="speed"
      trend="up"
    />
  </div>
  
  <div class="main-grid">
    <div class="chart-section">
      <TrafficChart bind:this={trafficChart} />
    </div>
    <div class="feed-section">
      <LiveFeed />
    </div>
  </div>
</div>

<AIReportModal bind:show={showAIModal} />

<style>
  .dashboard {
    flex: 1;
    padding: 1.5rem;
    overflow-y: auto;
  }
  
  .dashboard-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 1.5rem;
  }
  
  .header-left h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: #f0f6fc;
    margin: 0 0 0.5rem 0;
  }
  
  .status-badges {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
  }
  
  .badge {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.35rem 0.75rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
  }
  
  .badge.online {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
  }
  
  .badge.offline {
    background: rgba(107, 114, 128, 0.15);
    color: #6b7280;
  }
  
  .badge.resolution {
    background: rgba(99, 102, 241, 0.15);
    color: #6366f1;
  }
  
  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
  }
  
  .badge.online .status-dot {
    animation: pulse 2s ease-in-out infinite;
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
  
  .header-right {
    display: flex;
    gap: 0.75rem;
  }
  
  .ai-btn {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.6rem 1rem;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    background: linear-gradient(135deg, #ec4899 0%, #6366f1 100%);
    border: none;
    color: white;
  }
  
  .ai-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(236, 72, 153, 0.4);
  }
  
  .ai-btn svg {
    width: 16px;
    height: 16px;
  }
  
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
  }
  
  .main-grid {
    display: grid;
    grid-template-columns: 1fr 320px;
    gap: 1rem;
    min-height: 350px;
  }
  
  .chart-section {
    min-width: 0;
  }
  
  .feed-section {
    min-width: 0;
  }
  
  @media (max-width: 1200px) {
    .stats-grid {
      grid-template-columns: repeat(2, 1fr);
    }
    
    .main-grid {
      grid-template-columns: 1fr;
    }
  }
  
  @media (max-width: 768px) {
    .dashboard-header {
      flex-direction: column;
      gap: 1rem;
    }
    
    .header-right {
      width: 100%;
      flex-direction: column;
    }
    
    .stats-grid {
      grid-template-columns: 1fr;
    }
  }
</style>