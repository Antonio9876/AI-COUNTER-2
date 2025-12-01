<script>
  import { auth, isAuthenticated } from './lib/stores/auth.js';
  import { device, isDeviceConnected } from './lib/stores/device.js';
  import { stats } from './lib/stores/stats.js';
  
  import Login from './routes/Login.svelte';
  import Dashboard from './routes/Dashboard.svelte';
  import Analytics from './routes/Analytics.svelte';
  import Devices from './routes/Devices.svelte'; // Import the new page
  import Sidebar from './lib/components/Sidebar.svelte';
  
  let currentPage = 'dashboard';
  
  // Reset stats when device changes
  $: if (!$isDeviceConnected) {
    stats.reset();
  }
</script>

<div class="app">
  {#if !$isAuthenticated}
    <Login />
  {:else}
    <div class="app-layout">
      <Sidebar bind:currentPage />
      <main class="app-main">
        {#if currentPage === 'dashboard'}
          <Dashboard />
        {:else if currentPage === 'analytics'}
          <Analytics />
        {:else if currentPage === 'devices'}
          <Devices />
        {/if}
      </main>
    </div>
  {/if}
</div>

<style>
  :global(*) {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }
  
  :global(body) {
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: #0d1117;
    color: #c9d1d9;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  
  :global(button) {
    font-family: inherit;
  }
  
  :global(input, select) {
    font-family: inherit;
  }
  
  :global(::-webkit-scrollbar) {
    width: 8px;
    height: 8px;
  }
  
  :global(::-webkit-scrollbar-track) {
    background: rgba(0, 0, 0, 0.2);
  }
  
  :global(::-webkit-scrollbar-thumb) {
    background: rgba(99, 102, 241, 0.3);
    border-radius: 4px;
  }
  
  :global(::-webkit-scrollbar-thumb:hover) {
    background: rgba(99, 102, 241, 0.5);
  }
  
  .app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }
  
  .app-layout {
    display: flex;
    min-height: 100vh;
  }
  
  .app-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: linear-gradient(135deg, #0d1117 0%, #161b22 100%);
    overflow: hidden;
  }
</style>