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
    if (!$device.deviceId) {
      console.error('No device ID set');
      return;
    }
    
    try {
      // 1. Get Device Status
      const deviceInfo = await deviceApi.get($device.deviceId);
      if (deviceInfo) {
        device.updateStatus(deviceInfo.is_online, deviceInfo.camera_resolution);
      }

      // 2. Get Current Stats
      const currentStats = await statsApi.current($device.deviceId);
      stats.updateStats(currentStats);
      console.log('[Dashboard] Loaded stats:', currentStats);
      
      // 3. Get Recent Events
      const events = await eventsApi.recent($device.deviceId);
      console.log('[Dashboard] Loaded events:', events.length);
      stats.reset(); 
      events.reverse().forEach(event => {
        stats.addEvent(event);
      });
      stats.updateStats(currentStats);

    } catch (err) {
      console.error('Failed to load data:', err);
    }
  }
  
  function connectWebSocket() {
    if (!$device.deviceId) return;
    
    if (ws) ws.close();

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.hostname}:8000/ws/${$device.deviceId}`;
    
    console.log('[WebSocket] Connecting to:', wsUrl);
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
      console.log('[WebSocket] Connected');
    };
    
    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        handleWebSocketMessage(message);
      } catch (err) {
        console.error('[WebSocket] Failed to parse message:', err);
      }
    };
    
    ws.onclose = () => {
      console.log('[WebSocket] Disconnected');
      if (window.location.pathname === '/' || window.location.pathname === '/dashboard') {
        setTimeout(connectWebSocket, 3000);
      }
    };
    
    ws.onerror = (err) => {
      console.error('[WebSocket] Error:', err);
    };
  }
  
  function handleWebSocketMessage(message) {
    console.log('[WebSocket] Received:', message.type, message.data);
    
    if (message.type === 'statistics') {
      stats.updateStats(message.data);
      device.updateStatus(true); 
    } 
    else if (message.type === 'events' || message.type === 'event' || message.type === 'person_detected') {
      stats.addEvent(message.data);
      
      if (trafficChart) {
        trafficChart.addDataPoint(message.data.gender);
      }
    } 
    else if (message.type === 'status') {
      device.updateStatus(
        message.data.status === 'online',
        message.data.camera_resolution
      );
    }
  }
  
  onMount(async () => {
    if (!$device || !$device.deviceId) {
      console.error('No device selected');
      return; // Just stop, don't redirect
    }
    
    await loadData();
    connectWebSocket();
  });

  onDestroy(() => {
    if (ws) {
      ws.onclose = null;
      ws.close();
    }
  });
</script>

<div class="dashboard">
  {#if !$device || !$device.deviceId}
    <div style="padding: 2rem; text-align: center; color: white;">
      <h2>No device selected</h2>
      <p>Please <a href="/devices" style="color: #6366f1;">select a device</a> first.</p>
    </div>
  {:else}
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
          <span class="badge device-id">ID: {$device.deviceId}</span>
        </div>
      </div>
      <div class="header-right">
        <button class="ai-btn" on:click={() => showAIModal = true}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            ircle cx="12" cy="12" r="10"/>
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
  {/if}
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
  
  .badge.device-id {
    background: rgba(156, 163, 175, 0.15);
    color: #9ca3af;
    font-family: monospace;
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
