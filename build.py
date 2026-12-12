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
                     f"<td>{t['playedGames']}</td><td>{t['goalDifference']}</td><td>{t['points']}</td></tr>")
    if not rows:
        return ""
    return ("<details><summary>جدول الترتيب</summary><div class='scroll'><table>"
            "<tr><th>#</th><th>الفريق</th><th>لعب</th><th>الفارق</th><th>النقاط</th></tr>"
            f"{rows}</table></div></details>")

def main():
    now = datetime.now(timezone.utc)
    start, end = (now - timedelta(days=4)).date(), (now + timedelta(days=1)).date()
    nav, sections = "", ""
    for code, league in LEAGUES.items():
        matches = get(f"competitions/{code}/matches?dateFrom={start}&dateTo={end}")["matches"]
        done = sorted((m for m in matches if m["status"] == "FINISHED"),
                      key=lambda m: m["utcDate"], reverse=True)
        news = "".join(f"<article><h3>{escape(t)}</h3><p>{escape(b)}</p></article>"
                       for t, b in (report(m, league) for m in done))
        nav += f"<a href='#{code}'>{league}</a>"
        sections += (f"<section id='{code}'><h2>{league}</h2>"
                     f"{news or '<p>لا توجد نتائج جديدة حالياً.</p>'}{table(code)}</section>")
    page = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>أمواج الرياضية</title>
<style>
body{{margin:0;font-family:Tahoma,sans-serif;background:#eef6f7;color:#08283a;line-height:1.8}}
header{{background:#05364f;color:#fff;padding:1.5rem 1rem;border-bottom:8px solid #38d6c4}}
header a{{color:#fff;display:inline-block;margin-inline-end:1rem}}
main,footer{{max-width:48rem;margin:auto;padding:1rem}}
article{{background:#fff;border-radius:.7rem;padding:.6rem 1rem;margin-bottom:.7rem}}
h3,article p{{margin:0}}
.scroll{{overflow-x:auto}} table{{width:100%;border-collapse:collapse}}
td,th{{padding:.3rem;border-bottom:1px solid #cfe0e4;text-align:start}}
</style></head><body><header><h1>أمواج الرياضية</h1><nav>{nav}</nav></header>
<main>{sections}</main>
<footer>آخر تحديث: {now:%Y-%m-%d %H:%M} (UTC). البيانات من football-data.org</footer></body></html>"""
    os.makedirs("site", exist_ok=True)
    with open("site/index.html", "w", encoding="utf-8") as f:
        f.write(page)

if __name__ == "__main__":
    main()
