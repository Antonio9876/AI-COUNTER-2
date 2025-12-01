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
    devices: 'Devices', // Added new menu item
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
    
    // Actions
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
    login: 'Prijava',
    register: 'Registracija',
    username: 'Korisničko ime',
    password: 'Lozinka',
    email: 'Email',
    logout: 'Odjava',
    accessControl: 'Kontrola pristupa',
    connectSystem: 'Poveži sustav',
    deviceId: 'ID uređaja',
    dashboard: 'Nadzorna ploča',
    analytics: 'Analitika',
    devices: 'Uređaji',
    settings: 'Postavke',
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
    minute: 'MINUTA',
    hour: 'SAT',
    day: 'DAN',
    month: 'MJESEC',
    year: 'GODINA',
    online: 'Online',
    offline: 'Offline',
    generateAiReport: 'Generiraj AI izvještaj',
    close: 'Zatvori',
    aiAnalysis: 'AI Analiza',
    generatingReport: 'Generiranje izvještaja...',
    male: 'Muški',
    female: 'Ženski',
    connectionError: 'Greška veze',
    invalidCredentials: 'Neispravni podaci',
    deviceNotFound: 'Uređaj nije pronađen',
    historicalData: 'Povijesni podaci',
    exportData: 'Izvezi podatke',
    dateRange: 'Raspon datuma',
    language: 'JEZIK',
    device: 'Uređaj'
  },
  de: {
    login: 'Anmelden',
    register: 'Registrieren',
    username: 'Benutzername',
    password: 'Passwort',
    email: 'E-Mail',
    logout: 'Abmelden',
    accessControl: 'Zugangskontrolle',
    connectSystem: 'System verbinden',
    deviceId: 'Geräte-ID',
    dashboard: 'Dashboard',
    analytics: 'Analytik',
    devices: 'Geräte',
    settings: 'Einstellungen',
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
    minute: 'MINUTE',
    hour: 'STUNDE',
    day: 'TAG',
    month: 'MONAT',
    year: 'JAHR',
    online: 'Online',
    offline: 'Offline',
    generateAiReport: 'KI-Bericht erstellen',
    close: 'Schließen',
    aiAnalysis: 'KI-Analyse',
    generatingReport: 'Bericht wird erstellt...',
    male: 'Männlich',
    female: 'Weiblich',
    connectionError: 'Verbindungsfehler',
    invalidCredentials: 'Ungültige Anmeldedaten',
    deviceNotFound: 'Gerät nicht gefunden',
    historicalData: 'Historische Daten',
    exportData: 'Daten exportieren',
    dateRange: 'Datumsbereich',
    language: 'SPRACHE',
    device: 'Gerät'
  }
};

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

export const t = derived(language, $lang => {
  return (key) => translations[$lang]?.[key] || translations['en'][key] || key;
});

export const availableLanguages = ['en', 'hr', 'de'];