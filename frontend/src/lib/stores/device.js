import { writable, derived } from 'svelte/store';

// Create a writable store for device state
function createDeviceStore() {
  const storedDevice = typeof localStorage !== 'undefined' 
    ? localStorage.getItem('currentDevice') 
    : null;
  
  const initialState = storedDevice 
    ? JSON.parse(storedDevice) 
    : { 
        deviceId: null, 
        isOnline: false, 
        cameraResolution: '1280x720',
        isSimulating: false
      };

  const { subscribe, set, update } = writable(initialState);

  return {
    subscribe,
    setDevice: (device) => {
      const deviceData = {
        deviceId: device.device_id || device.deviceId,
        isOnline: device.is_online || device.isOnline || false,
        cameraResolution: device.camera_resolution || device.cameraResolution || '1280x720',
        isSimulating: false
      };
      localStorage.setItem('currentDevice', JSON.stringify(deviceData));
      set(deviceData);
    },
    updateStatus: (isOnline, cameraResolution) => {
      update(state => {
        const newState = { 
          ...state, 
          isOnline: isOnline !== undefined ? isOnline : state.isOnline,
          cameraResolution: cameraResolution || state.cameraResolution
        };
        localStorage.setItem('currentDevice', JSON.stringify(newState));
        return newState;
      });
    },
    setSimulating: (isSimulating) => {
      update(state => {
        const newState = { ...state, isSimulating };
        localStorage.setItem('currentDevice', JSON.stringify(newState));
        return newState;
      });
    },
    clear: () => {
      localStorage.removeItem('currentDevice');
      set({ deviceId: null, isOnline: false, cameraResolution: '1280x720', isSimulating: false });
    }
  };
}

export const device = createDeviceStore();

// Derived store for device ID
export const deviceId = derived(device, $device => $device.deviceId);

// Derived store for connection status
export const isDeviceConnected = derived(device, $device => $device.deviceId !== null);
