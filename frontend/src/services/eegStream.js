import { io } from 'socket.io-client';
const WS_URL = import.meta.env.VITE_WS_URL || 'http://localhost:5000';

class EEGStream {
  constructor() { this.socket = null; }
  connect(handlers = {}) {
    if (this.socket) this.disconnect();
    this.socket = io(WS_URL, { transports: ['websocket', 'polling'] });
    Object.entries(handlers).forEach(([event, cb]) => this.socket.on(event, cb));
    return this.socket;
  }
  sendBatch(batch) { this.socket?.emit('batch_data', { batch }); }
  sendEEGData(value, timestamp = Date.now()) { this.socket?.emit('eeg_data', { value, timestamp }); }
  disconnect() { this.socket?.removeAllListeners(); this.socket?.disconnect(); this.socket = null; }
}
export default new EEGStream();
