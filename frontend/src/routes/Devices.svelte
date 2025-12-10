<script>
  import { onMount } from 'svelte';
  import { deviceApi } from '../lib/api.js';
  import { device } from '../lib/stores/device.js';
  import { t } from '../lib/i18n/index.js';

  let devices = [];
  let loading = true;
  let error = '';
  let connecting = false;

  // Form inputs
  let deviceId = '';
  let brokerIp = '';
  let deviceName = '';

  // Load devices on mount
  onMount(async () => {
    await loadDevices();
  });

  async function loadDevices() {
    try {
      loading = true;
      error = '';
      devices = await deviceApi.list();
    } catch (e) {
      console.error('Failed to load devices:', e);
      error = e.message;
    } finally {
      loading = false;
    }
  }

  async function connectDevice() {
    if (!deviceId.trim()) {
      error = 'Device ID is required';
      return;
    }

    try {
      connecting = true;
      error = '';
      
      // Connect to device
      const response = await deviceApi.connect(
        deviceId.trim(), 
        brokerIp.trim() || null, 
        deviceName.trim() || null
      );

      // Set as current device
      device.setDevice(response);
      
      // Refresh device list after successful connection
      await loadDevices();

      // Clear form
      deviceId = '';
      brokerIp = '';
      deviceName = '';
      
      // Redirect to dashboard
      window.location.href = '/dashboard';
      
    } catch (e) {
      console.error('Failed to connect device:', e);
      error = e.message;
    } finally {
      connecting = false;
    }
  }

  function viewDashboard(dev) {
    console.log('Setting device:', dev); 
    device.setDevice(dev);
    console.log('Device set, localStorage:', localStorage.getItem('currentDevice')); 
    window.location.href = '/dashboard';
  }

  function formatLastSeen(lastSeen) {
    if (!lastSeen) return 'Never';
    const date = new Date(lastSeen);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`;
    return `${Math.floor(diffMins / 1440)}d ago`;
  }
</script>

<div class="devices-page">
  <div class="page-header">
    <h1>{$t('devices')}</h1>
    <p class="subtitle">Connect to your Jetson's MQTT Broker</p>
  </div>

  <div class="two-column-layout">
    <!-- Left Column: Connection Settings -->
    <div class="card">
      <div class="card-header">
        <div class="icon">🔌</div>
        <h2>Connection Settings</h2>
      </div>

      {#if error}
        <div class="error-message">{error}</div>
      {/if}

      <div class="form-group">
        <label for="deviceName">Device Name (Optional)</label>
        <input
          id="deviceName"
          type="text"
          bind:value={deviceName}
          placeholder="e.g. Main Entrance"
          disabled={connecting}
        />
      </div>

      <div class="form-group">
        <label for="deviceId">Device ID</label>
        <input
          id="deviceId"
          type="text"
          bind:value={deviceId}
          placeholder="e.g. jetson-lipik-01"
          disabled={connecting}
        />
        <small>Must match the 'device_id' in your Python script.</small>
      </div>

      <div class="form-group">
        <label for="brokerIp">Jetson IP Address (MQTT Broker)</label>
        <input
          id="brokerIp"
          type="text"
          bind:value={brokerIp}
          placeholder="e.g. 192.168.1.15"
          disabled={connecting}
        />
        <small>IP address where Mosquitto is running.</small>
      </div>

      <button 
        on:click={connectDevice} 
        class="btn-primary"
        disabled={connecting || !deviceId.trim()}
      >
        {connecting ? 'Connecting...' : 'Connect & Listen'}
      </button>
    </div>

    <!-- Right Column: Saved Devices -->
    <div class="card">
      <div class="card-header">
        <div class="icon">💾</div>
        <h2>Saved Devices</h2>
      </div>

      {#if loading}
        <div class="empty-state">
          <p>Loading devices...</p>
        </div>
      {:else if devices.length === 0}
        <div class="empty-state">
          <p>No devices connected yet.</p>
        </div>
      {:else}
        <div class="device-list">
          {#each devices as dev (dev.id)}
            <div class="device-item" class:online={dev.is_online}>
              <div class="device-main">
                <div class="device-name">
                  {dev.name || dev.device_id}
                  <span class="status-dot" class:online={dev.is_online}></span>
                </div>
                <div class="device-id">{dev.device_id}</div>
              </div>
              <div class="device-details">
                <div class="detail-row">
                  <span class="label">Status:</span>
                  <span class="value" class:online={dev.is_online}>
                    {dev.is_online ? 'Online' : 'Offline'}
                  </span>
                </div>
                <div class="detail-row">
                  <span class="label">Resolution:</span>
                  <span class="value">{dev.camera_resolution}</span>
                </div>
                <div class="detail-row">
                  <span class="label">Last Seen:</span>
                  <span class="value">{formatLastSeen(dev.last_seen)}</span>
                </div>
              </div>
              <button class="btn-view" on:click={() => viewDashboard(dev)}>
                View Dashboard →
              </button>
            </div>
          {/each}
        </div>
      {/if}
    </div>
  </div>
</div>

<style>
  .devices-page {
    padding: 2rem;
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-header {
    margin-bottom: 2rem;
  }

  .page-header h1 {
    font-size: 2rem;
    font-weight: 600;
    color: #ffffff;
    margin: 0 0 0.5rem 0;
  }

  .subtitle {
    color: #9ca3af;
    margin: 0;
    font-size: 0.95rem;
  }

  .two-column-layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
  }

  @media (max-width: 1024px) {
    .two-column-layout {
      grid-template-columns: 1fr;
    }
  }

  .card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(71, 85, 105, 0.4);
    border-radius: 16px;
    padding: 1.5rem;
    backdrop-filter: blur(10px);
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
  }

  .card-header .icon {
    font-size: 1.5rem;
  }

  .card-header h2 {
    font-size: 1.25rem;
    font-weight: 600;
    color: #ffffff;
    margin: 0;
  }

  .error-message {
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #fca5a5;
    padding: 0.75rem;
    border-radius: 8px;
    margin-bottom: 1rem;
    font-size: 0.875rem;
  }

  .form-group {
    margin-bottom: 1.25rem;
  }

  .form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 500;
    color: #d1d5db;
    font-size: 0.875rem;
  }

  .form-group input {
    width: 100%;
    padding: 0.75rem;
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(71, 85, 105, 0.5);
    border-radius: 8px;
    color: #ffffff;
    font-size: 0.95rem;
    transition: all 0.2s;
  }

  .form-group input::placeholder {
    color: #6b7280;
  }

  .form-group input:focus {
    outline: none;
    border-color: #6366f1;
    background: rgba(15, 23, 42, 0.8);
  }

  .form-group input:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .form-group small {
    display: block;
    margin-top: 0.375rem;
    color: #6b7280;
    font-size: 0.8rem;
  }

  .btn-primary {
    width: 100%;
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    color: white;
    border: none;
    padding: 0.875rem;
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    margin-top: 0.5rem;
  }

  .btn-primary:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(99, 102, 241, 0.3);
  }

  .btn-primary:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
  }

  .empty-state {
    text-align: center;
    padding: 3rem 1rem;
    color: #6b7280;
    font-style: italic;
  }

  .empty-state p {
    margin: 0;
  }

  .device-list {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .device-item {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(71, 85, 105, 0.4);
    border-radius: 12px;
    padding: 1rem;
    transition: all 0.2s;
  }

  .device-item:hover {
    background: rgba(15, 23, 42, 0.8);
    border-color: rgba(71, 85, 105, 0.6);
  }

  .device-item.online {
    border-color: rgba(34, 197, 94, 0.3);
  }

  .device-main {
    margin-bottom: 0.75rem;
  }

  .device-name {
    font-size: 1.1rem;
    font-weight: 600;
    color: #ffffff;
    margin-bottom: 0.25rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #ef4444;
    display: inline-block;
  }

  .status-dot.online {
    background: #22c55e;
    box-shadow: 0 0 8px rgba(34, 197, 94, 0.6);
  }

  .device-id {
    font-size: 0.85rem;
    color: #6b7280;
    font-family: 'Monaco', 'Courier New', monospace;
  }

  .device-details {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    padding-top: 0.75rem;
    padding-bottom: 0.75rem;
    border-top: 1px solid rgba(71, 85, 105, 0.3);
    border-bottom: 1px solid rgba(71, 85, 105, 0.3);
    margin-bottom: 0.75rem;
  }

  .detail-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.85rem;
  }

  .detail-row .label {
    color: #9ca3af;
  }

  .detail-row .value {
    color: #d1d5db;
    font-weight: 500;
  }

  .detail-row .value.online {
    color: #22c55e;
  }

  .btn-view {
    width: 100%;
    padding: 0.625rem;
    background: rgba(99, 102, 241, 0.15);
    border: 1px solid rgba(99, 102, 241, 0.3);
    border-radius: 8px;
    color: #a5b4fc;
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
  }

  .btn-view:hover {
    background: rgba(99, 102, 241, 0.25);
    border-color: rgba(99, 102, 241, 0.5);
    color: #c7d2fe;
  }
</style>
