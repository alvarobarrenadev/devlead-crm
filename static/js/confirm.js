/* Confirmation dialog for destructive or state-changing POST actions.
   Links marked with data-confirm keep working as plain links (server confirmation page)
   when JavaScript is unavailable. Native <dialog> provides Escape, focus containment
   and focus restoration. */
(function () {
  "use strict";

  const dialog = document.getElementById("confirm-dialog");
  if (!dialog || typeof dialog.showModal !== "function") return;

  const form = dialog.querySelector("[data-confirm-form]");
  const title = dialog.querySelector("#confirm-dialog-title");
  const message = dialog.querySelector("#confirm-dialog-message");
  const warning = dialog.querySelector("[data-confirm-warning]");
  const submit = dialog.querySelector("[data-confirm-submit]");
  let opener = null;

  document.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-confirm]");
    if (!trigger) return;
    event.preventDefault();
    opener = trigger;
    form.action = trigger.dataset.confirmAction || trigger.getAttribute("href");
    title.textContent = trigger.dataset.confirmTitle || "¿Confirmar acción?";
    message.textContent = trigger.dataset.confirmMessage || "";
    submit.textContent = trigger.dataset.confirmLabel || "Confirmar";
    submit.className = "btn " + (trigger.dataset.confirmVariant || "btn--danger");
    const warningText = trigger.dataset.confirmWarning || "";
    warning.hidden = !warningText;
    warning.querySelector("p").textContent = warningText;
    dialog.showModal();
    dialog.querySelector("[data-dialog-cancel]").focus();
  });

  dialog.querySelector("[data-dialog-cancel]").addEventListener("click", () => dialog.close());

  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });

  dialog.addEventListener("close", () => {
    if (opener && document.contains(opener)) opener.focus();
  });
})();
