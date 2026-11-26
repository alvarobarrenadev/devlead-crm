/* DevLead CRM — small form enhancements (password visibility, submit feedback). */
(function () {
  "use strict";

  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const input = document.getElementById(button.dataset.passwordToggle);
    if (!input) return;
    button.addEventListener("click", () => {
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      button.setAttribute("aria-pressed", String(show));
      button.setAttribute("aria-label", show ? "Ocultar contraseña" : "Mostrar contraseña");
      const use = button.querySelector("use");
      if (use) {
        const base = use.getAttribute("href").replace(/#.*$/, "");
        use.setAttribute("href", base + (show ? "#eye-off" : "#eye"));
      }
    });
  });

  // Reset to hidden before submitting so the browser never stores a visible field state.
  document.querySelectorAll("[data-loading-form]").forEach((form) => {
    form.addEventListener("submit", () => {
      form.querySelectorAll("[data-password-toggle]").forEach((button) => {
        const input = document.getElementById(button.dataset.passwordToggle);
        if (input) input.type = "password";
      });
      const submit = form.querySelector("[data-loading-label]");
      if (!submit) return;
      const spinner = submit.querySelector(".btn__spinner");
      const label = submit.querySelector("[data-label]");
      if (spinner) spinner.hidden = false;
      if (label) label.textContent = submit.dataset.loadingLabel;
      submit.setAttribute("aria-disabled", "true");
    });
  });
})();
