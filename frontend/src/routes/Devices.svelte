<script>
  import { onMount } from 'svelte';
  import { deviceApi } from '../lib/api.js';
  import { device } from '../lib/stores/device.js';
  import { t } from '../lib/i18n/index.js';
  
  let name = '';
  let deviceId = '';
  let brokerIp = '';
  let isLoading = false;
  let error = '';
  let successMessage = '';
  let connectedDevices = [];

  onMount(async () => {
    await loadDevices();
  });

  async function loadDevices() {
      try {
          connectedDevices = await deviceApi.list();
      } catch (err) {
          console.error(err);
      }
  }

  async function handleSubmit() {
    if (!deviceId || !brokerIp) {
      error = 'Please fill in Device ID and IP Address';
      return;
    }

    isLoading = true;
    error = '';
    successMessage = '';

    try {
      const response = await deviceApi.connect(deviceId, brokerIp, name);
      device.setDevice(response);
      successMessage = 'Connected! Backend is now listening to this device.';
      await loadDevices();
      // Clear fields after success
      deviceId = '';
      brokerIp = '';
      name = '';
    } catch (err) {
      error = err.message || 'Failed to connect';
    } finally {
      isLoading = false;
    }
  }

  function selectDevice(dev) {
      deviceId = dev.device_id;
      name = dev.name;
      // User must re-enter IP for security/simplicity
      brokerIp = ''; 
      window.scrollTo({ top: 0, behavior: 'smooth' });
  }
</script>

<div class="devices-page">
  <header class="mb-8">
    <h1>{$t('devices')}</h1>
    <p class="subtitle">Connect to your Jetson's MQTT Broker</p>
  </header>

  <div class="grid-layout">
    <!-- Add Device Form -->
    <div class="card form-card">
      <h2 class="card-title">
        <span class="icon-bg">➕</span>
        Connection Settings
      </h2>
      
      {#if error}
        <div class="alert error">{error}</div>
      {/if}
      
      {#if successMessage}
        <div class="alert success">{successMessage}</div>
      {/if}

      <form on:submit|preventDefault={handleSubmit} class="form-content">
        <div class="form-group">
          <label>Device Name (Optional)</label>
          <input type="text" bind:value={name} placeholder="e.g. Main Entrance" />
        </div>
        
        <div class="form-group">
          <label>Device ID</label>
          <input type="text" bind:value={deviceId} placeholder="e.g. jetson-lipik-01" />
          <p class="hint">Must match the 'device_id' in your Python script.</p>
        </div>

        <div class="form-group">
          <label>Jetson IP Address (MQTT Broker)</label>
          <input type="text" bind:value={brokerIp} placeholder="e.g. 192.168.1.15" />
          <p class="hint">IP address where Mosquitto is running.</p>
        </div>

        <button type="submit" disabled={isLoading} class="connect-btn">
          {isLoading ? 'Connecting...' : 'Connect & Listen'}
        </button>
      </form>
    </div>

    <!-- Device List -->
    <div class="card list-card">
      <h2 class="card-title">
        <span class="icon-bg success-bg">📋</span>
        Saved Devices
      </h2>

      {#if connectedDevices.length === 0}
        <div class="empty-state">
          <p>No devices connected yet.</p>
        </div>
      {:else}
        <div class="device-list">
          {#each connectedDevices as dev}
            <!-- svelte-ignore a11y-click-events-have-key-events -->
            <div class="device-item" on:click={() => selectDevice(dev)}>
              <div class="device-info">
                <div class="status-icon {dev.is_online ? 'online' : 'offline'}">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <rect x="4" y="4" width="16" height="16" rx="2"/>
                      <rect x="9" y="9" width="6" height="6"/>
                  </svg>
                </div>
                <div>
                  <h3>{dev.name || 'Unnamed Device'}</h3>
                  <p class="device-id-text">{dev.device_id}</p>
                </div>
              </div>
              
              <div class="right-side">
                  <span class="status-badge {dev.is_online ? 'online' : 'offline'}">
                      {dev.is_online ? 'Online' : 'Offline'}
                  </span>
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </div>
  </div>
</div>

<style>
  .devices-page { padding: 1.5rem; flex: 1; overflow-y: auto; }
  h1 { font-family: 'Space Grotesk', sans-serif; font-size: 1.75rem; font-weight: 700; color: #f0f6fc; margin: 0; }
  .subtitle { color: #8b949e; margin-top: 0.5rem; }
  .grid-layout { display: grid; grid-template-columns: 1fr 1.5fr; gap: 1.5rem; margin-top: 1.5rem; }
  .card { background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%); border: 1px solid rgba(99, 102, 241, 0.15); border-radius: 12px; padding: 1.5rem; backdrop-filter: blur(10px); }
  .card-title { display: flex; align-items: center; font-size: 1.1rem; font-weight: 600; color: #f0f6fc; margin-bottom: 1.5rem; }
  .icon-bg { background: rgba(99, 102, 241, 0.2); width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border-radius: 8px; margin-right: 0.75rem; font-size: 1rem; }
  .success-bg { background: rgba(16, 185, 129, 0.2); }
  .form-group { margin-bottom: 1rem; }
  .form-group label { display: block; font-size: 0.85rem; color: #8b949e; margin-bottom: 0.5rem; }
  .form-group input { width: 100%; padding: 0.75rem; background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 8px; color: #f0f6fc; font-size: 0.9rem; }
  .form-group input:focus { outline: none; border-color: #6366f1; background: rgba(0, 0, 0, 0.4); }
  .hint { font-size: 0.75rem; color: #6b7280; margin-top: 0.25rem; }
  .connect-btn { width: 100%; padding: 0.85rem; background: #6366f1; border: none; border-radius: 8px; color: white; font-weight: 600; cursor: pointer; margin-top: 1rem; transition: all 0.2s; }
  .connect-btn:hover:not(:disabled) { background: #4f46e5; }
  .alert { padding: 0.75rem; border-radius: 8px; font-size: 0.85rem; margin-bottom: 1rem; }
  .error { background: rgba(248, 113, 113, 0.15); color: #f87171; }
  .success { background: rgba(16, 185, 129, 0.15); color: #10b981; }
  .device-list { display: flex; flex-direction: column; gap: 0.75rem; }
  .device-item { display: flex; justify-content: space-between; align-items: center; padding: 1rem; background: rgba(0, 0, 0, 0.2); border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.05); cursor: pointer; transition: all 0.2s; }
  .device-item:hover { background: rgba(99, 102, 241, 0.1); border-color: rgba(99, 102, 241, 0.3); }
  .device-info { display: flex; align-items: center; gap: 1rem; }
  .status-icon { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }
  .status-icon.online { background: rgba(16, 185, 129, 0.2); color: #10b981; }
  .status-icon.offline { background: rgba(107, 114, 128, 0.2); color: #6b7280; }
  .status-icon svg { width: 20px; height: 20px; }
  .device-item h3 { margin: 0; font-size: 0.95rem; color: #f0f6fc; }
  .device-id-text { margin: 0; font-size: 0.8rem; color: #8b949e; font-family: monospace; }
  .right-side { display: flex; flex-direction: column; align-items: flex-end; gap: 0.25rem; }
  .status-badge { padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
  .status-badge.online { background: rgba(16, 185, 129, 0.1); color: #10b981; }
  .status-badge.offline { background: rgba(107, 114, 128, 0.1); color: #6b7280; }
  .empty-state { text-align: center; color: #6b7280; padding: 2rem; font-style: italic; }
</style>