"""يبني موقع أمواج الرياضية من بيانات football-data.org"""
import json, os, time, urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

LEAGUES = {"PL": "الدوري الإنجليزي", "PD": "الدوري الإسباني", "SA": "الدوري الإيطالي",
           "BL1": "الدوري الألماني", "FL1": "الدوري الفرنسي", "CL": "دوري أبطال أوروبا"}

# أضف أي فريق ناقص: "جزء من اسمه بالإنجليزي": "الاسم بالعربي"
TEAMS = {"Real Madrid": "ريال مدريد", "Barcelona": "برشلونة", "Atlético de Madrid": "أتلتيكو مدريد",
         "Arsenal": "أرسنال", "Liverpool": "ليفربول", "Manchester City": "مانشستر سيتي",
         "Manchester United": "مانشستر يونايتد", "Chelsea": "تشيلسي", "Tottenham": "توتنهام",
         "Juventus": "يوفنتوس", "Internazionale": "إنتر ميلان", "AC Milan": "ميلان", "Napoli": "نابولي",
         "AS Roma": "روما", "Bayern": "بايرن ميونخ", "Dortmund": "بوروسيا دورتموند",
         "Leverkusen": "باير ليفركوزن", "Paris Saint-Germain": "باريس سان جيرمان",
         "Marseille": "مارسيليا", "Lyonnais": "ليون", "Monaco": "موناكو"}

def name(team):
    full = team.get("name") or "غير محدد"
    return next((ar for en, ar in TEAMS.items() if en in full), full)

