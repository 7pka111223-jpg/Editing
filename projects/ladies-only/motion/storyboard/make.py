import html
F="../fonts/package/files/"; E="ENGINEFONTS"
def cap(words, act):
    out=[]
    for i,w in enumerate(words):
        en = w.isascii()
        cls = ("en" if en else "ar") + (" act" if i==act else "")
        out.append(f'<span class="{cls}" dir="{"ltr" if en else "rtl"}">{html.escape(w)}</span>')
    return '<div class="cap" dir="rtl">'+"".join(out)+'</div>'
cells=[
 ("0.0–1.5","HOOK · viewfinder","f_0.4.jpg",
  '<div class="vf"></div><div class="rec mono"><i></i>REC 00:00:00</div><div class="hook"><div class="kick">LADIES ONLY</div><div class="big">THE CLASS<br>YOU CAN\'T FILM</div></div>',
  "",
  "Blur-zoom in (1.8→1) on the first frame. Camera viewfinder + REC timer while the girls hang. Title in the sky band.","Backwards whoosh → boom on the title"),
 ("1.5–2.6","HOOK · blocked","f_1.9.jpg",
  '<div class="vf"></div><div class="rec mono off"><i></i>REC BLOCKED</div><div class="stamp">NO<br>CAMERAS</div>',
  cap(["ده","ممنوع","يتصور"],1),
  "Her hand hits the lens on “ممنوع”: REC dot dies, onyx/red stamp slams (only slam in the reel).","Camera shutter + short hit"),
 ("2.6","Transition 1","f_4.6.jpg",'<div class="flash"></div>',"","White flash + exposure bloom into the wide shot (hook → offer).","Shutter + whoosh"),
 ("4.1–7.0","The offer: checklist","f_6.5.jpg",
  '<div class="panel"><div class="row"><b>✕</b>NO GUYS</div><div class="row"><b>✕</b>NO CAMERAS</div><div class="row on"><b>✕</b>NO ONE WATCHING</div></div>',
  cap(["مفيش","أي","حد","بيبص","عليكي"],3),
  "Onyx panel above her head. One row per “مفيش”, each landing on its word (ولاد 4.5 · cameras 5.3 · بيبص 6.4).","Small whoosh per row"),
 ("7.0–8.2","1 hour, all yours","f_7.5.jpg",
  '<div class="panel"><div class="mono timer">60:00</div><div class="lbl">1 HOUR · ALL YOURS</div></div>',
  cap(["ساعة","كاملة","ليكي"],1),
  "Same panel morphs to a JetBrains Mono timer counting down from 60:00 over the push-ups.","Clock tick"),
 ("8.3–9.8","Real progress","f_9.2.jpg",
  '<div class="panel"><div class="lbl">REAL PROGRESS</div><div class="bar"><i></i></div></div>',
  cap(["عشان","نوصل","لـPROGRESS","حقيقي"],2),
  "Timer collapses into a red progress bar that fills on “progress حقيقي”. No numbers (none were given).","Riser into transition 2"),
 ("9.8","Transition 2 · question","f_11.0.jpg",'',
  cap(["في","الـCLASS","الـLADIES ONLY؟"],2),
  "Soft blur-through into the interviews. Faces stay clean while the question is asked.","Deep whoosh on the cut"),
 ("12.0–14.7","Member 1 (clean)","f_13.0.jpg",'',
  cap(["بتمرن","وأنا","مرتاحة","أكتر"],2),
  "No graphic: the answer carries it. Captions only.","—"),
 ("16.3–17.5","Female coach","f_16.6.jpg",
  '<div class="tag">FEMALE COACH</div>',
  cap(["في","COACH","بنت"],1),
  "Red tag lands on “coach بنت” in the space beside her head, exits before the cut.","Short hit"),
 ("17.6 / 19.0–22.0","Transition 3 · CTA","f_20.0.jpg",
  '<div class="dm"><div class="dmh mono">DIRECT MESSAGE</div><div class="dmb">LADIES<span class="caret"></span></div><div class="send">SEND</div></div>',
  cap(["ابعتيلنا","LADIES","في","الـDM"],1),
  "Whip pan into the CTA. DM card types “LADIES” on the word and sends on “الـDM”; holds to the end.","Whoosh, then phone ping on send"),
]
css=open("sb.css").read().replace(E,"ENGINE")
h=['<!doctype html><meta charset=utf-8><style>'+css+'</style><body><h1>LADIES ONLY · STORYBOARD v1</h1><p class="sub">22 s · 1080×1920 · TripleOneBars · 5 graphics + hook + 3 transitions · captions on every line</p><div class="grid">']
for n,(t,name,img,ov,c,desc,sfx) in enumerate(cells,1):
    h.append(f'<div class="cell"><div class="frame"><img src="../work/sb/{img}">{ov}{c}</div><div class="meta"><div class="t mono">{n:02d} · {t}s</div><div class="n">{name}</div><div class="d">{desc}</div><div class="s mono">SFX · {sfx}</div></div></div>')
h.append('</div></body>'); open("storyboard.html","w").write("\n".join(h))
