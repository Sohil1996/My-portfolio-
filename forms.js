// Sends the portfolio contact forms to Sohil's Gmail through Web3Forms.
(function () {
  var ACCESS_KEY = "67605b78-ef9f-4b53-aca6-1d5b5650cc87";
  var FIELDS = ["Name", "Email", "Message"];
  var HONEYPOTS = ["subject", "feedback", "website", "comments", "title", "details", "message", "remarks", "company", "notes", "description"];

  function label(btn, text) {
    var p = btn.querySelector("p") || btn;
    if (!btn.dataset.originalLabel) btn.dataset.originalLabel = p.textContent;
    p.textContent = text;
  }

  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form || !form.hasAttribute("data-framer-form")) return;
    e.preventDefault();
    e.stopImmediatePropagation();

    var data = new FormData(form);
    var btn = form.querySelector('button[type="submit"]');
    for (var i = 0; i < HONEYPOTS.length; i++) {
      if ((data.get(HONEYPOTS[i]) || "").toString().trim()) { form.reset(); return; }
    }

    var payload = {
      access_key: ACCESS_KEY,
      subject: "New inquiry from sohil.site",
      from_name: "sohil.site contact form",
      page: location.pathname,
      botcheck: ""
    };
    FIELDS.forEach(function (f) { payload[f.toLowerCase()] = (data.get(f) || "").toString().trim(); });
    if (!payload.email || !payload.message) { if (btn) label(btn, "Add your email and message"); return; }
    payload.replyto = payload.email;

    if (btn) { btn.disabled = true; label(btn, "Sending…"); }
    fetch("https://api.web3forms.com/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload)
    })
      .then(function (r) { return r.json(); })
      .then(function (res) {
        if (!res.success) throw new Error(res.message || "failed");
        form.reset();
        if (btn) label(btn, "Message sent. Thank you!");
      })
      .catch(function () { if (btn) label(btn, "Couldn’t send. Please email sohilreda1@gmail.com"); })
      .finally(function () {
        if (btn) setTimeout(function () { btn.disabled = false; label(btn, btn.dataset.originalLabel); }, 5000);
      });
  }, true);
})();
