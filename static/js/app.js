/* DevLead CRM — application shell behaviour (vanilla JS, progressive enhancement). */
(function () {
  "use strict";

  const app = document.querySelector("[data-app]");
  const COLLAPSE_KEY = "devlead:sidebar-collapsed";
  const mobileQuery = window.matchMedia("(max-width: 1024px)");

  if (app) {
    const sidebar = document.getElementById("sidebar");
    const backdrop = app.querySelector(".app__backdrop");
    const openButton = document.querySelector("[data-nav-open]");
    const toggleButton = document.querySelector("[data-sidebar-toggle]");
    let lastFocus = null;

    // Desktop collapse, remembered between visits.
    const setCollapsed = (collapsed) => {
      app.classList.toggle("is-collapsed", collapsed);
      if (toggleButton) {
        toggleButton.setAttribute("aria-expanded", String(!collapsed));
        toggleButton.setAttribute(
          "aria-label",
          collapsed ? "Expandir menú lateral" : "Contraer menú lateral"
        );
        const use = toggleButton.querySelector("use");
        if (use) {
          const href = use.getAttribute("href").replace(/#.*$/, "");
          use.setAttribute("href", href + (collapsed ? "#chevron-right" : "#chevron-left"));
        }
      }
    };

    try {
      setCollapsed(window.localStorage.getItem(COLLAPSE_KEY) === "1");
    } catch (error) {
      setCollapsed(false);
    }

    if (toggleButton) {
      toggleButton.addEventListener("click", () => {
        const collapsed = !app.classList.contains("is-collapsed");
        setCollapsed(collapsed);
        try {
          window.localStorage.setItem(COLLAPSE_KEY, collapsed ? "1" : "0");
        } catch (error) {
          /* storage unavailable: keep the in-memory state only */
        }
      });
    }

    // Mobile / tablet off-canvas navigation.
    const openNav = () => {
      lastFocus = document.activeElement;
      app.classList.add("is-nav-open");
      if (backdrop) backdrop.hidden = false;
      if (openButton) openButton.setAttribute("aria-expanded", "true");
      const firstLink = sidebar && sidebar.querySelector("a, button");
      if (firstLink) firstLink.focus();
    };

    const closeNav = () => {
      if (!app.classList.contains("is-nav-open")) return;
      app.classList.remove("is-nav-open");
      if (backdrop) backdrop.hidden = true;
      if (openButton) openButton.setAttribute("aria-expanded", "false");
      if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
    };

    if (openButton) openButton.addEventListener("click", openNav);
    document.querySelectorAll("[data-nav-close]").forEach((element) => {
      element.addEventListener("click", closeNav);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && mobileQuery.matches) closeNav();
    });

    mobileQuery.addEventListener("change", (event) => {
      if (!event.matches) closeNav();
    });
  }

  // Toast messages: success ones hide themselves; errors stay until dismissed.
  document.querySelectorAll("[data-toasts] .toast").forEach((toast) => {
    const remove = () => {
      const list = toast.parentElement;
      toast.remove();
      if (list && !list.children.length) list.remove();
    };
    const close = toast.querySelector("[data-toast-close]");
    if (close) close.addEventListener("click", remove);
    if (toast.hasAttribute("data-autohide")) window.setTimeout(remove, 4000);
  });
})();
