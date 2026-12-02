"""Build the awards platform: one self-contained HTML page (works on GitHub Pages or a shared drive)."""
import html
import json
from datetime import date

from . import match, quality

CSS = """
:root{--ink:#1d2433;--muted:#5b6475;--line:#d9dee7;--blue:#0b4f8a;--soon:#b45309;--past:#8a8f99;--ok:#166534;--bg:#f6f8fb}
*{box-sizing:border-box}body{font-family:Arial,Helvetica,sans-serif;color:var(--ink);margin:0;background:#fff;line-height:1.45}
header{background:var(--blue);color:#fff;padding:20px 28px}header h1{margin:0;font-size:22px}header p{margin:4px 0 0;opacity:.9}
main{max-width:1100px;margin:0 auto;padding:20px 28px}
nav{display:flex;gap:8px;margin:0 0 16px}nav button{border:1px solid var(--line);background:#fff;padding:8px 14px;border-radius:6px;cursor:pointer;font-size:14px}
nav button[aria-selected=true]{background:var(--blue);color:#fff;border-color:var(--blue)}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}.filters label{font-size:13px;color:var(--muted)}
select,input{padding:7px;border:1px solid var(--line);border-radius:6px;font-size:14px}
.card{border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin-bottom:12px}
.letter{white-space:pre-wrap;font-family:inherit;font-size:15px;line-height:1.5;margin:0;background:#f7f8fa;padding:12px;border-radius:6px}
.checks{list-style:none;padding-left:0;margin:6px 0 0}.checks li{padding:2px 0}.checks .yes{color:#1a6b34}.checks .no{color:#a3261b;font-weight:600}
.card h3{margin:0 0 4px;font-size:16px}.meta{font-size:13px;color:var(--muted)}
.badge{display:inline-block;font-size:12px;padding:2px 8px;border-radius:10px;border:1px solid var(--line);margin-right:6px}
.soon{color:var(--soon);border-color:var(--soon)}.past{color:var(--past)}.okb{color:var(--ok);border-color:var(--ok)}
details{margin-top:8px}summary{cursor:pointer;color:var(--blue);font-size:14px}
ul{margin:6px 0 0 18px;padding:0}li{margin:2px 0;font-size:14px}
.flag{background:var(--bg);border-left:3px solid var(--soon);padding:8px 12px;margin:6px 0;font-size:14px}
a{color:var(--blue)}footer{color:var(--muted);font-size:12px;padding:16px 28px;border-top:1px solid var(--line)}
.hidden{display:none}
"""

