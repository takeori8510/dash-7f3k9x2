#!/usr/bin/env python3
"""Render the standalone dashboard page (GitHub Pages mirror of dashboard D)."""
import json, html, pathlib

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))

def esc(s):
    return html.escape(str(s), quote=True)

def event_rows(events):
    if not events:
        return '<div class="empty">予定なし</div>'
    out = []
    for e in events:
        detail = esc(e.get("detail", ""))
        detail_html = f'<div class="evdetail" hidden>{detail}</div>' if detail else ""
        out.append(
            f'<div class="evwrap"><div class="ev" onclick="toggleDetail(this)"><span class="day">{esc(e["label"])}</span>'
            f'<span class="time">{esc(e["time"])}</span>'
            f'<span class="ttl">{esc(e["title"])}</span>'
            f'<span class="cat cat-{esc(e["cat"])}">{esc(e["cat"])}</span></div>{detail_html}</div>'
        )
    return "\n".join(out)

def deadline_rows(items):
    out = []
    for d in items:
        note = f'<div class="note">{esc(d["note"])}</div>' if d.get("note") else ""
        out.append(f'<div class="dl"><span class="due">{esc(d["due"])}</span><div><div class="ttl2">{esc(d["title"])}</div>{note}</div></div>')
    return "\n".join(out)

def decision_rows(items):
    out = [f'<div class="dc">{esc(t)}</div>' for t in items[:4]]
    if len(items) > 4:
        out.append(f'<div class="note">ほか {len(items) - 4} 件あります</div>')
    return "\n".join(out)

def metric_tiles(items):
    return "\n".join(
        f'<div class="tile"><div class="mlabel">{esc(m["label"])}</div><div class="mvalue">{esc(m["value"])}</div></div>'
        for m in items
    )

def metric_rows(items):
    return "\n".join(
        f'<div class="mrow"><span>{esc(m["label"])}</span><b>{esc(m["value"])}</b><span class="asof">{esc(m["asOf"])}時点</span></div>'
        for m in items
    )

maru = "\n".join(f'<div class="mp">{esc(t)}</div>' for t in data["maruPosts"][:2])

events_json = json.dumps(data.get("allEvents", []), ensure_ascii=False).replace("</", "<\\/")

SHUTTLE = """<svg width="34" height="34" viewBox="0 0 48 48" aria-hidden="true"><g fill="#ffffff"><path d="M24 4 L30 20 L18 20 Z"/><path d="M14 6 L21 20 L15 21 Z"/><path d="M34 6 L27 20 L33 21 Z"/><path d="M8 12 L19 21 L14 24 Z"/><path d="M40 12 L29 21 L34 24 Z"/></g><rect x="17" y="22" width="14" height="7" rx="3" fill="#e2574c"/></svg>"""

