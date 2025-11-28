<script>
  import { t, language, availableLanguages } from '../lib/i18n/index.js';
  import { auth } from '../lib/stores/auth.js';
  import { device } from '../lib/stores/device.js';
  import { authApi, deviceApi } from '../lib/api.js';
  
  let mode = 'connect'; // 'connect', 'login', 'register'
  let username = '';
  let email = '';
  let password = '';
  let deviceId = '';
  let error = '';
  let loading = false;
  
  async function handleConnect() {
    if (!username || !deviceId) {
      error = 'Please fill in all fields';
      return;
    }
    
    loading = true;
    error = '';
    
    try {
      // First try to login with just username (simplified flow)
      // In production, you'd want proper login
      const loginResponse = await authApi.login(username, password || 'demo');
      auth.login(loginResponse.access_token, loginResponse.user);
      
      // Connect to device
      const deviceResponse = await deviceApi.connect(deviceId);
      device.setDevice(deviceResponse);
      
    } catch (err) {
      // If login fails, try to register
      if (err.message && err.message.includes('Incorrect')) {
        try {
          const safeUsername = username.replace(/[@\s]/g, '').toLowerCase();
          const registerResponse = await authApi.register(
            username, 
            `${safeUsername}@edgesight.com`,
            'demo123',
            $language
          );
          auth.login(registerResponse.access_token, registerResponse.user);
          
          const deviceResponse = await deviceApi.connect(deviceId);
          device.setDevice(deviceResponse);
        } catch (regErr) {
          error = typeof regErr.message === 'string' ? regErr.message : 'Registration failed. Please try again.';
          console.error('Registration error:', regErr);
        }
      } else {
        error = typeof err.message === 'string' ? err.message : 'Connection failed. Please try again.';
        console.error('Login error:', err);
      }
    } finally {
      loading = false;
    }
  }
  
  async function handleLogin() {
    if (!username || !password) {
      error = 'Please fill in all fields';
      return;
    }
    
    loading = true;
    error = '';
    
    try {
      const response = await authApi.login(username, password);
      auth.login(response.access_token, response.user);
      mode = 'connect';
    } catch (err) {
      error = err.message;
    } finally {
      loading = false;
    }
  }
  
  async function handleRegister() {
    if (!username || !email || !password) {
      error = 'Please fill in all fields';
      return;
    }
    
    loading = true;
    error = '';
    
    try {
      const response = await authApi.register(username, email, password, $language);
      auth.login(response.access_token, response.user);
      mode = 'connect';
    } catch (err) {
      error = err.message;
    } finally {
      loading = false;
    }
  }
  
  function setLanguage(lang) {
    language.setLanguage(lang);
  }
</script>

