<script>
  import { t, language, availableLanguages } from '../i18n/index.js';
  import { auth } from '../stores/auth.js';
  import { device } from '../stores/device.js';
  
  export let currentPage = 'dashboard';
  
  function handleLogout() {
    auth.logout();
    device.clear();
  }
  
  function setLanguage(lang) {
    language.setLanguage(lang);
  }
</script>

<aside class="sidebar">
  <div class="sidebar-header">
    <div class="logo">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <rect x="3" y="3" width="18" height="18" rx="2"/>
        <circle cx="12" cy="10" r="3"/>
        <path d="M7 21v-2a4 4 0 0 1 4-4h2a4 4 0 0 1 4 4v2"/>
      </svg>
    </div>
    <div class="brand">
      <h1>EdgeSight</h1>
      <p class="device-info">
        {#if $device.deviceId}
          <span class="device-name">Connected to:</span>
          <span class="device-id">{$device.deviceId}</span>
        {/if}
      </p>
    </div>
  </div>
  
  <nav class="sidebar-nav">
    <button 
      class="nav-item" 
      class:active={currentPage === 'dashboard'}
      on:click={() => currentPage = 'dashboard'}
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <rect x="3" y="3" width="7" height="7"/>
        <rect x="14" y="3" width="7" height="7"/>
        <rect x="14" y="14" width="7" height="7"/>
        <rect x="3" y="14" width="7" height="7"/>
      </svg>
      <span>{$t('dashboard')}</span>
    </button>
    
    <button 
      class="nav-item"
      class:active={currentPage === 'devices'}
      on:click={() => currentPage = 'devices'}
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <rect x="4" y="4" width="16" height="16" rx="2"/>
        <rect x="9" y="9" width="6" height="6"/>
      </svg>
      <span>{$t('devices')}</span>
    </button>

    <button 
      class="nav-item"
      class:active={currentPage === 'analytics'}
      on:click={() => currentPage = 'analytics'}
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M18 20V10"/>
        <path d="M12 20V4"/>
        <path d="M6 20v-6"/>
      </svg>
      <span>{$t('analytics')}</span>
    </button>
  </nav>
  
  <div class="sidebar-footer">
    <div class="language-selector">
      <span class="lang-label">{$t('language')}</span>
      <div class="lang-buttons">
        {#each availableLanguages as lang}
          <button 
            class="lang-btn"
            class:active={$language === lang}
            on:click={() => setLanguage(lang)}
          >
            {lang.toUpperCase()}
          </button>
        {/each}
      </div>
    </div>
    
    <button class="logout-btn" on:click={handleLogout}>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
        <polyline points="16,17 21,12 16,7"/>
        <line x1="21" y1="12" x2="9" y2="12"/>
      </svg>
      <span>{$t('logout')}</span>
    </button>
  </div>
</aside>

<style>
  .sidebar {
    width: 200px;
    min-width: 200px;
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
    display: flex;
    flex-direction: column;
    border-right: 1px solid rgba(99, 102, 241, 0.1);
    padding: 1.5rem 1rem;
  }
  
  .sidebar-header {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    margin-bottom: 2rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .logo {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #6366f1 0%, #ec4899 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  
  .logo svg {
    width: 20px;
    height: 20px;
    color: white;
  }
  
  .brand h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0;
  }
  
  .device-info {
    font-size: 0.7rem;
    margin-top: 0.25rem;
  }
  
  .device-name {
    color: #8b949e;
  }
  
  .device-id {
    color: #6366f1;
    display: block;
    font-family: monospace;
  }
  
  .sidebar-nav {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .nav-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem 1rem;
    background: transparent;
    border: none;
    border-radius: 8px;
    color: #8b949e;
    cursor: pointer;
    transition: all 0.2s ease;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    text-align: left;
  }
  
  .nav-item:hover {
    background: rgba(99, 102, 241, 0.1);
    color: #f0f6fc;
  }
  
  .nav-item.active {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(236, 72, 153, 0.1) 100%);
    color: #f0f6fc;
  }
  
  .nav-item svg {
    width: 18px;
    height: 18px;
  }
  
  .sidebar-footer {
    margin-top: auto;
    padding-top: 1rem;
    border-top: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .language-selector {
    margin-bottom: 1rem;
  }
  
  .lang-label {
    font-size: 0.65rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: block;
    margin-bottom: 0.5rem;
  }
  
  .lang-buttons {
    display: flex;
    gap: 0.25rem;
  }
  
  .lang-btn {
    padding: 0.35rem 0.6rem;
    background: rgba(99, 102, 241, 0.1);
    border: none;
    border-radius: 4px;
    color: #8b949e;
    font-size: 0.7rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  .lang-btn:hover {
    background: rgba(99, 102, 241, 0.2);
    color: #f0f6fc;
  }
  
  .lang-btn.active {
    background: #6366f1;
    color: white;
  }
  
  .logout-btn {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    width: 100%;
    padding: 0.75rem 1rem;
    background: transparent;
    border: none;
    border-radius: 8px;
    color: #f87171;
    cursor: pointer;
    transition: all 0.2s ease;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
  }
  
  .logout-btn:hover {
    background: rgba(248, 113, 113, 0.1);
  }
  
  .logout-btn svg {
    width: 18px;
    height: 18px;
  }
</style>