page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>ダッシュボード</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html,body {{ height:100%; }}
  body {{
    font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;
    color:#12352a;
    min-height:100vh;
    padding:12px 16px 14px;
    background:
      linear-gradient(rgba(255,255,255,.05), rgba(255,255,255,.05)),
      repeating-linear-gradient(0deg, transparent 0 118px, rgba(255,255,255,.10) 118px 120px),
      repeating-linear-gradient(90deg, transparent 0 118px, rgba(255,255,255,.10) 118px 120px),
      linear-gradient(135deg,#0d5c3a 0%,#083d27 60%,#062e1e 100%);
  }}
  header {{ display:flex; align-items:center; gap:14px; padding:0 2px 10px; color:#fff; }}
  #clock {{ font-size:46px; font-weight:800; letter-spacing:1px; line-height:1; text-shadow:0 2px 8px rgba(0,0,0,.35); }}
  #date {{ font-size:18px; font-weight:600; opacity:.92; }}
  .brand {{ display:flex; align-items:center; gap:8px; margin-left:10px; font-weight:700; font-size:15px; opacity:.95; }}
  .updated {{ margin-left:auto; font-size:12px; opacity:.65; color:#fff; }}
  .tiles {{ display:grid; grid-template-columns:repeat(6,1fr); gap:9px; margin-bottom:11px; }}
  .tile {{ background:linear-gradient(180deg,#ffffff,#eef7f1); border-radius:12px; padding:9px 11px 8px; box-shadow:0 3px 10px rgba(0,0,0,.28); border-top:4px solid #f2b33d; }}
  .tile:nth-child(2) {{ border-top-color:#e2574c; }}
  .tile:nth-child(3) {{ border-top-color:#2e9e63; }}
  .tile:nth-child(4) {{ border-top-color:#3d7bf2; }}
  .tile:nth-child(5) {{ border-top-color:#8a5fd0; }}
  .tile:nth-child(6) {{ border-top-color:#e2713d; }}
  .mlabel {{ font-size:11px; color:#5a7267; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .mvalue {{ font-size:22px; font-weight:800; color:#0d3b29; }}
  .grid {{ display:grid; grid-template-columns:1.25fr 1fr 1fr; gap:11px; }}
  .panel {{ background:linear-gradient(180deg,#fdfefb,#f1f7f2); border-radius:14px; padding:12px 14px; box-shadow:0 4px 14px rgba(0,0,0,.30); }}
  .panel h2 {{ font-size:15px; font-weight:800; color:#0d5c3a; margin-bottom:7px; display:flex; align-items:center; gap:7px; }}
  .panel h2::before {{ content:""; width:9px; height:9px; border-radius:50%; background:#f2b33d; box-shadow:0 0 0 3px #fbeecd; }}
  .ev {{ display:flex; gap:8px; align-items:baseline; padding:5px 0; border-bottom:1px dashed #cfe3d6; font-size:14px; }}
  .ev:last-child {{ border-bottom:none; }}
  .day {{ font-weight:800; white-space:nowrap; color:#0d3b29; }}
  .time {{ color:#5a7267; white-space:nowrap; font-size:13px; }}
  .ttl {{ flex:1; font-weight:600; }}
  .cat {{ font-size:11px; font-weight:700; padding:2px 8px; border-radius:9px; background:#dcefe2; color:#0d5c3a; white-space:nowrap; }}
  .cat-大会 {{ background:#fdeec3; color:#8a6d1a; }}
  .cat-練習 {{ background:#d7e9fb; color:#1a4f8a; }}
  .cat-仕事 {{ background:#e9defc; color:#4b2e83; }}
  .dl {{ display:flex; gap:10px; padding:6px 0; border-bottom:1px dashed #cfe3d6; font-size:14px; align-items:flex-start; }}
  .dl:last-child {{ border-bottom:none; }}
  .due {{ font-weight:800; color:#fff; background:#d64541; border-radius:8px; padding:2px 8px; white-space:nowrap; font-size:13px; margin-top:1px; }}
  .ttl2 {{ font-weight:600; }}
  .note {{ font-size:12px; color:#7a8d83; margin-top:2px; }}
  .dc {{ font-size:13px; padding:4px 0 4px 14px; position:relative; line-height:1.45; }}
  .dc::before {{ content:""; position:absolute; left:0; top:10px; width:7px; height:7px; border-radius:50%; background:#e2574c; }}
  .mp {{ font-size:13px; padding:6px 0; border-bottom:1px dashed #cfe3d6; line-height:1.55; }}
  .mp:last-child {{ border-bottom:none; }}
  .empty {{ font-size:13px; color:#7a8d83; padding:4px 0; }}
  .mrow {{ display:flex; gap:10px; font-size:13px; padding:4px 0; border-bottom:1px dashed #d8e8dc; align-items:baseline; }}
  .mrow b {{ margin-left:auto; font-size:14px; }}
  .asof {{ color:#93a89c; font-size:11px; }}
  details {{ margin-top:10px; }}
  summary {{ cursor:pointer; font-size:13px; font-weight:700; color:#0d5c3a; }}
  .ev {{ cursor:pointer; }}
  .evdetail {{ font-size:12px; color:#5a7267; padding:2px 0 6px 4px; }}
  .calwrap {{ margin-top:11px; }}
  .calhead {{ display:flex; align-items:center; gap:10px; margin-bottom:8px; color:#fff; }}
  .calhead .ctitle {{ font-size:17px; font-weight:800; }}
  .calbtn {{ background:rgba(255,255,255,.15); color:#fff; border:1px solid rgba(255,255,255,.4); border-radius:8px; padding:4px 12px; font-size:14px; cursor:pointer; }}
  table.cal {{ width:100%; border-collapse:separate; border-spacing:3px; }}
  table.cal th {{ color:#cfe8d8; font-size:12px; font-weight:600; padding:2px 0; }}
  td.cell {{ background:rgba(255,255,255,.94); border-radius:8px; vertical-align:top; height:74px; width:14.28%; padding:4px 5px; cursor:pointer; }}
  td.cell.off {{ background:rgba(255,255,255,.35); cursor:default; }}
  td.cell.today {{ outline:3px solid #f2b33d; }}
  td.cell.sel {{ outline:3px solid #3d7bf2; }}
  .dnum {{ font-size:13px; font-weight:800; color:#0d3b29; }}
  .cev {{ font-size:10px; line-height:1.35; background:#dcefe2; color:#0d5c3a; border-radius:4px; padding:0 3px; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .cev-大会 {{ background:#fdeec3; color:#8a6d1a; }}
  .cev-練習 {{ background:#d7e9fb; color:#1a4f8a; }}
  .cev-仕事 {{ background:#e9defc; color:#4b2e83; }}
  .cmore {{ font-size:10px; color:#7a8d83; margin-top:1px; }}
  #daylist {{ margin-top:9px; }}
  #daylist .panel {{ padding:10px 14px; }}
  @media (max-width:760px) {{
    .tiles {{ grid-template-columns:repeat(3,1fr); }}
    .grid {{ grid-template-columns:1fr; }}
    #clock {{ font-size:36px; }}
  }}
</style>
</head>
<body>
<header>
  <div id="clock">--:--</div>
  <div>
    <div id="date"></div>
  </div>
  <div class="brand">{SHUTTLE}<span>バドミントン・ダッシュボード</span></div>
  <div class="updated">データ更新: {esc(data["generatedAt"])}</div>
</header>
<div class="tiles">
{metric_tiles(data["metricsTop"])}
</div>
<div class="grid">
  <div class="panel">
    <h2>今日・明日の予定</h2>
    {event_rows(data["todayEvents"])}
    <h2 style="margin-top:14px;">これからの予定</h2>
    {event_rows(data["upcomingEvents"])}
  </div>
  <div class="panel">
    <h2>期限</h2>
    {deadline_rows(data["deadlines"])}
    <h2 style="margin-top:14px;">判断待ち</h2>
    {decision_rows(data["decisions"])}
  </div>
  <div class="panel">
    <h2>マルから</h2>
    {maru}
    <details><summary>すべての数字（{len(data["metricsAll"])}件）</summary>
    {metric_rows(data["metricsAll"])}
    </details>
  </div>
</div>
<div class="calwrap">
  <div class="calhead">
    <button class="calbtn" id="prevM">◀ 前の月</button>
    <div class="ctitle" id="calTitle"></div>
    <button class="calbtn" id="nextM">次の月 ▶</button>
  </div>
  <table class="cal"><thead><tr><th>日</th><th>月</th><th>火</th><th>水</th><th>木</th><th>金</th><th>土</th></tr></thead><tbody id="calBody"></tbody></table>
  <div id="daylist"></div>
</div>
<script>
  var EVENTS = {events_json};
  function toggleDetail(el) {{
    var d = el.parentElement.querySelector(".evdetail");
    if (d) d.hidden = !d.hidden;
  }}
  function tick() {{
    var n = new Date();
    var p = function(x) {{ return String(x).padStart(2, "0"); }};
    document.getElementById("clock").textContent = p(n.getHours()) + ":" + p(n.getMinutes());
    var w = ["日","月","火","水","木","金","土"][n.getDay()];
    document.getElementById("date").textContent = (n.getMonth()+1) + "月" + n.getDate() + "日（" + w + "）";
  }}
  tick(); setInterval(tick, 10000);
  setTimeout(function() {{ location.reload(); }}, 60000);

  var viewY = new Date().getFullYear(), viewM = new Date().getMonth();
  var selDay = null;
  function pad(x) {{ return String(x).padStart(2, "0"); }}
  function escHtml(s) {{ return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;"); }}
  function eventsOn(dayStr) {{ return EVENTS.filter(function(e) {{ return e.day === dayStr; }}); }}
  function renderCal() {{
    document.getElementById("calTitle").textContent = viewY + "年" + (viewM + 1) + "月";
    var first = new Date(viewY, viewM, 1);
    var startDow = first.getDay();
    var lastDate = new Date(viewY, viewM + 1, 0).getDate();
    var todayStr = (function() {{ var n = new Date(); return n.getFullYear() + "-" + pad(n.getMonth() + 1) + "-" + pad(n.getDate()); }})();
    var html = "", day = 1;
    for (var r = 0; r < 6; r++) {{
      html += "<tr>";
      for (var c = 0; c < 7; c++) {{
        var idx = r * 7 + c;
        if (idx < startDow || day > lastDate) {{ html += '<td class="cell off"></td>'; continue; }}
        var ds = viewY + "-" + pad(viewM + 1) + "-" + pad(day);
        var evs = eventsOn(ds);
        var cls = "cell" + (ds === todayStr ? " today" : "") + (ds === selDay ? " sel" : "");
        html += '<td class="' + cls + '" data-day="' + ds + '"><div class="dnum">' + day + "</div>";
        evs.slice(0, 3).forEach(function(e) {{
          var t = e.time && e.time !== "終日" ? e.time + " " : "";
          html += '<div class="cev cev-' + e.cat + '">' + escHtml(t + e.title) + "</div>";
        }});
        if (evs.length > 3) html += '<div class="cmore">ほか ' + (evs.length - 3) + " 件</div>";
        html += "</td>";
        day++;
      }}
      html += "</tr>";
      if (day > lastDate) break;
    }}
    document.getElementById("calBody").innerHTML = html;
    Array.prototype.forEach.call(document.querySelectorAll("td.cell[data-day]"), function(td) {{
      td.addEventListener("click", function() {{ selectDay(td.getAttribute("data-day")); }});
    }});
  }}
  function selectDay(ds) {{
    selDay = ds;
    renderCal();
    var evs = eventsOn(ds);
    var parts = ds.split("-");
    var head = Number(parts[1]) + "月" + Number(parts[2]) + "日の予定";
    var body;
    if (!evs.length) body = '<div class="empty">予定なし</div>';
    else body = evs.map(function(e) {{
      var loc = e.location ? " ・ " + escHtml(e.location) : "";
      return '<div class="ev"><span class="time">' + escHtml(e.time) + '</span><span class="ttl">' + escHtml(e.title) + loc + '</span><span class="cat cat-' + e.cat + '">' + e.cat + "</span></div>";
    }}).join("");
    document.getElementById("daylist").innerHTML = '<div class="panel"><h2>' + head + "</h2>" + body + "</div>";
    document.getElementById("daylist").scrollIntoView({{ behavior: "smooth", block: "nearest" }});
  }}
  document.getElementById("prevM").addEventListener("click", function() {{ viewM--; if (viewM < 0) {{ viewM = 11; viewY--; }} renderCal(); }});
  document.getElementById("nextM").addEventListener("click", function() {{ viewM++; if (viewM > 11) {{ viewM = 0; viewY++; }} renderCal(); }});
  renderCal();
</script>
</body>
</html>
"""
(HERE / "index.html").write_text(page, encoding="utf-8")
print("wrote index.html", len(page))
