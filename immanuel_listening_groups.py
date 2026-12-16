"""Group every chapter into the Dec 2026 Listening dates.

Injects a small script into index.html that rewrites the Listening
calendar dialog: each date shows its chapter group (with music /
radio-theatre symbols), Play starts the group at its first chapter in
the main player (continuous auto-advance does the rest), and the
Google Calendar / .ics links name the grouped chapters. Dates are
extended past Christmas (26-31 Dec and Epiphany, 6 Jan) so every
chapter, Intro to Closing, appears in exactly one group, in story
order.
"""
import json

# (n, title, symbol)  music, radio theatre, welcome/closing
CHAPTERS = {
    "00": ("Intro", "\u2726"), "01": ("Bereshit", "\U0001f3ad"),
    "02": ("Eden", "\U0001f3ad"), "03": ("Abraham", "\u266b"),
    "04": ("Isaac", "\u266b"), "05": ("Jacob", "\u266b"),
    "06": ("Dedication of the Temple", "\U0001f3ad"),
    "07": ("Hanukkah", "\U0001f3ad"), "08": ("Rome", "\u266b"),
    "09": ("The Silence of Zechariah", "\U0001f3ad"),
    "10": ("Miriam", "\U0001f3ad"), "11": ("Annunciation", "\u266b"),
    "12": ("Magnificat", "\U0001f3ad"),
    "13": ("Voice in the Wilderness", "\U0001f3ad"),
    "14": ("Yosef\u2019s Dream", "\U0001f3ad"),
    "15": ("The Road to Beit Lechem", "\u266b"),
    "16": ("No Room", "\U0001f3ad"),
    "17": ("Immanuel \u2014 The Birth", "\U0001f3ad"),
    "18": ("Glory in the Highest", "\U0001f3ad"),
    "19": ("Shepherds Beneath the Stars", "\u266b"),
    "20": ("The Name of Yeshua", "\U0001f3ad"),
    "21": ("A Light to the Nations", "\u266b"),
    "22": ("The Star of the East", "\u266b"),
    "23": ("Gold, Frankincense and Myrrh", "\u266b"),
    "24": ("Herod\u2019s Fear", "\u266b"),
    "25": ("The Flight into Egypt", "\u266b"),
    "26": ("Rachel Weeps", "\u266b"),
    "27": ("Out of Egypt I Called My Son", "\u266b"),
    "28": ("Nazareth", "\u266b"),
    "29": ("The Word Became Flesh", "\U0001f3ad"),
    "30": ("Maranatha", "\U0001f3ad"),
    "31": ("Shalom \u2014 Peace Upon the Earth", "\U0001f3ad"),
    "32": ("Immanuel \u2014 Grand Finale", "\U0001f3ad"),
    "closing": ("Closing", "\u2726"),
}
# (date label, holiday, calendar stamp, chapter numbers in story order)
GROUPS = [
    ("Fri 4 Dec 2026", "Hanukkah", "20261204",
     ["00", "01", "02", "03", "04", "05", "06", "07"]),
    ("Sun 6 Dec 2026", "Second Sunday of Advent", "20261206",
     ["08", "09", "10"]),
    ("Tue 8 Dec 2026", "Immaculate Conception", "20261208",
     ["11", "12"]),
    ("Sun 13 Dec 2026", "Third Sunday of Advent", "20261213",
     ["13", "14"]),
    ("Sun 20 Dec 2026", "Fourth Sunday of Advent", "20261220",
     ["15", "16"]),
    ("Thu 24 Dec 2026", "Christmas Eve", "20261224",
     ["17", "18", "19"]),
    ("Fri 25 Dec 2026", "Christmas Day", "20261225", ["20", "21"]),
    ("Sat 26 Dec 2026", "St Stephen\u2019s Day", "20261226", ["22", "23"]),
    ("Sun 27 Dec 2026", "First Sunday after Christmas", "20261227",
     ["24", "25"]),
    ("Mon 28 Dec 2026", "Holy Innocents", "20261228", ["26", "27"]),
    ("Tue 29 Dec 2026", "Christmas Week", "20261229", ["28", "29"]),
    ("Thu 31 Dec 2026", "New Year\u2019s Eve", "20261231", ["30", "31"]),
    ("Wed 6 Jan 2027", "Epiphany", "20270106", ["32", "closing"]),
]


def _label(n):
    title, symbol = CHAPTERS[n]
    name = title if n in ("00", "closing") else n + " " + title
    return symbol + " " + name


