import { writable, derived } from 'svelte/store';

// Translation dictionaries
const translations = {
  en: {
    // Auth
    login: 'Login',
    register: 'Register',
    username: 'Username',
    password: 'Password',
    email: 'Email',
    logout: 'Logout',
    accessControl: 'Access Control',
    connectSystem: 'Connect System',
    deviceId: 'Device ID',
    
    // Navigation
    dashboard: 'Dashboard',
    analytics: 'Analytics',
    settings: 'Settings',
    
    // Dashboard
    activeNow: 'Active Now',
    liveTracking: 'Live Tracking',
    totalDetected: 'Total Detected',
    uniqueIdsSinceBoot: 'Unique IDs since boot',
    genderDistribution: 'Gender Distribution',
    maleFemale: 'Male / Female Split',
    fps: 'FPS',
    inferenceSpeed: 'Inference Speed',
    trafficTrend: 'Traffic Trend',
    liveFeed: 'Live Feed',
    
    // Time ranges
    minute: 'MINUTE',
    hour: 'HOUR',
    day: 'DAY',
    month: 'MONTH',
    year: 'YEAR',
    
    // Status
    online: 'Online',
    offline: 'Offline',
    simulationMode: 'Simulation Mode',
    
    // Actions
    startSim: 'Start Sim',
    stopSim: 'Stop Sim',
    generateAiReport: 'Generate AI Report',
    close: 'Close',
    
    // AI Report
    aiAnalysis: 'AI Analysis',
    generatingReport: 'Generating report...',
    
    // Gender
    male: 'Male',
    female: 'Female',
    
    // Errors
    connectionError: 'Connection Error',
    invalidCredentials: 'Invalid credentials',
    deviceNotFound: 'Device not found',
    
    // Analytics
    historicalData: 'Historical Data',
    exportData: 'Export Data',
    dateRange: 'Date Range',
    
    // Misc
    language: 'LANG',
    device: 'Device'
  },
  hr: {
    // Auth
    login: 'Prijava',
    register: 'Registracija',
    username: 'Korisničko ime',
    password: 'Lozinka',
    email: 'Email',
    logout: 'Odjava',
    accessControl: 'Kontrola pristupa',
    connectSystem: 'Poveži sustav',
    deviceId: 'ID uređaja',
    
    // Navigation
    dashboard: 'Nadzorna ploča',
    analytics: 'Analitika',
    settings: 'Postavke',
    
    // Dashboard
    activeNow: 'Trenutno aktivno',
    liveTracking: 'Praćenje uživo',
    totalDetected: 'Ukupno otkriveno',
    uniqueIdsSinceBoot: 'Jedinstveni ID-ovi od pokretanja',
    genderDistribution: 'Raspodjela spola',
    maleFemale: 'Omjer muški / ženski',
    fps: 'FPS',
    inferenceSpeed: 'Brzina obrade',
    trafficTrend: 'Trend prometa',
    liveFeed: 'Prijenos uživo',
    
    // Time ranges
    minute: 'MINUTA',
    hour: 'SAT',
    day: 'DAN',
    month: 'MJESEC',
    year: 'GODINA',
    
    // Status
    online: 'Online',
    offline: 'Offline',
    simulationMode: 'Simulacijski način',
    
    // Actions
    startSim: 'Pokreni sim',
    stopSim: 'Zaustavi sim',
    generateAiReport: 'Generiraj AI izvještaj',
    close: 'Zatvori',
    
    // AI Report
    aiAnalysis: 'AI Analiza',
    generatingReport: 'Generiranje izvještaja...',
    
    // Gender
    male: 'Muški',
    female: 'Ženski',
    
    // Errors
    connectionError: 'Greška veze',
    invalidCredentials: 'Neispravni podaci',
    deviceNotFound: 'Uređaj nije pronađen',
    
    // Analytics
    historicalData: 'Povijesni podaci',
    exportData: 'Izvezi podatke',
    dateRange: 'Raspon datuma',
    
    // Misc
    language: 'JEZIK',
    device: 'Uređaj'
  },
  de: {
    // Auth
    login: 'Anmelden',
    register: 'Registrieren',
    username: 'Benutzername',
    password: 'Passwort',
    email: 'E-Mail',
    logout: 'Abmelden',
    accessControl: 'Zugangskontrolle',
    connectSystem: 'System verbinden',
    deviceId: 'Geräte-ID',
    
    // Navigation
    dashboard: 'Dashboard',
    analytics: 'Analytik',
    settings: 'Einstellungen',
    
    // Dashboard
    activeNow: 'Jetzt aktiv',
    liveTracking: 'Live-Verfolgung',
    totalDetected: 'Gesamt erkannt',
    uniqueIdsSinceBoot: 'Eindeutige IDs seit Start',
    genderDistribution: 'Geschlechterverteilung',
    maleFemale: 'Männlich / Weiblich',
    fps: 'FPS',
    inferenceSpeed: 'Verarbeitungsgeschwindigkeit',
    trafficTrend: 'Verkehrstrend',
    liveFeed: 'Live-Feed',
    
    // Time ranges
    minute: 'MINUTE',
    hour: 'STUNDE',
    day: 'TAG',
    month: 'MONAT',
    year: 'JAHR',
    
    // Status
    online: 'Online',
    offline: 'Offline',
    simulationMode: 'Simulationsmodus',
    
    // Actions
    startSim: 'Sim starten',
    stopSim: 'Sim stoppen',
    generateAiReport: 'KI-Bericht erstellen',
    close: 'Schließen',
    
    // AI Report
    aiAnalysis: 'KI-Analyse',
    generatingReport: 'Bericht wird erstellt...',
    
    // Gender
    male: 'Männlich',
    female: 'Weiblich',
    
    // Errors
    connectionError: 'Verbindungsfehler',
    invalidCredentials: 'Ungültige Anmeldedaten',
    deviceNotFound: 'Gerät nicht gefunden',
    
    // Analytics
    historicalData: 'Historische Daten',
    exportData: 'Daten exportieren',
    dateRange: 'Datumsbereich',
    
    // Misc
    language: 'SPRACHE',
    device: 'Gerät'
  }
};

// Create language store
function createI18nStore() {
  const stored = typeof localStorage !== 'undefined' 
    ? localStorage.getItem('language') 
    : null;
  
  const { subscribe, set } = writable(stored || 'en');

  return {
    subscribe,
    setLanguage: (lang) => {
      if (translations[lang]) {
        localStorage.setItem('language', lang);
        set(lang);
      }
    }
  };
}

export const language = createI18nStore();

// Derived store for current translations
export const t = derived(language, $lang => {
  return (key) => translations[$lang]?.[key] || translations['en'][key] || key;
});

// Get all available languages
export const availableLanguages = ['en', 'hr', 'de'];
