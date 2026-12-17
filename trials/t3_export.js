// 导出 KM 输入与排期样本给 Python 对照；node t3_export.js > t3_input.json
const fs = require("fs"), C = require("../lib/core.js");
const p = C.parseLog(fs.readFileSync(__dirname + "/../data/demo-log.txt", "utf8"));
const out = { lapseN: [2, 3, 4].map(n => { const a = C.analyze(p.sessions, { lapseN: n }); return { n, durations: a.durations, events: a.events, km: a.km }; }) };
const rules = [
  { name: "每周四", rule: { type: "weekly", days: [4] }, start: "2026-12-17", count: 8, rr: { freq: "WEEKLY", byweekday: [3] } },
  { name: "每周二、四", rule: { type: "weekly", days: [2, 4] }, start: "2026-12-17", count: 10, rr: { freq: "WEEKLY", byweekday: [1, 3] } },
  { name: "隔周六", rule: { type: "biweekly", days: [6] }, start: "2026-12-17", count: 8, rr: { freq: "WEEKLY", interval: 2, byweekday: [5] } },
  { name: "每月第三个周六", rule: { type: "monthly", nth: 3, day: 6 }, start: "2026-12-01", count: 12, rr: { freq: "MONTHLY", byweekday: [5], nth: 3 } },
  { name: "每月第一个周日", rule: { type: "monthly", nth: 1, day: 0 }, start: "2026-12-17", count: 12, rr: { freq: "MONTHLY", byweekday: [6], nth: 1 } },
  { name: "每月最后一个周五", rule: { type: "monthly", nth: -1, day: 5 }, start: "2026-12-01", count: 12, rr: { freq: "MONTHLY", byweekday: [4], nth: -1 } },
  { name: "每月第五个周六（有的月没有）", rule: { type: "monthly", nth: 5, day: 6 }, start: "2026-12-01", count: 6, rr: { freq: "MONTHLY", byweekday: [5], nth: 5 } }
];
out.schedule = rules.map(r => ({ name: r.name, start: r.start, count: r.count, rr: r.rr, site: C.schedule(r.rule, r.start, r.count) }));
console.log(JSON.stringify(out));
