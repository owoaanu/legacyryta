/**
 * LegacyRyta Studio Event-Driven State Store
 * Manages AST state transitions, event subscriptions, and history delta patches.
 */

export class StateStore {
  constructor(initialState = null) {
    this.state = initialState;
    this.listeners = new Set();
    this.history = [];
    this.historyIndex = -1;
  }

  setState(newState) {
    this.state = newState;
    this.notify();
  }

  updateStyling(key, value) {
    if (!this.state || !this.state.styling) return;
    this.state.styling[key] = value;
    this.notify('styling');
  }

  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  notify(changeType = 'all') {
    for (const listener of this.listeners) {
      try {
        listener(this.state, changeType);
      } catch (err) {
        console.error('StateStore listener error:', err);
      }
    }
  }
}

export const globalStore = new StateStore();
