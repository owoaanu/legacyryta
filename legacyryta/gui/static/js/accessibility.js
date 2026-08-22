// Accessibility & ARIA Landmarks Module for LegacyRyta Studio
class AccessibilityManager {
  constructor() {
    this.init();
  }

  init() {
    document.addEventListener("DOMContentLoaded", () => {
      this.enhanceAccessibility();
    });
  }

  enhanceAccessibility() {
    // Add aria-label to buttons that only contain icons
    document.querySelectorAll("button").forEach(btn => {
      if (!btn.getAttribute("aria-label") && !btn.innerText.strip()) {
        const icon = btn.querySelector("i");
        const title = btn.getAttribute("title");
        if (title) {
          btn.setAttribute("aria-label", title);
        } else if (icon) {
          const cls = icon.className;
          const label = cls.replace("ti ti-", "").replace("-", " ");
          btn.setAttribute("aria-label", label);
        }
      }
    });

    // Ensure tab elements have proper roles
    document.querySelectorAll(".tab-btn, .tab-item").forEach(tab => {
      if (!tab.getAttribute("role")) {
        tab.setAttribute("role", "tab");
      }
    });

    // Ensure modals have role="dialog"
    document.querySelectorAll(".modal-overlay, .modal-dialog").forEach(dialog => {
      if (!dialog.getAttribute("role")) {
        dialog.setAttribute("role", "dialog");
        dialog.setAttribute("aria-modal", "true");
      }
    });
  }
}

window.accessibilityManager = new AccessibilityManager();