<div class="login-page">
  <div class="login-background">
    <div class="gradient-orb orb-1"></div>
    <div class="gradient-orb orb-2"></div>
    <div class="grid-overlay"></div>
  </div>
  
  <header class="login-header">
    <div class="brand">EdgeSight Analytics</div>
    <div class="header-controls">
      <button class="device-btn">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="4" y="4" width="16" height="16" rx="2"/>
          <rect x="9" y="9" width="6" height="6"/>
        </svg>
        {$t('device')}
      </button>
    </div>
  </header>
  
  <main class="login-main">
    <div class="login-card">
      <div class="card-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="3" width="18" height="18" rx="2"/>
          <circle cx="12" cy="10" r="3"/>
          <path d="M7 21v-2a4 4 0 0 1 4-4h2a4 4 0 0 1 4 4v2"/>
        </svg>
      </div>
      
      <h1>{$t('accessControl')}</h1>
      
      {#if error}
        <div class="error-message">{error}</div>
      {/if}
      
      {#if mode === 'connect'}
        <div class="form-group">
          <label>{$t('username')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="4"/>
              <path d="M20 21a8 8 0 1 0-16 0"/>
            </svg>
            <input 
              type="text" 
              bind:value={username}
              placeholder="Enter username"
              disabled={loading}
            />
          </div>
        </div>
        
        <div class="form-group">
          <label>{$t('deviceId')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="4" y="4" width="16" height="16" rx="2"/>
              <rect x="9" y="9" width="6" height="6"/>
            </svg>
            <input 
              type="text" 
              bind:value={deviceId}
              placeholder="e.g. jetson-orin-1"
              disabled={loading}
            />
          </div>
        </div>
        
        <button class="submit-btn" on:click={handleConnect} disabled={loading}>
          {#if loading}
            <div class="btn-spinner"></div>
          {:else}
            {$t('connectSystem')}
          {/if}
        </button>
        
      {:else if mode === 'login'}
        <div class="form-group">
          <label>{$t('username')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="4"/>
              <path d="M20 21a8 8 0 1 0-16 0"/>
            </svg>
            <input 
              type="text" 
              bind:value={username}
              disabled={loading}
            />
          </div>
        </div>
        
        <div class="form-group">
          <label>{$t('password')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="11" width="18" height="11" rx="2"/>
              <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
            </svg>
            <input 
              type="password" 
              bind:value={password}
              disabled={loading}
            />
          </div>
        </div>
        
        <button class="submit-btn" on:click={handleLogin} disabled={loading}>
          {#if loading}
            <div class="btn-spinner"></div>
          {:else}
            {$t('login')}
          {/if}
        </button>
        
        <p class="switch-mode">
          Don't have an account? 
          <button on:click={() => mode = 'register'}>Register</button>
        </p>
        
      {:else if mode === 'register'}
        <div class="form-group">
          <label>{$t('username')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="4"/>
              <path d="M20 21a8 8 0 1 0-16 0"/>
            </svg>
            <input 
              type="text" 
              bind:value={username}
              disabled={loading}
            />
          </div>
        </div>
        
        <div class="form-group">
          <label>{$t('email')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="2" y="4" width="20" height="16" rx="2"/>
              <path d="m22 7-10 6L2 7"/>
            </svg>
            <input 
              type="email" 
              bind:value={email}
              disabled={loading}
            />
          </div>
        </div>
        
        <div class="form-group">
          <label>{$t('password')}</label>
          <div class="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="11" width="18" height="11" rx="2"/>
              <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
            </svg>
            <input 
              type="password" 
              bind:value={password}
              disabled={loading}
            />
          </div>
        </div>
        
        <button class="submit-btn" on:click={handleRegister} disabled={loading}>
          {#if loading}
            <div class="btn-spinner"></div>
          {:else}
            {$t('register')}
          {/if}
        </button>
        
        <p class="switch-mode">
          Already have an account? 
          <button on:click={() => mode = 'login'}>Login</button>
        </p>
      {/if}
      
      <div class="language-selector">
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
  </main>
</div>

<style>
  .login-page {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    background: #0d1117;
    position: relative;
    overflow: hidden;
  }
  
  .login-background {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }
  
  .gradient-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(100px);
    opacity: 0.3;
  }
  
  .orb-1 {
    width: 600px;
    height: 600px;
    background: #6366f1;
    top: -200px;
    left: -200px;
  }
  
  .orb-2 {
    width: 500px;
    height: 500px;
    background: #ec4899;
    bottom: -150px;
    right: -150px;
  }
  
  .grid-overlay {
    position: absolute;
    inset: 0;
    background-image: 
      linear-gradient(rgba(99, 102, 241, 0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
    background-size: 50px 50px;
  }
  
  .login-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 2rem;
    position: relative;
    z-index: 10;
  }
  
  .brand {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #8b949e;
  }
  
  .device-btn {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: transparent;
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 6px;
    color: #8b949e;
    font-size: 0.85rem;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  .device-btn:hover {
    border-color: rgba(99, 102, 241, 0.4);
    color: #f0f6fc;
  }
  
  .device-btn svg {
    width: 16px;
    height: 16px;
  }
  
  .login-main {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem;
    position: relative;
    z-index: 10;
  }
  
  .login-card {
    width: 100%;
    max-width: 400px;
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(30, 41, 59, 0.7) 100%);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 16px;
    padding: 2rem;
    backdrop-filter: blur(20px);
  }
  
  .card-icon {
    width: 64px;
    height: 64px;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(236, 72, 153, 0.1) 100%);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1.5rem;
  }
  
  .card-icon svg {
    width: 32px;
    height: 32px;
    color: #6366f1;
  }
  
  .login-card h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 600;
    color: #f0f6fc;
    text-align: center;
    margin: 0 0 1.5rem 0;
  }
  
  .error-message {
    background: rgba(248, 113, 113, 0.1);
    border: 1px solid rgba(248, 113, 113, 0.3);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: #f87171;
    font-size: 0.85rem;
    margin-bottom: 1rem;
    text-align: center;
  }
  
  .form-group {
    margin-bottom: 1rem;
  }
  
  .form-group label {
    display: block;
    font-size: 0.85rem;
    color: #8b949e;
    margin-bottom: 0.5rem;
  }
  
  .input-wrapper {
    position: relative;
  }
  
  .input-wrapper svg {
    position: absolute;
    left: 1rem;
    top: 50%;
    transform: translateY(-50%);
    width: 18px;
    height: 18px;
    color: #6b7280;
    pointer-events: none;
  }
  
  .input-wrapper input {
    width: 100%;
    padding: 0.875rem 1rem 0.875rem 2.75rem;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 8px;
    color: #f0f6fc;
    font-size: 0.95rem;
    transition: all 0.2s ease;
    box-sizing: border-box;
  }
  
  .input-wrapper input:focus {
    outline: none;
    border-color: #6366f1;
    background: rgba(0, 0, 0, 0.4);
  }
  
  .input-wrapper input::placeholder {
    color: #6b7280;
  }
  
  .submit-btn {
    width: 100%;
    padding: 1rem;
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
    border: none;
    border-radius: 8px;
    color: white;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1.5rem;
  }
  
  .submit-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4);
  }
  
  .submit-btn:disabled {
    opacity: 0.7;
    cursor: not-allowed;
  }
  
  .btn-spinner {
    width: 20px;
    height: 20px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
  
  .switch-mode {
    text-align: center;
    color: #8b949e;
    font-size: 0.85rem;
    margin-top: 1rem;
  }
  
  .switch-mode button {
    background: none;
    border: none;
    color: #6366f1;
    cursor: pointer;
    font-size: inherit;
  }
  
  .switch-mode button:hover {
    text-decoration: underline;
  }
  
  .language-selector {
    display: flex;
    justify-content: center;
    gap: 0.5rem;
    margin-top: 1.5rem;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .lang-btn {
    padding: 0.4rem 0.75rem;
    background: rgba(99, 102, 241, 0.1);
    border: none;
    border-radius: 4px;
    color: #8b949e;
    font-size: 0.75rem;
    font-weight: 600;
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
</style>