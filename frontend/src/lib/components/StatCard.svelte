<script>
  export let title = '';
  export let value = '';
  export let subtitle = '';
  export let icon = 'people';
  export let trend = null;
</script>

<div class="stat-card">
  <div class="stat-content">
    <div class="stat-label">{title}</div>
    <div class="stat-value">{value}</div>
    <div class="stat-subtitle">{subtitle}</div>
  </div>
  <div class="stat-icon" class:trend-up={trend === 'up'} class:trend-down={trend === 'down'}>
    {#if icon === 'people'}
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
        <circle cx="9" cy="7" r="4"/>
        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
      </svg>
    {:else if icon === 'counter'}
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
      </svg>
    {:else if icon === 'gender'}
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="8" r="5"/>
        <path d="M20 21a8 8 0 1 0-16 0"/>
      </svg>
    {:else if icon === 'speed'}
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
      </svg>
    {/if}
  </div>
</div>

<style>
  .stat-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    transition: all 0.3s ease;
    backdrop-filter: blur(10px);
  }
  
  .stat-card:hover {
    border-color: rgba(99, 102, 241, 0.3);
    transform: translateY(-2px);
  }
  
  .stat-content {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }
  
  .stat-label {
    font-size: 0.8rem;
    color: #8b949e;
    font-weight: 500;
  }
  
  .stat-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #f0f6fc;
    line-height: 1;
    margin: 0.25rem 0;
  }
  
  .stat-subtitle {
    font-size: 0.7rem;
    color: #6b7280;
  }
  
  .stat-icon {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(236, 72, 153, 0.1) 100%);
  }
  
  .stat-icon svg {
    width: 22px;
    height: 22px;
    color: #6366f1;
  }
  
  .stat-icon.trend-up svg {
    color: #10b981;
  }
  
  .stat-icon.trend-down svg {
    color: #f87171;
  }
</style>
