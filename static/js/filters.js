/* Submit forms when a select changes. Buttons marked data-nojs are only the fallback
   for browsers without JavaScript, so they are hidden once this runs. */
(function () {
  "use strict";
  document.querySelectorAll("select[data-autosubmit]").forEach((select) => {
    select.addEventListener("change", () => {
      const form = select.form;
      const page = form && form.querySelector("input[name=page]");
      if (page) page.remove();
      if (form) form.requestSubmit();
    });
  });
  document.querySelectorAll("[data-nojs]").forEach((button) => {
    button.hidden = true;
  });
})();
