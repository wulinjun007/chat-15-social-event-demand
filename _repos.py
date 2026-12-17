# -*- coding: utf-8 -*-
# (仓库, 适配40, 协同30, 追踪恢复20, 维护许可10, 状态, 可借的机制, 说明)
REPOS = [
 ("CamDavidsonPilon/lifelines", 34, 24, 18, 8, "实测通过", "Kaplan–Meier 留存曲线，带删失（最近才来的人不算流失）", "t3：同一组时长/事件，复参簿的 KM 与 KaplanMeierFitter 在 N=2/3/4 三种口径下逐点一致（最大差 0）"),
 ("dateutil/dateutil", 30, 24, 16, 9, "实测通过", "RFC 5545 RRULE：每周几、隔周、每月第 n 个周几", "t3：7 条排期规则（含「每月第五个周六」这种有的月没有的情况）与 rrule 输出 7/7 一致"),
 ("openactive/data-model-validator", 32, 24, 14, 8, "实测通过", "OpenActive 场次数据校验：必填字段、活动表概念", "t3：首次导出每条 7 项 failure（缺 url、organizer @id、地址字段、活动不在活动表）；改为城市散步用 Walking 概念并补字段后 0 failure、21 条推荐字段提醒"),
 ("openactive/modelling-opportunity-data", 30, 22, 14, 7, "源码或文档可见", "SessionSeries（系列）与 ScheduledSession（场次）分层，remainingAttendeeCapacity 记余位", "W3C 软件与文档许可；活动表 768 个概念全是身体活动，桌游、读书会、写生不在表里"),
 ("pymc-labs/pymc-marketing", 28, 20, 14, 10, "源码或文档可见", "BG/NBD 等「还活着的概率」模型", "需要较长历史；10 场以内样本用不上"),
 ("schemaorg/schemaorg", 26, 22, 12, 10, "源码或文档可见", "Event / EventSeries / eventStatus / eventAttendanceMode", "非身体活动类的导出用它"),
 ("CamDavidsonPilon/lifetimes", 30, 20, 14, 3, "源码或文档可见", "BG/NBD、Pareto/NBD 复购模型", "仓库已归档（最后提交 2024-06），作者建议转用 pymc-marketing"),
 ("PyCalendar/icalendar", 22, 22, 12, 9, "源码或文档可见", "读写 .ics，带 RRULE", "可以把排期导成日历订阅"),
 ("jkbrzt/rrule", 26, 22, 12, 4, "源码或文档可见", "rrule.js：浏览器端 RRULE", "GitHub 未识别许可证、根目录没读到 LICENSE 文件，许可待核验；本站自写排期，不引用"),
 ("pretix/pretix", 22, 22, 14, 7, "源码或文档可见", "签到（check-in）列表与到场记录分离", "AGPL-3.0 附加条款；只借思路"),
 ("indico/indico", 20, 20, 14, 10, "源码或文档可见", "报名表单 + 到场核对", "偏会议，结构较重"),
 ("PyCalendar/icalendar", 0, 0, 0, 0, "", "", ""),
 ("lowercasename/gathio", 22, 18, 10, 8, "源码或文档可见", "不用注册就能建活动、收报名", "GPL-3.0；适合小团体自托管"),
 ("HiEventsDev/Hi.Events", 20, 20, 12, 4, "待核验", "票务 + 签到", "GitHub 未识别许可证、根目录没读到 LICENSE 文件，许可待核验"),
 ("decidim/decidim", 16, 18, 12, 8, "源码或文档可见", "社区会议组件：报名、名额、会后纪要", "AGPL-3.0；偏公共参与"),
 ("openSUSE/osem", 16, 16, 10, 9, "源码或文档可见", "会议报名与日程", "MIT；偏学术会议"),
 ("pretalx/pretalx", 14, 14, 10, 8, "源码或文档可见", "征稿与日程", "AGPL-3.0 附加条款；和兴趣活动关系弱"),
 ("fossasia/open-event-server", 16, 16, 10, 3, "源码或文档可见", "活动、票种、签到 API", "仓库已归档（最后提交 2024-03）"),
]
REPOS = [r for r in REPOS if r[1]]
PORT = ("CamDavidsonPilon/lifelines 的「删失」", "最近一两场才第一次来的人，还没机会缺席 N 场，不能算流失，也不能算留下。lifelines 把这些人记为删失，只在他们还在观察期内时计入分母。复参簿照这个规则算留存曲线，所以新人多的活动不会被误判成「留不住人」。")
EXCLUDED = [
 ("framasoft/mobilizon", "主仓库在 framagit；GitHub 连接器返回无访问权限，未纳入"),
 ("Meetup / Eventbrite 官方 API 客户端", "需要账号和 token，本站不登录，未纳入"),
]
