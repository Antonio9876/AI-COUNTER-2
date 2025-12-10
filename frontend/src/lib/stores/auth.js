import { writable, derived } from 'svelte/store';

// Initialize auth store with data from localStorage if available
function createAuthStore() {
  const stored = typeof localStorage !== 'undefined'
    ? localStorage.getItem('auth_token')
    : null;

  let initialValue = { token: null, user: null };

  if (stored) {
    try {
      initialValue = JSON.parse(stored);
    } catch (e) {
      console.error('Failed to parse stored auth:', e);
      if (typeof localStorage !== 'undefined') {
        localStorage.removeItem('auth_token');
      }
    }
  }

  const { subscribe, set, update } = writable(initialValue);

  return {
    subscribe,
    // set full auth object { token, user }
    set: (value) => {
      set(value);
      if (typeof localStorage !== 'undefined') {
        if (value && value.token) {
          localStorage.setItem('auth_token', JSON.stringify(value));
        } else {
          localStorage.removeItem('auth_token');
        }
      }
    },
    // convenient logout helper
    logout: () => {
      set({ token: null, user: null });
      if (typeof localStorage !== 'undefined') {
        localStorage.removeItem('auth_token');
      }
    },
    update
  };
}

// main auth store
export const auth = createAuthStore();

// derived store for boolean "is user logged in?"
export const isAuthenticated = derived(auth, ($auth) => {
  return !!($auth && $auth.token);
});
