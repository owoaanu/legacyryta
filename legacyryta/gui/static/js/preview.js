/**
 * LegacyRyta Studio Multi-Device Preview Engine
 * Provides simulated viewport frames (Print Spread, Kindle Paperwhite, Tablet, Mobile)
 * and hash-cached incremental preview rendering.
 */

export const DEVICE_VIEWPORTS = {
  print: { width: '550px', label: 'Print Proof (Spread)', icon: 'ti-book' },
  kindle: { width: '400px', label: 'Kindle Paperwhite', icon: 'ti-device-tablet' },
  tablet: { width: '480px', label: 'Tablet (iPad)', icon: 'ti-device-ipad' },
  mobile: { width: '340px', label: 'Smartphone', icon: 'ti-device-mobile' }
};

export class PreviewEngine {
  constructor(containerId) {
    this.container = document.getElementById(containerId);
    this.currentMode = 'print';
    this.cache = new Map();
  }

  setDeviceMode(mode) {
    if (!DEVICE_VIEWPORTS[mode]) return;
    this.currentMode = mode;
    if (this.container) {
      this.container.style.maxWidth = DEVICE_VIEWPORTS[mode].width;
    }
  }

  getRenderHash(ast) {
    return JSON.stringify(ast.styling) + '-' + (ast.chapters ? ast.chapters.length : 0);
  }
}
