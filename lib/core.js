/* 复参簿核心计算：纯函数，浏览器与 node 共用。MIT */
(function (root) {
  "use strict";
  var PHONE = /(?:\+?86[- ]?)?1[3-9]\d{9}/g, EMAIL = /[\w.+-]+@[\w-]+\.[\w.]+/g;
  function maskPII(s) {
    var hits = 0;
    s = String(s).replace(PHONE, function (m) { hits++; return m.slice(0, 3) + "****" + m.slice(-2); })
      .replace(EMAIL, function () { hits++; return "（邮箱已隐去）"; });
    return { text: s, hits: hits };
  }
  function isDate(s) { return /^\d{4}-\d{2}-\d{2}$/.test(s) && !isNaN(Date.parse(s + "T00:00:00Z")); }
  // 每行：日期, 报名数, 到场代号（空格/顿号/逗号分隔）。# 开头为注释。
  function parseLog(text) {
    var out = [], errors = [], masked = 0;
    String(text || "").split(/\r?\n/).forEach(function (raw, i) {
      var line = raw.trim(); if (!line || line[0] === "#") return;
      var m = maskPII(line); masked += m.hits; line = m.text;
      var parts = line.split(/\s*[,，\t]\s*/);
      var date = parts[0], rsvpS = parts[1] == null ? "" : parts[1];
      if (!isDate(date)) { errors.push("第 " + (i + 1) + " 行：日期要写成 2026-11-05 这样"); return; }
      var rsvp = rsvpS === "" || rsvpS === "-" ? null : Number(rsvpS);
      if (rsvp !== null && (!isFinite(rsvp) || rsvp < 0)) { errors.push("第 " + (i + 1) + " 行：报名数不是数字"); return; }
      var ids = parts.slice(2).join(" ").split(/[\s、]+/).filter(Boolean);
      var seen = {}, uniq = [];
      ids.forEach(function (x) { if (!seen[x]) { seen[x] = 1; uniq.push(x); } });
      out.push({ date: date, rsvp: rsvp, ids: uniq, line: i + 1 });
    });
    out.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
    for (var k = 1; k < out.length; k++) if (out[k].date === out[k - 1].date) errors.push(out[k].date + " 出现两次，按两场分别计算");
    return { sessions: out, errors: errors, masked: masked };
  }
  function r1(x) { return Math.round(x * 1000) / 1000; }
  // KM：时长 = 首次到最后一次出现跨过的场次数（含两端）；最后一次出现后又连续缺席 lapseN 场 = 流失事件，否则删失
  function km(durs, events) {
    var times = durs.slice().filter(function (_, i) { return events[i]; });
    var uniq = Array.from(new Set(times)).sort(function (a, b) { return a - b; });
    var S = 1, curve = [{ t: 0, s: 1, atRisk: durs.length }];
    uniq.forEach(function (t) {
      var atRisk = durs.filter(function (d) { return d >= t; }).length;
      var d = durs.filter(function (x, i) { return x === t && events[i]; }).length;
      if (atRisk > 0) { S = S * (1 - d / atRisk); curve.push({ t: t, s: r1(S), atRisk: atRisk, died: d }); }
    });
    return curve;
  }
  function analyze(sessions, opt) {
    opt = opt || {}; var lapseN = opt.lapseN || 3, n = sessions.length;
    var people = {}, rows = [], sumR = 0, sumA = 0;
    sessions.forEach(function (s, i) {
      var nw = 0;
      s.ids.forEach(function (id) { if (!people[id]) { people[id] = []; nw++; } people[id].push(i); });
      var a = s.ids.length;
      if (s.rsvp) { sumR += s.rsvp; sumA += a; }
      rows.push({ date: s.date, rsvp: s.rsvp, came: a, show: s.rsvp ? r1(a / s.rsvp) : null, fresh: nw, back: a - nw, backShare: a ? r1((a - nw) / a) : null });
    });
    var ids = Object.keys(people), rep = 0, reg = [], durs = [], evs = [], ret3 = 0, ret3Base = 0;
    ids.forEach(function (id) {
      var v = people[id], first = v[0], last = v[v.length - 1];
      if (v.length >= 2) rep++;
      var span = n - first;
      if (v.length >= 3 && v.length / span >= 0.5) reg.push({ id: id, times: v.length, span: span });
      durs.push(last - first + 1); evs.push(n - 1 - last >= lapseN);
      if (n - 1 - first >= 3) { ret3Base++; if (v.some(function (j) { return j > first && j <= first + 3; })) ret3++; }
    });
    reg.sort(function (a, b) { return b.times - a.times || (a.id < b.id ? -1 : 1); });
    return {
      sessions: n, unique: ids.length, visits: rows.reduce(function (t, r) { return t + r.came; }, 0),
      repeaters: rep, repeatShare: ids.length ? r1(rep / ids.length) : null,
      regulars: reg, showRate: sumR ? r1(sumA / sumR) : null,
      back3: ret3Base ? r1(ret3 / ret3Base) : null, back3Base: ret3Base,
      rows: rows, km: km(durs, evs), durations: durs, events: evs, lapseN: lapseN,
      perPerson: ids.map(function (id) { return { id: id, times: people[id].length, first: sessions[people[id][0]].date, last: sessions[people[id][people[id].length - 1]].date }; })
    };
  }
  // 排期：weekly(星期几们) / biweekly / monthly-nth(第 n 个星期几，-1 为最后一个)
  function pad(x) { return (x < 10 ? "0" : "") + x; }
  function ymd(d) { return d.getUTCFullYear() + "-" + pad(d.getUTCMonth() + 1) + "-" + pad(d.getUTCDate()); }
  function schedule(rule, start, count) {
    var d = new Date(start + "T00:00:00Z"), out = [], guard = 0;
    if (isNaN(d)) return out;
    count = Math.max(1, Math.min(52, count || 6));
    if (rule.type === "weekly" || rule.type === "biweekly") {
      var step = rule.type === "weekly" ? 1 : 2, days = (rule.days || []).slice().sort();
      if (!days.length) return out;
      var ws = new Date(d); ws.setUTCDate(ws.getUTCDate() - ws.getUTCDay());
      while (out.length < count && guard++ < 600) {
        for (var k = 0; k < days.length && out.length < count; k++) {
          var x = new Date(ws); x.setUTCDate(ws.getUTCDate() + days[k]);
          if (x >= d) out.push(ymd(x));
        }
        ws.setUTCDate(ws.getUTCDate() + 7 * step);
      }
    } else if (rule.type === "monthly") {
      var y = d.getUTCFullYear(), m = d.getUTCMonth();
      while (out.length < count && guard++ < 600) {
        var hit = null;
        if (rule.nth > 0) {
          var f = new Date(Date.UTC(y, m, 1)), off = (rule.day - f.getUTCDay() + 7) % 7;
          var day = 1 + off + 7 * (rule.nth - 1); var t = new Date(Date.UTC(y, m, day));
          if (t.getUTCMonth() === m) hit = t;
        } else {
          var l = new Date(Date.UTC(y, m + 1, 0)), back = (l.getUTCDay() - rule.day + 7) % 7;
          hit = new Date(Date.UTC(y, m, l.getUTCDate() - back));
        }
        if (hit && hit >= d) out.push(ymd(hit));
        m++; if (m > 11) { m = 0; y++; }
      }
    }
    return out;
  }
  // 导出：城市散步 → OpenActive ScheduledSession（Walking 概念）；其它（OpenActive 活动表只收身体活动）→ schema.org Event
  var OA_WALKING = { "@type": "Concept", "@id": "https://openactive.io/activity-list#95092977-5a20-4d6e-b312-8fddabe71544", prefLabel: "Walking", inScheme: "https://openactive.io/activity-list" };
  function slugDate(dt) { return dt.replace(/-/g, ""); }
  function toOpenActive(info, dates) {
    var base = (info.base || "https://example.org/sessions/").replace(/\/?$/, "/"), sid = base + "series-1";
    var series = {
      "@type": "SessionSeries", "@id": sid, name: info.name || "周末城市散步", url: info.url || sid,
      activity: [OA_WALKING],
      organizer: { "@type": "Organization", "@id": (info.orgUrl || "https://example.org/") + "#organizer", name: info.organizer || "（主理人名称，请填写）", url: info.orgUrl || "https://example.org/" },
      location: { "@type": "Place", name: info.place || "（集合点名称，请填写）", address: { "@type": "PostalAddress", streetAddress: info.street || "（街道门牌，请填写）", addressLocality: info.city || "上海", addressRegion: info.region || "上海", postalCode: info.postcode || "200000", addressCountry: "CN" } },
      offers: [{ "@type": "Offer", "@id": sid + "#offer-1", name: info.priceName || "AA", price: info.price == null ? 0 : info.price, priceCurrency: "CNY" }]
    };
    return dates.map(function (dt) {
      return {
        "@context": "https://openactive.io/", "@type": "ScheduledSession", "@id": sid + "/" + slugDate(dt),
        identifier: slugDate(dt), startDate: dt + "T" + (info.time || "14:00") + ":00+08:00", endDate: dt + "T" + (info.endTime || "17:00") + ":00+08:00",
        duration: info.duration || "PT3H", eventStatus: "https://schema.org/EventScheduled", maximumAttendeeCapacity: info.capacity || 20,
        superEvent: series
      };
    });
  }
  function toSchemaEvent(info, dates) {
    return {
      "@context": "https://schema.org", "@type": "EventSeries", name: info.name || "周四桌游夜",
      organizer: { "@type": "Organization", name: info.organizer || "（主理人名称，请填写）" },
      subEvent: dates.map(function (dt) {
        return { "@type": "Event", name: (info.name || "周四桌游夜") + " " + dt, startDate: dt + "T" + (info.time || "19:00") + ":00+08:00", endDate: dt + "T" + (info.endTime || "22:00") + ":00+08:00",
          eventStatus: "https://schema.org/EventScheduled", eventAttendanceMode: "https://schema.org/OfflineEventAttendanceMode", maximumAttendeeCapacity: info.capacity || 16,
          location: { "@type": "Place", name: info.place || "（场地名称，请填写）", address: { "@type": "PostalAddress", addressLocality: info.city || "上海", addressCountry: "CN" } },
          offers: { "@type": "Offer", price: info.price == null ? 0 : info.price, priceCurrency: "CNY" } };
      })
    };
  }
  function toCSV(a) {
    var h = ["日期", "报名", "到场", "到场率", "新人", "回头", "回头占比"];
    return [h.join(",")].concat(a.rows.map(function (r) { return [r.date, r.rsvp == null ? "" : r.rsvp, r.came, r.show == null ? "" : r.show, r.fresh, r.back, r.backShare == null ? "" : r.backShare].join(","); })).join("\n") + "\n";
  }
  var api = { maskPII: maskPII, parseLog: parseLog, analyze: analyze, km: km, schedule: schedule, toOpenActive: toOpenActive, toSchemaEvent: toSchemaEvent, toCSV: toCSV };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Fucan = api;
})(this);
