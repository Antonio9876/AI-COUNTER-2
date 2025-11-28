import { writable, derived } from 'svelte/store';

// Create a writable store for statistics
function createStatsStore() {
  const initialState = {
    totalMales: 0,
    totalFemales: 0,
    activePeople: 0,
    fps: 0,
    events: [],
    chartData: []
  };

  const { subscribe, set, update } = writable(initialState);

  return {
    subscribe,
    updateStats: (stats) => {
      update(state => ({
        ...state,
        totalMales: stats.total_males ?? stats.totalMales ?? state.totalMales,
        totalFemales: stats.total_females ?? stats.totalFemales ?? state.totalFemales,
        activePeople: stats.active_people ?? stats.activePeople ?? state.activePeople,
        fps: stats.fps ?? state.fps
      }));
    },
    addEvent: (event) => {
      update(state => ({
        ...state,
        events: [
          {
            id: event.person_id || event.id,
            gender: event.gender,
            timestamp: event.timestamp || new Date().toISOString()
          },
          ...state.events
        ].slice(0, 50) // Keep last 50 events
      }));
    },
    setChartData: (data) => {
      update(state => ({
        ...state,
        chartData: data
      }));
    },
    reset: () => {
      set(initialState);
    }
  };
}

export const stats = createStatsStore();

// Derived stores
export const totalDetected = derived(stats, $stats => $stats.totalMales + $stats.totalFemales);

export const genderDistribution = derived(stats, $stats => {
  const total = $stats.totalMales + $stats.totalFemales;
  if (total === 0) return 50;
  return Math.round(($stats.totalMales / total) * 100);
});