JS = """
const D = JSON.parse(document.getElementById('data').textContent);
const now = new Date(); const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()); // countdowns use the viewer's date
function days(d){return Math.round((new Date(d+'T00:00:00')-today)/86400000)}
function badge(a){ if(!a.deadline) return '<span class="badge">'+a.deadline_status+'</span>';
  const n=days(a.deadline); if(n<0) return '<span class="badge past">Closed '+a.deadline+' ('+a.deadline_status+')</span>';
  return '<span class="badge '+(n<=30?'soon':'okb')+'">Due '+a.deadline+' ('+n+' days)</span>'}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function renderAwards(){
  const f=document.getElementById('field').value, s=document.getElementById('stage').value, q=document.getElementById('q').value.toLowerCase();
  const list=D.awards.filter(a=>(!f||a.fields.includes(f))&&(!s||a.career_stage===s||a.career_stage==='any')&&(!q||(a.name+a.sponsor+a.eligibility_text).toLowerCase().includes(q)))
    .sort((a,b)=>{const da=a.deadline&&days(a.deadline)>=0?a.deadline:'9999', db=b.deadline&&days(b.deadline)>=0?b.deadline:'9999'; return da<db?-1:da>db?1:0});
  document.getElementById('count').textContent=list.length+' of '+D.awards.length+' awards';
  document.getElementById('awards').innerHTML=list.map(a=>{
    const m=D.matches[a.id]||[];
    return '<div class="card"><h3>'+esc(a.name)+'</h3><div class="meta">'+esc(a.sponsor)+' · '+esc(a.scope)+' · '+esc(a.who)+' · '+esc(a.value)+'</div>'+
    '<p>'+badge(a)+'<span class="badge">'+a.career_stage+' career</span><span class="badge">'+a.fields.join(', ')+'</span></p>'+
    '<p style="font-size:14px">'+esc(a.eligibility_text)+'</p><p style="font-size:14px"><b>How to apply:</b> '+esc(a.how_to_apply)+'</p>'+
    '<p class="meta">Source: <a href="'+a.source_url+'" target="_blank" rel="noopener">'+esc(a.source_type)+' page</a> · verified '+a.verified_on+'</p>'+
    '<details><summary>'+m.length+' possibly eligible researcher'+(m.length==1?'':'s')+'</summary><ul>'+
    m.map(x=>'<li><b>'+esc(x.name)+'</b> ('+esc(x.faculty)+'): '+x.reasons.map(esc).join('; ')+'</li>').join('')+
    '</ul><p class="meta">Still to confirm by a person: '+(D.confirm[a.id]||[]).map(esc).join('; ')+'</p></details></div>'}).join('');
}
function checklist(rid,aid){
  return '<ul class="checks">'+D.checks[rid][aid].map(c=>'<li class="'+(c[0]?'yes':'no')+'">'+(c[0]?'\u2713 Yes: ':'\u2717 No: ')+esc(c[1])+'</li>').join('')+'</ul>';
}
function renderPerson(){
  const id=document.getElementById('person').value, r=D.researchers.find(x=>x.id===id);
  const mine=D.awards.filter(a=>(D.matches[a.id]||[]).some(x=>x.id===id));
  document.getElementById('personout').innerHTML='<div class="card"><h3>'+esc(r.name)+'</h3><div class="meta">'+esc(r.faculty)+' · '+esc(r.discipline)+
   ' · PhD '+r.phd_year+' · '+r.years_independent+' years in an independent position · '+(r.grants.join(', ')||'no tri-agency grant')+'</div></div>'+
   '<h3 style="margin-top:18px">Possibly eligible ('+mine.length+')</h3>'+
   (mine.length?mine.map(a=>'<div class="card"><h3>'+esc(a.name)+'</h3><p>'+badge(a)+'</p>'+checklist(r.id,a.id)+'</div>').join(''):'<p>No matches in the current list.</p>')+
   '<h3 style="margin-top:18px">Not eligible, and why ('+(D.awards.length-mine.length)+')</h3>'+
   D.awards.filter(a=>!mine.includes(a)).map(a=>'<div class="card"><h3>'+esc(a.name)+'</h3>'+checklist(r.id,a.id)+'</div>').join('');
}
function tab(n){for(const t of ['awards-tab','people-tab','recognition-tab','checks-tab','letters-tab']){document.getElementById(t).classList.toggle('hidden',t!==n);
  document.querySelector('[data-t='+t+']').setAttribute('aria-selected',t===n)}}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>tab(b.dataset.t));
['field','stage','q'].forEach(i=>document.getElementById(i).oninput=renderAwards);
document.getElementById('person').innerHTML=D.researchers.map(r=>'<option value="'+r.id+'">'+esc(r.name)+' ('+esc(r.faculty)+')</option>').join('');
document.getElementById('person').onchange=renderPerson;
renderAwards();renderPerson();
"""


