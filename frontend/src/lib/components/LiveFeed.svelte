<script>
  import { t } from '../i18n/index.js';
  import { stats } from '../stores/stats.js';
  
  function formatTime(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit', 
      second: '2-digit',
      hour12: false
    });
  }
</script>

<div class="live-feed">
  <div class="feed-header">
    <span class="live-indicator"></span>
    <h3>{$t('liveFeed')}</h3>
  </div>
  
  <div class="feed-list">
    {#if $stats.events.length === 0}
      <div class="no-events">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/>
          <path d="M12 6v6l4 2"/>
        </svg>
        <span>Waiting for events...</span>
      </div>
    {:else}
      {#each $stats.events as event (event.id + '-' + event.timestamp)}
        <div class="feed-item" class:male={event.gender.toLowerCase() === 'male'} class:female={event.gender.toLowerCase() === 'female'}>
          <div class="avatar" class:male={event.gender.toLowerCase() === 'male'} class:female={event.gender.toLowerCase() === 'female'}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="4"/>
              <path d="M20 21a8 8 0 1 0-16 0"/>
            </svg>
          </div>
          <div class="event-info">
            <span class="event-id">ID: #{event.id}</span>
            <span class="event-gender">{$t(event.gender.toLowerCase())}</span>
          </div>
          <span class="event-time">{formatTime(event.timestamp)}</span>
        </div>
      {/each}
    {/if}
  </div>
</div>

<style>
  .live-feed {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(30, 41, 59, 0.4) 100%);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem;
    backdrop-filter: blur(10px);
    height: 350px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  
  .feed-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 1rem;
    flex-shrink: 0;
  }
  
  .live-indicator {
    width: 8px;
    height: 8px;
    background: #f87171;
    border-radius: 50%;
    animation: pulse 2s ease-in-out infinite;
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
  
  .feed-header h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0;
  }
  
  .feed-list {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    min-height: 0;
  }
  
  .feed-list::-webkit-scrollbar {
    width: 4px;
  }
  
  .feed-list::-webkit-scrollbar-track {
    background: transparent;
  }
  
  .feed-list::-webkit-scrollbar-thumb {
    background: rgba(99, 102, 241, 0.3);
    border-radius: 2px;
  }
  
  .no-events {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 150px;
    color: #6b7280;
    gap: 0.75rem;
  }
  
  .no-events svg {
    width: 32px;
    height: 32px;
    opacity: 0.5;
  }
  
  .no-events span {
    font-size: 0.85rem;
  }
  
  .feed-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.6rem;
    background: rgba(0, 0, 0, 0.2);
    border-radius: 8px;
    animation: slideIn 0.3s ease-out;
    flex-shrink: 0;
  }
  
  @keyframes slideIn {
    from {
      opacity: 0;
      transform: translateX(-10px);
    }
    to {
      opacity: 1;
      transform: translateX(0);
    }
  }
  
  .avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  
  .avatar.male {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.3) 0%, rgba(99, 102, 241, 0.1) 100%);
  }
  
  .avatar.female {
    background: linear-gradient(135deg, rgba(236, 72, 153, 0.3) 0%, rgba(236, 72, 153, 0.1) 100%);
  }
  
  .avatar svg {
    width: 18px;
    height: 18px;
  }
  
  .avatar.male svg {
    color: #6366f1;
  }
  
  .avatar.female svg {
    color: #ec4899;
  }
  
  .event-info {
    display: flex;
    flex-direction: column;
    flex: 1;
    min-width: 0;
  }
  
  .event-id {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.85rem;
    font-weight: 600;
    color: #f0f6fc;
  }
  
  .event-gender {
    font-size: 0.75rem;
    color: #8b949e;
  }
  
  .event-time {
    font-size: 0.7rem;
    color: #6b7280;
    font-family: monospace;
    flex-shrink: 0;
  }
</style>