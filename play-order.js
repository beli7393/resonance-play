/* Order block for the free demo: build the prefilled email from the form and keep the ZIP in step.
   Loaded deferred so it is not on the first-turn path. */
  (function () {
    "use strict";
    var form = document.getElementById("order-now-form");
    var select = document.getElementById("order-tier");
    var nameInput = document.getElementById("order-name");
    var emailInput = document.getElementById("order-email");
    var optionalInput = document.getElementById("order-optional");
    var fallback = document.getElementById("order-fallback-link");
    var zipName = document.getElementById("order-now-zip");
    var zipInfo = document.getElementById("order-now-zip-info");
    if (!form || !select || !fallback) return;

    function decodePart(value) {
      try { return decodeURIComponent(value); } catch (e) { return value; }
    }

    function buildHref() {
      var option = select.options[select.selectedIndex];
      if (!option) return "";
      var raw = option.getAttribute("data-href") || "";
      var q = raw.indexOf("?");
      var bodyAt = raw.indexOf("&body=");
      if (q === -1 || bodyAt === -1) return raw;
      var subject = decodePart(raw.slice(q + 1, bodyAt).replace(/^subject=/, ""));
      var body = decodePart(raw.slice(bodyAt + 6));
      var name = nameInput ? nameInput.value.trim() : "";
      var email = emailInput ? emailInput.value.trim() : "";
      var optional = optionalInput ? optionalInput.value.trim() : "";
      body = body.replace(/^Name:.*$/m, function () { return "Name: " + name; });
      body = body.replace(/^Email:.*$/m, function () { return "Email: " + email; });
      body = body.replace(/^Anything optional:.*$/m, function () { return "Anything optional: " + optional; });
      return "mailto:mizeandmagic@outlook.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    }

    function sync() {
      var option = select.options[select.selectedIndex];
      if (!option) return;
      if (zipName && option.getAttribute("data-zip")) zipName.textContent = option.getAttribute("data-zip");
      if (zipInfo && option.getAttribute("data-zip-info")) zipInfo.textContent = "(" + option.getAttribute("data-zip-info") + ")";
      fallback.href = buildHref();
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      sync();
      fallback.click();
    });
    select.addEventListener("change", sync);
    [nameInput, emailInput, optionalInput].forEach(function (input) {
      if (input) input.addEventListener("input", sync);
    });
    sync();
  })();
