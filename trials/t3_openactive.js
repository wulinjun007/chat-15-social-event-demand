// OpenActive data-model-validator 校验本站导出的 ScheduledSession；node t3_openactive.js > t3_openactive.json
const C = require("../lib/core.js");
const { validate } = require("@openactive/data-model-validator");
(async () => {
  const dates = C.schedule({ type: "monthly", nth: 3, day: 6 }, "2026-12-01", 3);
  const items = C.toOpenActive({ name: "周末城市散步", base: "https://example.org/sessions/", price: 0 }, dates);
  const out = { version: require("@openactive/data-model-validator/package.json").version, items: [] };
  for (const it of items) {
    const r = await validate(it, { loadRemoteJson: true, remoteJsonCachePath: __dirname + "/.oa-cache", remoteJsonCacheTimeToLive: 86400, validationMode: "RPDEFeed" });
    const by = s => r.filter(x => x.severity === s).map(x => x.path + " " + x.type + " " + (x.message || "").slice(0, 120));
    out.items.push({ id: it["@id"], failures: by("failure"), warnings: by("warning").length, suggestions: by("suggestion").length });
  }
  out.warningSample = []; for (const it of items.slice(0,1)) { const r = await validate(it, { loadRemoteJson: true, remoteJsonCachePath: __dirname + "/.oa-cache", remoteJsonCacheTimeToLive: 86400, validationMode: "RPDEFeed" }); out.warningSample = r.filter(x => x.severity === "warning").map(x => x.path + " " + x.type).slice(0, 25); }
  out.failureTotal = out.items.reduce((t, i) => t + i.failures.length, 0);
  console.log(JSON.stringify(out, null, 1));
})();
