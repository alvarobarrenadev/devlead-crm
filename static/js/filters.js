/* Submit filter forms when a select changes (the submit button remains for no-JS use). */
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
})();
