// Routes the portfolio contact forms to Sohil's Gmail through Web3Forms.
// The forms keep their normal Framer behaviour and "Thanks" screen; only the
// request Framer would send to its own form service is redirected, so each
// message is sent once, by Web3Forms.
(function () {
  var ACCESS_KEY = "67605b78-ef9f-4b53-aca6-1d5b5650cc87";
  var FRAMER_FORMS = "api.framer.com/forms/";
  var FIELDS = ["Name", "Email", "Message"];
  var HONEYPOTS = ["subject", "feedback", "website", "comments", "title", "details", "message", "remarks", "company", "notes", "description"];
  var realFetch = window.fetch.bind(window);

  function readBody(body) {
    var out = {};
    if (!body) return out;
    if (typeof FormData !== "undefined" && body instanceof FormData) {
      body.forEach(function (v, k) { out[k] = typeof v === "string" ? v : ""; });
    } else if (typeof URLSearchParams !== "undefined" && body instanceof URLSearchParams) {
      body.forEach(function (v, k) { out[k] = v; });
    } else if (typeof body === "string") {
      try { out = JSON.parse(body); } catch (e) { new URLSearchParams(body).forEach(function (v, k) { out[k] = v; }); }
    }
    return out;
  }

  function sendToWeb3Forms(fields) {
    for (var i = 0; i < HONEYPOTS.length; i++) {
      if ((fields[HONEYPOTS[i]] || "").toString().trim()) return Promise.resolve(true); // bot: pretend success
    }
    var payload = {
      access_key: ACCESS_KEY,
      subject: "New inquiry from sohil.site",
      from_name: "sohil.site contact form",
      page: location.pathname
    };
    FIELDS.forEach(function (f) { payload[f.toLowerCase()] = (fields[f] || "").toString().trim(); });
    if (payload.email) payload.replyto = payload.email;
    return realFetch("https://api.web3forms.com/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload)
    }).then(function (r) { return r.json(); })
      .then(function (res) { return !!res.success; })
      .catch(function () { return false; });
  }

  window.fetch = function (input, init) {
    var url = typeof input === "string" ? input : (input && input.url) || String(input || "");
    if (url.indexOf(FRAMER_FORMS) === -1) return realFetch(input, init);
    return sendToWeb3Forms(readBody(init && init.body)).then(function (ok) {
      return new Response(JSON.stringify(ok ? { success: true } : { error: "failed" }), {
        status: ok ? 200 : 500,
        headers: { "Content-Type": "application/json" }
      });
    });
  };
})();
