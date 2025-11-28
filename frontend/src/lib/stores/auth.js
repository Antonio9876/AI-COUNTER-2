import { writable, derived } from 'svelte/store';

// Create a writable store for auth state
function createAuthStore() {
  // Try to get initial state from localStorage
  const storedAuth = typeof localStorage !== 'undefined' 
    ? localStorage.getItem('auth') 
    : null;
  
  const initialState = storedAuth 
    ? JSON.parse(storedAuth) 
    : { user: null, token: null, isAuthenticated: false };

  const { subscribe, set, update } = writable(initialState);

  return {
    subscribe,
    login: (token, user) => {
      const authData = { user, token, isAuthenticated: true };
      localStorage.setItem('auth', JSON.stringify(authData));
      set(authData);
    },
    logout: () => {
      localStorage.removeItem('auth');
      localStorage.removeItem('currentDevice');
      set({ user: null, token: null, isAuthenticated: false });
    },
    updateUser: (user) => {
      update(state => {
        const newState = { ...state, user };
        localStorage.setItem('auth', JSON.stringify(newState));
        return newState;
      });
    }
  };
}

export const auth = createAuthStore();

// Derived store for just the token
export const token = derived(auth, $auth => $auth.token);

// Derived store for checking if authenticated
export const isAuthenticated = derived(auth, $auth => $auth.isAuthenticated);
