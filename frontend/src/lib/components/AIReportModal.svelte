<script>
  import { t } from '../i18n/index.js';
  import { device } from '../stores/device.js';
  import { reportsApi } from '../api.js';
  
  export let show = false;
  
  let loading = false;
  let report = null;
  let error = null;
  let timeRange = 'hour';
  
  async function generateReport() {
    if (!$device.deviceId) return;
    
    loading = true;
    error = null;
    
    try {
      report = await reportsApi.generate($device.deviceId, timeRange);
    } catch (err) {
      error = err.message;
    } finally {
      loading = false;
    }
  }
  
  function close() {
    show = false;
    report = null;
    error = null;
  }
  
  // Generate report when modal opens
  $: if (show && !report && !loading) {
    generateReport();
  }
</script>

{#if show}
  <div class="modal-overlay" on:click={close}>
    <div class="modal" on:click|stopPropagation>
      <div class="modal-header">
        <div class="modal-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2z"/>
            <path d="M12 6v6l4 2"/>
            <circle cx="12" cy="12" r="1"/>
          </svg>
        </div>
        <h2>{$t('aiAnalysis')}</h2>
        <button class="close-btn" on:click={close}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>
      </div>
      
      <div class="modal-content">
        {#if loading}
          <div class="loading-state">
            <div class="spinner-large"></div>
            <p>{$t('generatingReport')}</p>
          </div>
        {:else if error}
          <div class="error-state">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="8" x2="12" y2="12"/>
              <line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
            <p>{error}</p>
            <button class="retry-btn" on:click={generateReport}>Try Again</button>
          </div>
        {:else if report}
          <div class="report-content">
            {#each report.report_content.split('\n\n') as section}
              {#if section.startsWith('**') && section.includes(':**')}
                <div class="report-section">
                  <h4>{section.split(':**')[0].replace(/\*\*/g, '')}</h4>
                  <p>{section.split(':**')[1]}</p>
                </div>
              {:else if section.includes('Summary')}
                <div class="report-title">
                  <h3>{section}</h3>
                </div>
              {:else}
                <p class="report-paragraph">{section}</p>
              {/if}
            {/each}
          </div>
        {/if}
      </div>
      
      <div class="modal-footer">
        <div class="time-range-selector">
          <select bind:value={timeRange} on:change={generateReport}>
            <option value="hour">Last Hour</option>
            <option value="day">Last 24 Hours</option>
            <option value="week">Last Week</option>
            <option value="month">Last Month</option>
          </select>
        </div>
        <button class="close-button" on:click={close}>{$t('close')}</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    backdrop-filter: blur(4px);
    animation: fadeIn 0.2s ease-out;
  }
  
  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
  
  .modal {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 16px;
    width: 90%;
    max-width: 600px;
    max-height: 80vh;
    display: flex;
    flex-direction: column;
    animation: slideUp 0.3s ease-out;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
  }
  
  @keyframes slideUp {
    from {
      opacity: 0;
      transform: translateY(20px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  
  .modal-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 1.25rem;
    border-bottom: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .modal-icon {
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #6366f1 0%, #ec4899 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  
  .modal-icon svg {
    width: 18px;
    height: 18px;
    color: white;
  }
  
  .modal-header h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0;
    flex: 1;
  }
  
  .close-btn {
    width: 32px;
    height: 32px;
    background: transparent;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #8b949e;
    transition: all 0.2s ease;
  }
  
  .close-btn:hover {
    background: rgba(248, 113, 113, 0.1);
    color: #f87171;
  }
  
  .close-btn svg {
    width: 18px;
    height: 18px;
  }
  
  .modal-content {
    flex: 1;
    overflow-y: auto;
    padding: 1.5rem;
  }
  
  .modal-content::-webkit-scrollbar {
    width: 6px;
  }
  
  .modal-content::-webkit-scrollbar-track {
    background: transparent;
  }
  
  .modal-content::-webkit-scrollbar-thumb {
    background: rgba(99, 102, 241, 0.3);
    border-radius: 3px;
  }
  
  .loading-state,
  .error-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 3rem 0;
    gap: 1rem;
    color: #8b949e;
  }
  
  .spinner-large {
    width: 48px;
    height: 48px;
    border: 4px solid rgba(99, 102, 241, 0.3);
    border-top-color: #6366f1;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
  
  .error-state svg {
    width: 48px;
    height: 48px;
    color: #f87171;
  }
  
  .retry-btn {
    padding: 0.5rem 1rem;
    background: #6366f1;
    border: none;
    border-radius: 6px;
    color: white;
    cursor: pointer;
    font-size: 0.875rem;
  }
  
  .report-content {
    color: #c9d1d9;
    font-size: 0.9rem;
    line-height: 1.7;
  }
  
  .report-title {
    margin-bottom: 1rem;
  }
  
  .report-title h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #f0f6fc;
    margin: 0;
  }
  
  .report-section {
    margin-bottom: 1rem;
    padding: 0.75rem;
    background: rgba(0, 0, 0, 0.2);
    border-radius: 8px;
    border-left: 3px solid #6366f1;
  }
  
  .report-section h4 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.9rem;
    font-weight: 600;
    color: #ec4899;
    margin: 0 0 0.5rem 0;
  }
  
  .report-section p {
    margin: 0;
    color: #8b949e;
  }
  
  .report-paragraph {
    margin: 0 0 1rem 0;
  }
  
  .modal-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 1.25rem;
    border-top: 1px solid rgba(99, 102, 241, 0.1);
  }
  
  .time-range-selector select {
    padding: 0.5rem 1rem;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 6px;
    color: #f0f6fc;
    font-size: 0.85rem;
    cursor: pointer;
  }
  
  .time-range-selector select:focus {
    outline: none;
    border-color: #6366f1;
  }
  
  .close-button {
    padding: 0.6rem 1.5rem;
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
    border: none;
    border-radius: 8px;
    color: white;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  .close-button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
  }
</style>
