<script>
  import { onMount } from 'svelte';
  import { authApi } from '../lib/api.js';
  import { auth } from '../lib/stores/auth.js';
  import { t, language, availableLanguages } from '../lib/i18n/index.js';

  let mode = 'login'; // 'login' or 'register'
  let loading = false;
  let error = '';
  let showPassword = false;

  // Form fields
  let username = '';
  let email = '';
  let password = '';

  // Check if already logged in
  onMount(() => {
    const storedAuth = localStorage.getItem('auth_token');
    if (storedAuth) {
      try {
        const authData = JSON.parse(storedAuth);
        auth.set(authData);
        // Redirect to dashboard or devices page
        window.location.href = '/';
      } catch (e) {
        localStorage.removeItem('auth_token');
      }
    }
  });

  async function handleLogin() {
    if (!username.trim() || !password.trim()) {
      error = 'Please fill in all fields';
      return;
    }

    try {
      loading = true;
      error = '';
      
      const response = await authApi.login(username.trim(), password);
      
      // Save auth data
      const authData = {
        token: response.access_token,
        user: response.user
      };
      
      localStorage.setItem('auth_token', JSON.stringify(authData));
      auth.set(authData);
      
      // Redirect to main app
      window.location.href = '/';
      
    } catch (e) {
      console.error('Login error:', e);
      error = e.message || 'Invalid username or password';
    } finally {
      loading = false;
    }
  }

  async function handleRegister() {
    if (!username.trim() || !email.trim() || !password.trim()) {
      error = 'Please fill in all fields';
      return;
    }

    if (!email.includes('@')) {
      error = 'Please enter a valid email address';
      return;
    }

    if (password.length < 6) {
      error = 'Password must be at least 6 characters';
      return;
    }

    try {
      loading = true;
      error = '';
      
      const response = await authApi.register(
        username.trim(),
        email.trim(),
        password,
        $language
      );
      
      // Save auth data
      const authData = {
        token: response.access_token,
        user: response.user
      };
      
      localStorage.setItem('auth_token', JSON.stringify(authData));
      auth.set(authData);
      
      // Redirect to main app
      window.location.href = '/';
      
    } catch (e) {
      console.error('Register error:', e);
      error = e.message || 'Registration failed';
    } finally {
      loading = false;
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    if (mode === 'login') {
      handleLogin();
    } else {
      handleRegister();
    }
  }

  function toggleMode() {
    mode = mode === 'login' ? 'register' : 'login';
    error = '';
    password = '';
  }

  function togglePasswordVisibility() {
    showPassword = !showPassword;
  }
</script>

<div class="login-container">
  <div class="login-card">
    <!-- App Icon -->
    <div class="app-icon">
      <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke-width="2"/>
        ircle cx="12" cy="10" r="3" stroke-width="2"/>
        <path d="M7 20v-2a4 4 0 018 0v2" stroke-width="2"/>
      </svg>
    </div>

    <!-- Title -->
    <h1>{mode === 'login' ? $t('login') : $t('register')}</h1>

    <!-- Error Message -->
    {#if error}
      <div class="error-banner">
        {error}
      </div>
    {/if}

    <!-- Form -->
    <form on:submit={handleSubmit}>
      <!-- Username -->
      <div class="input-group">
        <label for="username">{$t('username')}</label>
        <div class="input-wrapper">
          <svg class="input-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2" stroke-width="2"/>
            ircle cx="12" cy="7" r="4" stroke-width="2"/>
          </svg>
          <input
            id="username"
            type="text"
            bind:value={username}
            placeholder={mode === 'login' ? 'Enter username or email' : 'Enter username'}
            disabled={loading}
            autocomplete="username"
          />
        </div>
      </div>

      <!-- Email (Register only) -->
      {#if mode === 'register'}
        <div class="input-group">
          <label for="email">{$t('email')}</label>
          <div class="input-wrapper">
            <svg class="input-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" stroke-width="2"/>
              <polyline points="22,6 12,13 2,6" stroke-width="2"/>
            </svg>
            <input
              id="email"
              type="email"
              bind:value={email}
              placeholder="Enter email address"
              disabled={loading}
              autocomplete="email"
            />
          </div>
        </div>
      {/if}

      <!-- Password - FIX: Use on:input instead of bind:value -->
      <div class="input-group">
        <label for="password">{$t('password')}</label>
        <div class="input-wrapper">
          <svg class="input-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke-width="2"/>
            <path d="M7 11V7a5 5 0 0110 0v4" stroke-width="2"/>
          </svg>
          {#if showPassword}
            <input
              id="password"
              type="text"
              bind:value={password}
              placeholder="Enter password"
              disabled={loading}
              autocomplete={mode === 'login' ? 'current-password' : 'new-password'}
            />
          {:else}
            <input
              id="password"
              type="password"
              bind:value={password}
              placeholder="Enter password"
              disabled={loading}
              autocomplete={mode === 'login' ? 'current-password' : 'new-password'}
            />
          {/if}
          <button
            type="button"
            class="password-toggle"
            on:click={togglePasswordVisibility}
            tabindex="-1"
          >
            {#if showPassword}
              <!-- Eye slash icon (hide) -->
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19" stroke-width="2"/>
                <line x1="1" y1="1" x2="23" y2="23" stroke-width="2"/>
                ircle cx="12" cy="12" r="3" stroke-width="2"/>
              </svg>
            {:else}
              <!-- Eye icon (show) -->
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" stroke-width="2"/>
                ircle cx="12" cy="12" r="3" stroke-width="2"/>
              </svg>
            {/if}
          </button>
        </div>
      </div>

      <!-- Submit Button -->
      <button type="submit" class="btn-primary" disabled={loading}>
        {loading ? 'Please wait...' : (mode === 'login' ? $t('login') : $t('register'))}
      </button>
    </form>

    <!-- Toggle Mode -->
    <div class="footer-text">
      {#if mode === 'login'}
        Don't have an account?
        <button class="link-button" on:click={toggleMode} disabled={loading}>
          Create one
        </button>
      {:else}
        Already have an account?
        <button class="link-button" on:click={toggleMode} disabled={loading}>
          Sign in
        </button>
      {/if}
    </div>

    <!-- Language Selector -->
    <div class="language-selector">
      {#each availableLanguages as lang}
        <button
          class="lang-btn"
          class:active={$language === lang}
          on:click={() => language.setLanguage(lang)}
        >
          {lang.toUpperCase()}
        </button>
      {/each}
    </div>
  </div>
</div>

<style>
  .login-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
  }

  .login-card {
    background: rgba(30, 41, 59, 0.95);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 24px;
    padding: 3rem;
    width: 100%;
    max-width: 440px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  }

  .app-icon {
    width: 80px;
    height: 80px;
    margin: 0 auto 1.5rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
  }

  h1 {
    text-align: center;
    color: #ffffff;
    font-size: 2rem;
    font-weight: 600;
    margin: 0 0 2rem 0;
  }

  .error-banner {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #fca5a5;
    padding: 0.875rem;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    text-align: center;
    font-size: 0.9rem;
  }

  form {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .input-group {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .input-group label {
    color: #d1d5db;
    font-size: 0.875rem;
    font-weight: 500;
  }

  .input-wrapper {
    position: relative;
    display: flex;
    align-items: center;
  }

  .input-icon {
    position: absolute;
    left: 1rem;
    color: #6b7280;
    pointer-events: none;
  }

  input {
    width: 100%;
    padding: 0.875rem 1rem 0.875rem 3rem;
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(71, 85, 105, 0.5);
    border-radius: 12px;
    color: #ffffff;
    font-size: 1rem;
    transition: all 0.2s;
  }

  input::placeholder {
    color: #6b7280;
  }

  input:focus {
    outline: none;
    border-color: #667eea;
    background: rgba(15, 23, 42, 0.8);
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  }

  input:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .password-toggle {
    position: absolute;
    right: 1rem;
    background: transparent;
    border: none;
    color: #6b7280;
    cursor: pointer;
    padding: 0.25rem;
    display: flex;
    align-items: center;
    transition: color 0.2s;
  }

  .password-toggle:hover {
    color: #9ca3af;
  }

  .btn-primary {
    width: 100%;
    padding: 1rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    margin-top: 0.5rem;
  }

  .btn-primary:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
  }

  .btn-primary:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }

  .footer-text {
    text-align: center;
    color: #9ca3af;
    font-size: 0.9rem;
    margin-top: 1.5rem;
  }

  .link-button {
    background: none;
    border: none;
    color: #8b5cf6;
    font-weight: 600;
    cursor: pointer;
    padding: 0;
    margin-left: 0.25rem;
    transition: color 0.2s;
  }

  .link-button:hover:not(:disabled) {
    color: #a78bfa;
    text-decoration: underline;
  }

  .link-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .language-selector {
    display: flex;
    justify-content: center;
    gap: 0.5rem;
    margin-top: 2rem;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(71, 85, 105, 0.3);
  }

  .lang-btn {
    padding: 0.5rem 1rem;
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(71, 85, 105, 0.5);
    border-radius: 8px;
    color: #9ca3af;
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
  }

  .lang-btn:hover {
    background: rgba(15, 23, 42, 0.8);
    color: #d1d5db;
  }

  .lang-btn.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-color: transparent;
    color: white;
  }
</style>