def get(path):
    req = urllib.request.Request("https://api.football-data.org/v4/" + path,
                                 headers={"X-Auth-Token": os.environ["FOOTBALL_API_KEY"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    time.sleep(7)  # حد الخطة المجانية: 10 طلبات بالدقيقة
    return data

def report(m, league):
    home, away = name(m["homeTeam"]), name(m["awayTeam"])
    score = m["score"]
    h, a = score["fullTime"]["home"], score["fullTime"]["away"]
    if score.get("duration") == "PENALTY_SHOOTOUT":
        ph, pa = score["penalties"]["home"], score["penalties"]["away"]
        h, a = h - ph, a - pa
        winner = home if ph > pa else away
        title = f"{winner} يحسم مواجهة {home} و{away} بركلات الترجيح"
        body = f"انتهت المباراة {h}-{a}، ثم {ph}-{pa} بركلات الترجيح"
    elif h == a:
        title = f"تعادل {home} و{away} بنتيجة {h}-{a}"
        body = "تقاسم الفريقان نتيجة المباراة"
    else:
        win, lose = (home, away) if h > a else (away, home)
        verb = "يكتسح" if abs(h - a) >= 3 else "يفوز على"
        title = f"{win} {verb} {lose}"
        body = f"انتهت مباراة {home} و{away} بنتيجة {max(h, a)}-{min(h, a)} لصالح {win}"
    return title, f"{body}، ضمن منافسات {league} بتاريخ {m['utcDate'][:10]}."

def table(code):
    rows = ""
    for group in get(f"competitions/{code}/standings")["standings"]:
        if group["type"] != "TOTAL":
            continue
        for t in group["table"]:
            rows += (f"<tr><td>{t['position']}</td><td>{escape(name(t['team']))}</td>"
                     f"<td>{t['playedGames']}</td><td>{t['goalDifference']}</td><td><b>{t['points']}</b></td></tr>")
    if not rows:
        return ""
    return ("<h3>جدول الترتيب</h3><div class='scroll'><table>"
            "<tr><th>#</th><th>الفريق</th><th>لعب</th><th>الفارق</th><th>النقاط</th></tr>"
            f"{rows}</table></div>")

LOGO = "data:image/jpeg;base64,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"

CSS = """
:root{--navy:#151462;--mid:#094B95;--blue:#0383CC;--orange:#F6821F;--bg:#f3f7fc;--card:#fff;--ink:#151462;--mute:#56597a;--line:#d8e2f0}
*{box-sizing:border-box}
body{margin:0;font-family:Tajawal,Tahoma,sans-serif;font-size:1.1rem;line-height:1.7;background:var(--bg);color:var(--ink)}
.wrap{max-width:62rem;margin:auto;padding:0 1rem}
header{background:linear-gradient(var(--navy),var(--mid) 55%,var(--blue));color:#fff;padding-top:1rem;border-top:8px solid var(--orange)}
.brand{display:flex;align-items:center;gap:1rem}.brand img{width:clamp(5rem,22vw,8rem);border-radius:1rem}
header h1{margin:0;font-size:clamp(2.2rem,8vw,3.6rem);font-weight:900}
header a{color:#fff;text-decoration:none} header p{margin:0 0 .8rem;opacity:.85}
header svg{display:block;width:100%;height:2.5rem}
nav{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--line);z-index:2}
nav .wrap{display:flex;gap:.4rem;overflow-x:auto;padding-block:.6rem}
nav a{white-space:nowrap;text-decoration:none;color:var(--ink);padding:.25rem .9rem;border-radius:2rem;font-weight:700;font-size:.95rem}
nav a.on{background:var(--orange)}
main{padding-block:1.2rem 2rem} h2{font-size:1.7rem;margin:.3rem 0 1rem}
.grid{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fill,minmax(17rem,1fr))}
.card{display:flex;flex-direction:column;background:var(--card);border-radius:.8rem;padding:1rem;color:var(--ink);text-decoration:none;border-top:5px solid var(--blue)}
.card:hover{box-shadow:0 4px 14px #15146226;border-top-color:var(--orange)}
.card small{color:var(--mute)} .card b{font-size:1.15rem;line-height:1.5}
.card span{align-self:flex-start;background:var(--orange);font-weight:700;font-size:.9rem;border-radius:2rem;padding:.1rem .9rem;margin-top:.7rem}
.article{background:var(--card);border-radius:.8rem;padding:1.3rem;max-width:44rem}
.scroll{overflow-x:auto;background:var(--card);border-radius:.8rem}
table{width:100%;border-collapse:collapse;font-size:.95rem}
td,th{padding:.45rem .6rem;border-bottom:1px solid var(--line);text-align:start;white-space:nowrap}
th{background:var(--navy);color:#fff}
.article a{color:var(--mid);font-weight:700}
a:focus-visible{outline:3px solid var(--orange)}
footer{color:var(--mute);font-size:.85rem;padding-block:1rem}
"""

JS = """
function show(){
  var id=location.hash.slice(1)||'home', el=document.getElementById(id);
  if(!el||el.tagName!=='SECTION'){id='home';el=document.getElementById(id)}
  document.querySelectorAll('section').forEach(function(s){s.hidden=s!==el});
  var key=el.dataset.league||id;
  document.querySelectorAll('nav a').forEach(function(a){a.className=a.hash==='#'+key?'on':''});
  scrollTo(0,0);
}
addEventListener('hashchange',show);show();
"""

def main():
    now = datetime.now(timezone.utc)
    start, end = (now - timedelta(days=4)).date(), (now + timedelta(days=1)).date()
    nav = "<a href='#home'>الرئيسية</a>"
    latest, pages, articles = [], "", ""
    for code, league in LEAGUES.items():
        matches = get(f"competitions/{code}/matches?dateFrom={start}&dateTo={end}")["matches"]
        cards = ""
        for m in (m for m in matches if m["status"] == "FINISHED"):
            title, body = (escape(x) for x in report(m, league))
            key, date = f"m{m['id']}", m["utcDate"][:10]
            card = (f"<a class='card' href='#{key}'><small>{league} | {date}</small>"
                    f"<b>{title}</b><span>اقرأ الخبر</span></a>")
            cards += card
            latest.append((m["utcDate"], card))
            articles += (f"<section id='{key}' data-league='{code}'><div class='article'><h2>{title}</h2>"
                         f"<p>{body}</p><a href='#{code}'>المزيد من {league}</a></div></section>")
        nav += f"<a href='#{code}'>{league}</a>"
        empty = "<p>لا توجد نتائج جديدة حالياً.</p>"
        pages += (f"<section id='{code}'><h2>{league}</h2><div class='grid'>{cards}</div>"
                  f"{'' if cards else empty}{table(code)}</section>")
    top = "".join(c for _, c in sorted(latest, reverse=True)[:12])
    home = (f"<section id='home'><h2>آخر الأخبار</h2><div class='grid'>{top}</div>"
            f"{'' if top else '<p>لا توجد نتائج جديدة حالياً.</p>'}</section>")
    wave = ("<svg viewBox='0 0 1200 40' preserveAspectRatio='none' aria-hidden='true'>"
            "<path fill='#f3f7fc' d='M0 20Q150 0 300 20T600 20T900 20T1200 20V40H0Z'/></svg>")
    page = ("<!doctype html><html lang='ar' dir='rtl'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>أمواج الرياضية</title><link rel='icon' href='{LOGO}'>"
            "<link href='https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700;900&display=swap' rel='stylesheet'>"
            f"<style>{CSS}</style></head><body><header><div class='wrap brand'><a href='#home'><img src='{LOGO}' alt='شعار أمواج الرياضية'></a>"
            f"<div><h1><a href='#home'>أمواج الرياضية</a></h1><p>أخبار ونتائج الدوريات العالمية</p></div></div>{wave}</header>"
            f"<nav><div class='wrap'>{nav}</div></nav><main class='wrap'>{home}{pages}{articles}</main>"
            f"<footer class='wrap'>آخر تحديث: {now:%Y-%m-%d %H:%M} (UTC). البيانات من football-data.org</footer>"
            f"<script>{JS}</script></body></html>")
    os.makedirs("site", exist_ok=True)
    with open("site/index.html", "w", encoding="utf-8") as f:
        f.write(page)

if __name__ == "__main__":
    main()