def build_page(awards, researchers, recognitions, today, letters=None):
    matches = match.match_all(awards, researchers)
    flags = quality.freshness(awards, today)
    payload = {
        "today": today.isoformat(),
        "awards": awards,
        "researchers": researchers,
        "matches": {aid: [{"id": m["researcher"]["id"], "name": m["researcher"]["name"],
                           "faculty": m["researcher"]["faculty"], "reasons": m["reasons"]} for m in rows]
                    for aid, rows in matches.items()},
        "confirm": {a["id"]: match.to_confirm(a) for a in awards},
        # every check for every researcher and award, so the page can show why someone is NOT eligible too
        "checks": {r["id"]: {a["id"]: [[ok, why] for ok, why in match.check(a, r)] for a in awards}
                   for r in researchers},
    }
    soon = quality.upcoming(awards, today, 30)
    by_id = {a["id"]: a for a in awards}
    flag_html = "".join(f'<div class="flag"><b>{html.escape(by_id[aid]["name"])}</b>: {html.escape(msg)}</div>'
                        for aid, msg in flags)
    letters = letters or {}
    titles = {"reference_request": "1. Request for a reference letter", "follow_up": "2. Reminder to the referee",
              "nomination_letter": "3. Nomination letter", "award_announcement": "4. Award announcement (when they win)"}
    letters_html = "".join(f'<div class="card"><h3>{titles.get(k, k)}</h3><pre class="letter">{html.escape(v)}</pre></div>'
                           for k, v in letters.items())
    recog_html = "".join(f'<div class="card"><h3>{html.escape(r["researcher"])}</h3><div class="meta">'
                         f'{html.escape(r["award"])} · {r["year"]}</div><p style="font-size:14px">'
                         f'{html.escape(r["note"])}</p></div>' for r in recognitions)
    data = json.dumps(payload).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Research Awards Platform (demo)</title><style>{CSS}</style></head>
<body><header><h1>Research Awards Platform</h1>
<p>Award opportunities for faculty researchers, with eligibility, deadlines and suggested candidates. Demo with made-up researchers.</p></header>
<main>
<p><b>{len(soon)}</b> deadline(s) in the next 30 days ·
<b>{sum(len(v) for v in matches.values())}</b> researcher-award matches · list checked {today.isoformat()}</p>
<nav role="tablist"><button data-t="awards-tab" aria-selected="true">Award opportunities</button>
<button data-t="people-tab" aria-selected="false">By researcher</button>
<button data-t="recognition-tab" aria-selected="false">Recognition</button>
<button data-t="checks-tab" aria-selected="false">Data checks ({len(flags)})</button>
<button data-t="letters-tab" aria-selected="false">Letters</button></nav>
<section id="awards-tab"><div class="filters">
<label>Field<br><select id="field"><option value="">All</option><option value="NSE">Natural sciences and engineering</option>
<option value="SSH">Social sciences and humanities</option><option value="Health">Health</option><option value="Arts">Arts</option></select></label>
<label>Career stage<br><select id="stage"><option value="">All</option><option value="early">Early</option><option value="mid">Mid</option>
<option value="senior">Senior</option></select></label>
<label>Search<br><input id="q" placeholder="e.g. NSERC, fellowship"></label></div>
<p class="meta" id="count"></p><div id="awards"></div></section>
<section id="people-tab" class="hidden"><label>Researcher <select id="person"></select></label><div id="personout"></div></section>
<section id="recognition-tab" class="hidden"><p>Recent awards won by researchers (made-up examples).</p>{recog_html}</section>
<section id="letters-tab" class="hidden"><p>Letter templates filled in automatically from the award and researcher details (made-up researcher). Staff review and edit each draft, then send it from Outlook; nothing is sent automatically.</p>{letters_html}</section>
<section id="checks-tab" class="hidden"><p>Items to re-check so the list stays accurate and up to date.</p>{flag_html}</section>
</main>
<footer>Award details were gathered with an AI research assistant and each one was checked against the linked page (see each award's verified date). List last reviewed {today.isoformat()}; deadline countdowns use today's date.
Always confirm on the sponsor's official site before applying. Researcher profiles are fictional.</footer>
<script type="application/json" id="data">{data}</script><script>{JS}</script></body></html>
"""