def listening_groups(html):
    seen = [n for _, _, _, chapters in GROUPS for n in chapters]
    assert sorted(seen) == sorted(CHAPTERS), "every chapter exactly once"
    assert seen == ["00"] + ["%02d" % i for i in range(1, 33)] + ["closing"]
    if "listening-groups-1" in html:
        return html
    groups = []
    for date, holiday, stamp, chapters in GROUPS:
        first, last = chapters[0], chapters[-1]
        range_label = (
            "Chapters " + ("Intro" if first == "00" else first)
            + "\u2013" + ("Closing" if last == "closing" else last))
        groups.append({
            "date": date, "holiday": holiday, "stamp": stamp,
            "first": first, "range": range_label,
            "items": " \u00b7 ".join(_label(n) for n in chapters),
            "plain": ", ".join(
                (CHAPTERS[n][0] if n in ("00", "closing")
                 else "Chapter " + n + " " + CHAPTERS[n][0])
                for n in chapters),
        })
    script = "<script>/* listening-groups-1 */(function(){" + """
const G=%s;
let dialog;function apply(){dialog=[...document.querySelectorAll('dialog')].find(d=>d.textContent.includes('Listening dates'));
if(!dialog||dialog.dataset.grouped)return false;
const esc=s=>s.replace(/([,;\\])/g,'\\$1').replace(/\n/g,'\\n');
function ics(g){
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//IMMANUEL//Listening dates//EN','BEGIN:VEVENT','UID:immanuel-'+g.stamp+'@swordlordgideon.github.io','DTSTAMP:20261201T000000Z','DTSTART:'+g.stamp+'T190000','DTEND:'+g.stamp+'T200000','SUMMARY:'+esc('IMMANUEL listening: '+g.holiday+' ('+g.range+')'),'DESCRIPTION:'+esc('Listen to '+g.range+': '+g.plain+'. Play starts the group in the main player and continues in chapter order: https://swordlordgideon.github.io/immanuel/#chapter-'+g.first),'LOCATION:https://swordlordgideon.github.io/immanuel/','END:VEVENT','END:VCALENDAR'];
 return 'data:text/calendar;charset=utf-8,'+encodeURIComponent(lines.join(String.fromCharCode(13,10)));
}
function google(g){
 const u=new URL('https://calendar.google.com/calendar/render');
 u.searchParams.set('action','TEMPLATE');
 u.searchParams.set('text','IMMANUEL listening: '+g.holiday+' ('+g.range+')');
 u.searchParams.set('dates',g.stamp+'T190000/'+g.stamp+'T200000');
 u.searchParams.set('details','Listen to '+g.range+': '+g.plain+'. Play starts the group in the main player and continues in chapter order: https://swordlordgideon.github.io/immanuel/#chapter-'+g.first);
 u.searchParams.set('location','https://swordlordgideon.github.io/immanuel/');
 return u.href;
}
let cards=[...dialog.querySelectorAll('article,li,section,div')].filter(el=>el.querySelector('a[href*="#chapter-"]')&&/Hanukkah|Advent|Christmas|Immaculate/.test(el.textContent));
cards=cards.filter(el=>!cards.some(other=>other!==el&&el.contains(other)));
if(!cards.length)return false;
const parent=cards[0].parentElement;
for(const g of G){
 let card=cards.find(el=>el.textContent.includes(g.holiday.split(' of ')[0])&&!el.dataset.grouped);
 if(!card){card=cards[cards.length-1].parentElement.cloneNode(true);parent.append(card);const d=[...card.querySelectorAll('*')].find(el=>!el.children.length&&/Dec|Jan/.test(el.textContent));if(d)d.textContent=g.date.replace(/^\w+ /,'').replace(' 2026','').replace(' 2027','');}
 card.dataset.grouped='1';
 const heading=card.querySelector('h2,h3,h4,strong');
 if(heading)heading.textContent=g.date+' \u00b7 '+g.holiday;
 const time=card.querySelector('time');
 if(time){time.textContent=g.date;time.setAttribute('datetime',g.stamp.slice(0,4)+'-'+g.stamp.slice(4,6)+'-'+g.stamp.slice(6));}
 const chapterEls=[...card.querySelectorAll('p,span,div')].filter(el=>/Chapter \d+/.test(el.textContent)&&!el.querySelector('a'));
 const chapterEl=chapterEls.sort((a,b)=>a.textContent.length-b.textContent.length)[0];
 if(chapterEl)chapterEl.textContent=g.range+' \u2014 '+g.items;
 for(const a of card.querySelectorAll('a')){
  const t=a.textContent.trim();
  if(/^Play/.test(t)||a.getAttribute('href')?.startsWith('#chapter-')){a.setAttribute('href','#chapter-'+g.first);a.setAttribute('aria-label','Play '+g.range+' from the first chapter in the main player');a.innerHTML='<strong>'+g.holiday+'</strong><br>'+g.range+' \u2014 '+g.items+'<br>Play';}
  else if(/Google/.test(t)){a.href=google(g);a.setAttribute('aria-label','Add '+g.holiday+' ('+g.range+') to Google Calendar');}
  else if(/\.ics|Apple|Outlook|Calendar file/i.test(t)){a.href=ics(g);a.setAttribute('download','immanuel-'+g.stamp+'.ics');a.setAttribute('aria-label','Download calendar file for '+g.holiday+' ('+g.range+')');}
 }
}
const intro=[...dialog.querySelectorAll('p')].find(p=>/suggested listening|Choose a date/.test(p.textContent));
if(intro)intro.textContent='Choose a date and press Play: each date plays its whole chapter group in story order in the main player, starting at the first chapter. \u266b Song / music \u00b7 \U0001f3ad Radio theatre \u00b7 \u2726 Welcome / closing. Dates run past Christmas to Epiphany so every chapter is included.';
dialog.dataset.grouped='1';return true;}let tries=0;const timer=setInterval(()=>{if(apply()||++tries>100000)clearInterval(timer);},250);document.addEventListener('click',()=>setTimeout(apply,60),true);apply();})();</script>""" % json.dumps(groups)
    if "</body>" in html:
        html = html.replace("</body>", script + "</body>", 1)
        extra = "<script>/* listening-groups-2 */(function(){const G=" + json.dumps(groups) + ";function build(){const d=[...document.querySelectorAll('dialog')].find(x=>x.textContent.includes('Listening dates'));if(!d||d.querySelector('.listening-groups'))return false;const s=document.createElement('section');s.className='listening-groups';s.innerHTML='<h3>Grouped listening dates</h3><p>Each date plays its whole chapter group in story order in the main player, starting at the first chapter. \u266b Song / music \u00b7 \U0001f3ad Radio theatre \u00b7 \u2726 Welcome / closing. Dates run past Christmas to Epiphany so every chapter is included.</p>'+G.map(g=>'<article style=\"margin:1rem 0\"><h4>'+g.date+' \u00b7 '+g.holiday+'</h4><p>'+g.range+' \u2014 '+g.items+'</p><p><a href=\"#chapter-'+g.first+'\" aria-label=\"Play '+g.range+' from the first chapter in the main player\">Play</a> \u00b7 <a target=\"_blank\" rel=\"noopener\" href=\"https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent('IMMANUEL listening: '+g.holiday+' ('+g.range+')')+'&dates='+g.stamp+'T190000/'+g.stamp+'T200000&details='+encodeURIComponent('Listen to '+g.range+': '+g.plain+'. Play starts the group in the main player: https://swordlordgideon.github.io/immanuel/#chapter-'+g.first)+'\">Google Calendar</a> \u00b7 <a download=\"immanuel-'+g.stamp+'.ics\" href=\"data:text/calendar;charset=utf-8,'+encodeURIComponent(['BEGIN:VCALENDAR','VERSION:2.0','BEGIN:VEVENT','UID:immanuel-'+g.stamp+'@swordlordgideon.github.io','DTSTAMP:20261201T000000Z','DTSTART:'+g.stamp+'T190000','DTEND:'+g.stamp+'T200000','SUMMARY:IMMANUEL listening: '+g.holiday+' ('+g.range+')','DESCRIPTION:Listen to '+g.range+': '+g.plain,'END:VEVENT','END:VCALENDAR'].join(String.fromCharCode(13,10)))+'\">.ics</a></p></article>').join('');const adv=[...d.querySelectorAll('details')].find(x=>/Advanced|individual dates/i.test(x.textContent));if(adv){adv.style.display='none';adv.before(s);}else d.append(s);s.addEventListener('click',e=>{const a=e.target.closest('a[href^="#chapter-"]');if(!a)return;e.preventDefault();d.close();document.dispatchEvent(new CustomEvent('immanuel-play-chapter',{detail:{n:a.hash.slice(9)}}));});return true;}setInterval(build,400);document.addEventListener('click',()=>setTimeout(build,80),true);build();})();</script>"; html = html.replace("</body>", extra + "</body>", 1); print("listening dates grouped:", len(groups), "dates")
    return html
