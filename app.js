(function () {
"use strict";
var C = window.Fucan, $ = function (s) { return document.querySelector(s); };
var WD = ["日", "一", "二", "三", "四", "五", "六"];
var KEY = "fucan.log.v1", last = null, plan = null;
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
function pct(x) { return x == null ? "—" : Math.round(x * 100) + "%"; }
function dl(name, text, type) { var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: type })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
// tabs
var tabs = [$("#tab-a"), $("#tab-b")];
tabs.forEach(function (t, i) {
  t.addEventListener("click", function () { sel(i); });
  t.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { var j = (i + (e.key === "ArrowRight" ? 1 : 1)) % 2; sel(j); tabs[j].focus(); } });
});
function sel(i) { tabs.forEach(function (t, k) { t.setAttribute("aria-selected", k === i); t.tabIndex = k === i ? 0 : -1; $("#" + t.getAttribute("aria-controls")).hidden = k !== i; }); }
// 复参簿
var log = $("#log"); log.value = localStorage.getItem(KEY) || "";
log.addEventListener("input", function () { localStorage.setItem(KEY, log.value); });
$("#b-demo").addEventListener("click", function () { fetch("data/demo-log.txt").then(function (r) { return r.text(); }).then(function (t) { log.value = t; localStorage.setItem(KEY, t); run(); }); });
$("#b-clear").addEventListener("click", function () { log.value = ""; localStorage.removeItem(KEY); $("#out").innerHTML = '<p class="empty">已清空。</p>'; $("#msgs").innerHTML = ""; $("#b-csv").disabled = true; last = null; });
$("#b-run").addEventListener("click", run);
$("#lapse").addEventListener("change", function () { if (last) run(); });
$("#b-csv").addEventListener("click", function () { if (last) dl("fucan-sessions.csv", "\ufeff" + C.toCSV(last), "text/csv;charset=utf-8"); });
function kmSvg(km, total) {
  var W = 520, H = 200, L = 44, B = 30, T = 12, R = 12, mx = Math.max(total, 1);
  var x = function (t) { return L + (W - L - R) * t / mx; }, y = function (s) { return T + (H - T - B) * (1 - s); };
  var d = "M" + x(0) + "," + y(1), prev = 1;
  km.slice(1).forEach(function (p) { d += " H" + x(p.t).toFixed(1) + " V" + y(p.s).toFixed(1); prev = p.s; });
  d += " H" + x(mx);
  var g = "";
  [0, 0.25, 0.5, 0.75, 1].forEach(function (s) { g += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y(s) + '" y2="' + y(s) + '" class="gl"/><text x="' + (L - 6) + '" y="' + (y(s) + 4) + '" text-anchor="end">' + Math.round(s * 100) + '%</text>'; });
  for (var t = 0; t <= mx; t += Math.max(1, Math.ceil(mx / 10))) g += '<text x="' + x(t) + '" y="' + (H - 10) + '" text-anchor="middle">' + t + '</text>';
  return '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="留存曲线：横轴为从第一次来起经过的场次，纵轴为仍在来的比例"><g class="ax">' + g + '</g><path d="' + d + '" class="kmline"/></svg>';
}
function run() {
  var p = C.parseLog(log.value), m = [];
  if (p.masked) m.push('<p class="warn">发现 ' + p.masked + ' 处像手机号或邮箱的内容，已打码。请改用代号。</p>');
  p.errors.forEach(function (e) { m.push('<p class="warn">' + esc(e) + "</p>"); });
  if (!p.sessions.length) { $("#msgs").innerHTML = m.join("") || '<p class="warn">没有读到有效的行。</p>'; return; }
  if (p.sessions.length < 6) m.push('<p class="note">只有 ' + p.sessions.length + " 场，留存曲线波动会很大，至少记 6 场再下结论。</p>");
  $("#msgs").innerHTML = m.join("");
  var a = C.analyze(p.sessions, { lapseN: +$("#lapse").value }); last = a; $("#b-csv").disabled = false;
  var lastRow = a.rows[a.rows.length - 1];
  var h = '<div class="tiles">' +
    tile(a.sessions, "场次") + tile(a.unique, "不同的人") + tile(a.visits, "总人次") + tile(pct(a.showRate), "到场 / 报名", "只算填了报名数的场次") +
    tile(pct(a.repeatShare), "来过 2 次以上", a.repeaters + " 人") + tile(pct(a.back3), "3 场内再来", a.back3Base ? "基数 " + a.back3Base + " 人" : "场次不够") + tile(a.regulars.length, "常客", "来过 ≥3 次且出勤 ≥50%") + "</div>";
  h += '<h4>每场</h4><div class="tw" tabindex="0" role="region" aria-label="每场统计"><table class="ses"><thead><tr><th>日期</th><th>报名</th><th>到场</th><th>到场率</th><th>新人</th><th>回头</th></tr></thead><tbody>';
  a.rows.forEach(function (r) { h += "<tr><td>" + r.date + "</td><td>" + (r.rsvp == null ? "—" : r.rsvp) + "</td><td>" + r.came + '</td><td><span class="bar" style="--w:' + Math.min(100, Math.round((r.show || 0) * 100)) + '%"></span>' + pct(r.show) + "</td><td>" + r.fresh + "</td><td>" + r.back + "</td></tr>"; });
  h += "</tbody></table></div>";
  h += '<h4>留存曲线（连续缺席 ' + a.lapseN + ' 场算流失；最近来过的人按删失处理）</h4><div class="km">' + kmSvg(a.km, a.sessions) + "</div>";
  var kmTxt = a.km.slice(1).map(function (q) { return "第 " + q.t + " 场：" + pct(q.s); }).join("；");
  h += '<p class="kmtxt">' + (kmTxt || "还没有人达到流失条件。") + "</p>";
  h += "<h4>常客</h4><p>" + (a.regulars.length ? a.regulars.map(function (r) { return '<span class="chip">' + esc(r.id) + " · " + r.times + " 次</span>"; }).join(" ") : "暂无") + "</p>";
  var fresh = p.sessions[p.sessions.length - 1].ids.filter(function (id) { return a.perPerson.some(function (q) { return q.id === id && q.first === lastRow.date; }); });
  h += "<h4>最近一场的新人（核对代号是否写错）</h4><p>" + (fresh.length ? fresh.map(function (x) { return '<span class="chip new">' + esc(x) + "</span>"; }).join(" ") : "无") + "</p>";
  $("#out").innerHTML = h;
}
function tile(v, k, s) { return '<div class="tile"><b>' + v + "</b><span>" + k + "</span>" + (s ? "<small>" + s + "</small>" : "") + "</div>"; }
// 排期
var days = $("#s-days"), mday = $("#s-mday");
WD.forEach(function (w, i) { var id = "wd" + i; days.insertAdjacentHTML("beforeend", '<label for="' + id + '"><input type="checkbox" id="' + id + '" value="' + i + '"' + (i === 6 ? " checked" : "") + ">周" + w + "</label>"); mday.insertAdjacentHTML("beforeend", '<option value="' + i + '"' + (i === 6 ? " selected" : "") + ">周" + w + "</option>"); });
var today = new Date(); $("#s-start").value = today.getFullYear() + "-" + String(today.getMonth() + 1).padStart(2, "0") + "-" + String(today.getDate()).padStart(2, "0");
var NAMES = { walk: "周末城市散步", board: "周四桌游夜", book: "月度读书会", sketch: "每月写生", social: "兴趣交友小局" };
$("#s-act").addEventListener("change", function () { $("#s-name").value = NAMES[this.value]; });
$("#s-type").addEventListener("change", function () { var m = this.value === "monthly"; $("#s-nth-row").hidden = !m; days.hidden = m; });
$("#b-plan").addEventListener("click", function () {
  var t = $("#s-type").value, rule = { type: t };
  if (t === "monthly") { rule.nth = +$("#s-nth").value; rule.day = +mday.value; }
  else rule.days = [].slice.call(days.querySelectorAll("input:checked")).map(function (x) { return +x.value; });
  var dates = C.schedule(rule, $("#s-start").value, +$("#s-count").value);
  var o = $("#plan-out");
  if (!dates.length) { o.innerHTML = '<p class="warn">没有排出日期：每周/隔周至少勾一天，开始日期要填。</p>'; $("#b-json").disabled = $("#b-ics").disabled = true; return; }
  var info = { name: $("#s-name").value, time: $("#s-time").value, endTime: $("#s-end").value, price: +$("#s-price").value };
  var walk = $("#s-act").value === "walk";
  plan = { dates: dates, info: info, walk: walk };
  var h = '<ol class="dates">' + dates.map(function (d) { var x = new Date(d + "T00:00:00Z"), w = x.getUTCDay(); return '<li class="dt' + (w === 0 ? " sun" : w === 6 ? " sat" : "") + '"><span class="m">' + (x.getUTCMonth() + 1) + '月</span><b>' + x.getUTCDate() + '</b><span class="w">周' + WD[w] + "</span></li>"; }).join("") + "</ol>";
  h += '<p class="note">' + (walk ? "导出为 OpenActive ScheduledSession（活动表概念 Walking），已用官方校验器验证过格式。" : "OpenActive 活动表只收身体活动，这一类导出为 schema.org EventSeries。") + " 地址、主理人等字段是待填占位。</p>";
  o.innerHTML = h; $("#b-json").disabled = $("#b-ics").disabled = false;
});
$("#b-json").addEventListener("click", function () { if (!plan) return; var j = plan.walk ? C.toOpenActive(plan.info, plan.dates) : C.toSchemaEvent(plan.info, plan.dates); dl(plan.walk ? "openactive-sessions.json" : "schema-event-series.json", JSON.stringify(j, null, 2), "application/json"); });
$("#b-ics").addEventListener("click", function () {
  if (!plan) return;
  var z = function (d, t) { return d.replace(/-/g, "") + "T" + t.replace(":", "") + "00"; };
  var L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//chat-15//fucan//ZH", "CALSCALE:GREGORIAN"];
  plan.dates.forEach(function (d) { L.push("BEGIN:VEVENT", "UID:" + d + "-" + encodeURIComponent(plan.info.name).slice(0, 40) + "@chat-15", "DTSTAMP:" + z(d, "00:00") + "Z", "DTSTART;TZID=Asia/Shanghai:" + z(d, plan.info.time), "DTEND;TZID=Asia/Shanghai:" + z(d, plan.info.endTime), "SUMMARY:" + plan.info.name, "END:VEVENT"); });
  L.push("END:VCALENDAR"); dl("sessions.ics", L.join("\r\n") + "\r\n", "text/calendar");
});
// 需求库
var lib = window.DEMAND || [], fc = $("#f-cat"), fv = $("#f-ver"), fq = $("#f-q");
if (fc) {
  Array.from(new Set(lib.map(function (r) { return r.cat; }))).forEach(function (c) { fc.insertAdjacentHTML("beforeend", "<option>" + esc(c) + "</option>"); });
  var draw = function () {
    var q = fq.value.trim(), rows = lib.filter(function (r) { return (!fc.value || r.cat === fc.value) && (!fv.value || r.ver === fv.value) && (!q || (r.text + r.dim + r.region).indexOf(q) >= 0); });
    $("#lib-n").textContent = rows.length + " / " + lib.length + " 条";
    $("#lib-body").innerHTML = rows.map(function (r) { return "<tr><td>" + esc(r.cat) + "</td><td>" + esc(r.dim) + "</td><td>" + esc(r.text) + (r.url ? ' <a href="' + esc(r.url) + '" rel="noopener">出处</a>' : "") + "</td><td>" + esc(r.region) + '</td><td><span class="vb ' + (r.ver === "原文核对" ? "ok" : r.ver === "名称不符" ? "bad" : "un") + '">' + esc(r.ver) + "</span></td></tr>"; }).join("");
  };
  [fc, fv].forEach(function (e) { e.addEventListener("change", draw); }); fq.addEventListener("input", draw); draw();
}
if (log.value.trim()) run();
})();
