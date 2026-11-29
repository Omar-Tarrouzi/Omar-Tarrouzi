"""Project-specific vector diagrams; no synthetic results or generated photos."""
from html import escape
import base64
import math


def make_media(cfg, root, p, ff, doc):
    ink, soft = '#edf9fb', '#9cb6c1'

    def text(x, y, s, size=20, color=ink, face='mono', anchor='start', weight='normal'):
        return f'<text x="{x}" y="{y}" font-family="{ff(face)}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(s)}</text>'

    def path(d, color, width=2, opacity=1, extra=''):
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'

    def rect(x, y, w, h, fill, stroke='none', r=9, opacity=1):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" opacity="{opacity}"/>'

    def dot(x, y, r, color, opacity=1):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity="{opacity}"/>'

    def ring(x, y, r, color, width=1, opacity=1, extra=''):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}" {extra}/>'

    def arrow(d, color, opacity=1):
        return path(d, color, 2, opacity, 'marker-end="url(#arrow)"')

    def base(accent, second='#2bd9ff'):
        return f'''<defs>
          <radialGradient id="aura"><stop stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
          <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#162c39"/><stop offset="1" stop-color="#07121e"/></linearGradient>
          <linearGradient id="edge"><stop stop-color="{accent}"/><stop offset="1" stop-color="{second}"/></linearGradient>
          <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="#7198a8" opacity=".2"/></pattern>
          <marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 6 3 0 6" fill="none" stroke="{accent}" stroke-width="1.5"/></marker>
        </defs>'''+rect(0,0,900,324,'#061019',r=0)+rect(0,0,900,324,'url(#dots)',r=0)+f'<ellipse cx="500" cy="180" rx="420" ry="240" fill="url(#aura)"/>'

    def save(name, body, title):
        (root/'assets/media'/f'{name}.svg').write_text(doc(900,324,body,fonts=('display','body','mono','monob'),title=title),encoding='utf-8')

    def pill(x,y,label,color):
        w=14+len(label)*10.3
        return rect(x,y,w,27,'#081620',color,5)+text(x+7,y+19,label,16,color)

    # 01 — records on a dimensional data plane feed an ML engine and a batch file.
    a='#39f3b0'; b=base(a)
    b+=text(27,39,'CLIENTS → SCORES',27,ink,'display')+text(873,36,'BCP / DATA ENGINEERING',16,a,anchor='end')
    for i in range(5):
        y=177-i*22
        b+=f'<path d="M49 {y} 170 {y-50} 292 {y} 170 {y+50}Z" fill="url(#panel)" stroke="{a}" stroke-opacity="{.25+i*.13}"/>'
        b+=path(f'M49 {y}v12l121 50 122-50v-12',a,1,.22)
        for j in range(6):
            b+=dot(110+j*19,y+9-j*8,2.4,a,.4+j*.08)
    b+=text(170,257,'CLIENT RECORDS',18,a,anchor='middle')
    for i in range(4):
        y=126+i*21
        b+=path(f'M277 {y}H325L359 {y+19}H383',a,1.4,.28+i*.16)
        b+=rect(320+i*9,y-2,10,4,a,r=1)
    # Chip is a visual metaphor for the ML stage, not a hardware claim.
    b+='<g transform="translate(461 155)">'
    b+=f'<path d="M0-85 92-39V47L0 93-92 47V-39Z" fill="#092b2c" stroke="{a}" stroke-opacity=".24"/>'
    b+=f'<path d="M0-74 82-34 0 9-82-34Z" fill="#153f3d" stroke="{a}" stroke-width="1.6"/>'
    b+=f'<path d="M-82-34 0 9V81L-82 39Z" fill="#0c242c" stroke="{a}" stroke-opacity=".65"/>'
    b+=f'<path d="M82-34 0 9V81L82 39Z" fill="#0b3434" stroke="{a}" stroke-opacity=".65"/>'
    b+=text(0,-20,'ML',32,a,'display','middle')
    for i in range(5):
        b+=path(f'M{12+i*12} {19-i*6}v43',a,1,.4)
    b+='</g>'
    b+=text(461,267,'BATCH SCORING',18,a,anchor='middle')
    b+=arrow('M558 154H614L641 131H672',a)
    for x,y,op in [(700,67,.28),(688,79,.5),(676,91,1)]:
        b+=rect(x,y,168,139,'#0a2029',a,8,op)
    b+=text(691,121,'SCORES',22,a,'display')
    for i in range(3):
        y=146+i*25
        b+=dot(699,y,3,a)+path(f'M711 {y}h51',soft,2,.55)+rect(782,y-7,42,14,'#153e3b',r=3)
        b+=text(803,y+4,'p(x)',12,a,anchor='middle')
    b+=text(27,305,'build_dataset → clean_dataset → train_model → score_batch',18,soft)
    save('scoring',b,'BCP: client records pass through dataset preparation, ML training and batch scoring; diagram, no measured scores shown')

    # 02 — editorial paper, processing ribbons, and three actual Gold outputs.
    a='#35d9ff'; gold='#ffd489'; b=base(a,gold)
    b+=text(874,33,'NEWS → STRUCTURED DATA',18,a,anchor='end')
    b+='<g transform="translate(49 21) rotate(-6 160 140)">'
    b+=rect(11,12,326,282,'#24424a',r=3)+rect(0,0,326,282,'#e6eee7',r=3)
    b+=text(23,49,'HESPRESS',37,'#0c2632','display')+path('M23 65H303','#0c2632',3)
    b+=text(23,89,'ARTICLE FEED',13,'#567078')
    b+=rect(23,106,119,91,'#163846',r=0)
    # Newspaper image block: a deliberately diagrammatic globe.
    b+=ring(82,151,30,a,1.2,.8)+f'<ellipse cx="82" cy="151" rx="12" ry="30" fill="none" stroke="{a}" opacity=".8"/>'
    b+=path('M54 141H110M54 160H110',a,1,.8)
    for i,w in enumerate([137,126,143,109,135,91]):b+=path(f'M160 {111+i*16}h{w}','#788e8b',3,.8)
    for x in (23,169):
        for i,w in enumerate([129,117,126,92]):b+=path(f'M{x} {218+i*14}h{w}','#879c98',2)
    b+='</g>'
    for i,(label,color,y) in enumerate([('BRONZE','#c48d6a',105),('SILVER','#abc8d1',158),('GOLD',gold,211)]):
        b+=path(f'M365 {y-8}C410 {y-8} 418 {y+8} 476 {y+8}',color,2.6,.8)
        b+=pill(383,y-22,label,color)
    for i,(name,file) in enumerate([('AUTHORS','gold_authors.csv'),('CATEGORIES','gold_categories.csv'),('BY HOUR','gold_time_trends.csv')]):
        y=52+i*82
        b+=rect(510,y+5,354,70,'#091c29',r=7)+rect(502,y,354,70,'url(#panel)','#34515a',7)
        b+=rect(502,y,4,70,gold,r=2)+text(567,y+25,name,20,gold,'display')+text(567,y+50,file,16,soft)
        if i==0:b+=ring(534,y+25,8,a,2)+path(f'M521 {y+51}v-5q13-15 26 0v5',a,2)
        elif i==1:
            for dx,dy in [(0,0),(14,0),(0,14),(14,14)]:b+=rect(522+dx,y+21+dy,10,10,'none',a,2)
        else:b+=ring(535,y+35,16,a,2)+path(f'M535 {y+24}v12l8 5',a,2)
    save('news',b,'Hespress: scraped articles pass through Bronze, Silver and Gold; actual authors, categories and hourly CSV outputs')

    # 03 — the implemented graph as a control-room constellation.
    a='#c77dff'; cyan='#35e0ed'; b=base(a,cyan)
    b+=text(26,37,'HUMAN + AGENTS',27,ink,'display')+text(872,34,'LANGGRAPH',17,a,anchor='end')
    # Supervisor to diagnose and back. Review and report both return to supervisor.
    b+=arrow('M501 127Q544 58 608 87',a,.8)+arrow('M609 104Q557 98 515 145',a,.45)
    b+=arrow('M500 190Q548 249 608 233',a,.8)+arrow('M610 214Q554 214 515 175',a,.45)
    b+=arrow('M366 155H249',a,.8)+arrow('M249 173H366',a,.45)
    b+=arrow('M687 86H768',a,.9)+arrow('M768 103H687',a,.6)
    for r in (70,83,98):b+=ring(441,164,r,a,1,.23 if r!=83 else .7, 'stroke-dasharray="3 9"' if r==98 else '')
    b+=dot(441,164,65,'#14192d')+ring(441,164,65,a,2,.8)
    # A hub glyph, not a claim of medical efficacy.
    for angle in range(0,360,60):
        x=441+25*math.cos(math.radians(angle));y=145+25*math.sin(math.radians(angle))
        b+=path(f'M441 145L{x:.2f} {y:.2f}',a,1.5)+dot(x,y,4,cyan)
    b+=dot(441,145,8,a)+text(441,192,'SUPERVISOR',17,ink,'monob','middle')
    nodes=[(211,164,'report',cyan),(650,94,'diagnose',a),(650,224,'review',cyan),(807,94,'tools',cyan)]
    for x,y,label,color in nodes:
        b+=dot(x,y,36,'#10212e')+ring(x,y,36,color,1.6,.9)+ring(x,y,43,color,1,.17)
        b+=text(x,y+65,label,20,color,anchor='middle')
        if label=='report':
            b+=rect(x-12,y-18,24,35,'none',color,3)+path(f'M{x-6} {y-7}h12m-12 8h12m-12 8h8',color,2)
        elif label=='diagnose':
            b+=path(f'M{x-15} {y-8}v8a15 15 0 0 0 30 0v-8m-15 23v4q0 12 13 12',color,2)+ring(x+17,y+29,4,color,2)
        elif label=='review':
            b+=ring(x,y-9,8,color,2)+path(f'M{x-15} {y+17}q1-16 15-16t15 16',color,2)
        else:b+=path(f'M{x-8} {y-12}l-12 12 12 12m16-24 12 12-12 12m-4-27-8 30',color,2)
    b+=text(26,306,'supervisor routing · tool loop · physician review',17,soft)
    save('agents',b,'Medical Agent: supervisor routing to diagnostic, physician-review and report nodes, with a diagnostic-tool loop')

    # 04 — repository photo alongside a clearly illustrative typeset page.
    a='#aff9dc'; b=base(a)
    photo=base64.b64encode((root/'assets/media/whiteboard.jpg').read_bytes()).decode()
    b+=text(28,38,'CAPTURE → UNDERSTAND → COMPILE',23,a,'display')
    b+='<g transform="translate(33 65) rotate(-4 166 108)">'
    b+=rect(7,8,338,220,'#102530',r=8)+rect(0,0,338,220,'#061019','#84bbbd',8)
    b+=f'<image x="8" y="8" width="322" height="204" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{photo}"/>'
    # Corner marks indicate image input, with no asserted OCR detections.
    b+=path('M18 45V18H45M293 18H320V45M18 174V201H45M293 201H320V174',a,2.5)
    b+='</g>'
    for y in (122,164,206):b+=path(f'M382 {y}H423L449 164H512',a,1.5,.35)
    b+=dot(448,164,32,'#102d31')+ring(448,164,32,a,1.5)+text(448,171,'OCR',21,a,'monob','middle')
    b+=arrow('M482 164H557',a)
    b+='<g transform="translate(589 23) rotate(5 120 144)">'
    b+=rect(9,9,247,300,'#235153',r=4)+rect(0,0,247,300,'#eaf6ec',r=4)
    b+=text(22,31,'SMARTNOTES',14,'#53766f','monob')+path('M22 43H224','#bfd7ce')
    b+=text(22,76,'Neural networks',24,'#123c3a','display')+text(22,104,'From class to clarity.',13,'#54766f','body')
    b+=rect(22,121,202,59,'#d6eae0',r=5)+text(123,159,'y = Wx + b',22,'#225951','mono','middle')
    for x,n in [(54,3),(119,4),(184,2)]:
        for k in range(n):
            yy=204+k*17
            if x!=184:
                nextn=4 if x==54 else 2
                for j in range(nextn):b+=path(f'M{x} {yy}L{x+65} {204+j*17}','#a1c7b8',.8)
    for x,n in [(54,3),(119,4),(184,2)]:
        for k in range(n):b+=dot(x,204+k*17,3.5,'#398c75')
    b+=text(22,283,'LaTeX → PDF',15,'#398572','monob')+'</g>'
    b+=text(27,311,'Repository photo / illustrative output',16,soft)
    save('notes',b,'SmartNotes: actual repository whiteboard photo flows through OCR into an illustrative LaTeX/PDF page, not a measured output')

    # 05 — use the real game's source artwork, presented as a game cover.
    a='#ad9bff'; b=base(a)
    scene=base64.b64encode((root/'assets/media/ascent.webp').read_bytes()).decode()
    b+='<defs><linearGradient id="gameShade"><stop stop-color="#070c18"/><stop offset=".44" stop-color="#070c18" stop-opacity=".98"/><stop offset=".72" stop-color="#070c18" stop-opacity="0"/></linearGradient></defs>'
    # Crop only the central gameplay panel of the existing repository frame.
    b+=f'<svg x="380" y="0" width="520" height="324" viewBox="338 120 604 420" preserveAspectRatio="xMidYMid slice"><image width="1280" height="720" href="data:image/webp;base64,{scene}"/></svg>'
    b+=rect(0,0,900,324,'url(#gameShade)',r=0)
    b+=text(28,39,'REACTIVE AI / PLAYABLE',18,'#c4bddf')
    b+=text(25,131,'ASCENT',75,'#f5eedc','display')+text(29,166,'BREAK THE SILENCE',21,'#c4bddf','monob')
    # A wave glyph connects the identity to the sonic-wave game mechanic.
    b+=path('M30 213h19l7-13 11 35 12-52 11 63 12-43 8 20 10-10h214','#84f2d2',2)
    b+=rect(29,254,160,40,'#d8c08b',r=4)+text(109,281,'▶  PLAY',21,'#111622','monob','middle')
    b+=text(214,282,'STEERING × SOUND',16,'#c4bddf')
    save('ascent',b,'ASCENT game cover using the real repository formations frame; steering behaviours, sonic waves and particle weapons')

    # 06 — simulated 21-landmark hand over a perspective keyboard input plane.
    a='#ffc77c'; cyan='#6be6de'; b=base(a,cyan)
    b+=text(27,38,'THE DESK BECOMES THE INPUT',26,ink,'display')+pill(731,17,'PROTOTYPE',a)
    # Keyboard is a conceptual output surface, not a screenshot of a working tracker.
    b+='<g transform="matrix(1 .16 -.52 .74 329 164)">'
    b+=rect(-12,-13,379,128,'#0c2731','#2d5860',11)
    for row,letters in enumerate(['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']):
        for col,key in enumerate(letters):
            x=col*34+row*10;y=row*32
            selected=key=='A'
            b+=rect(x,y,29,26,a if selected else '#15343e',a if selected else '#31535c',4)
            b+=text(x+14.5,y+18,key,16,'#142323' if selected else '#a7d2d4','mono','middle')
    b+='</g>'
    # The same 21-point topology as the original verified contract illustration.
    pts=[(184,289),(137,248),(96,209),(61,178),(37,148),(133,169),(116,116),(109,69),(105,32),(184,159),(184,94),(184,47),(184,15),(235,171),(253,116),(263,74),(273,49),(277,195),(315,163),(338,135),(359,112)]
    pts=[(39+x*.78,57+y*.75) for x,y in pts]
    outline=[0,1,2,3,4,3,2,5,6,7,8,7,6,9,10,11,12,11,10,13,14,15,16,15,14,17,18,19,20,19,18,17,0]
    b+='<path d="M'+'L'.join(f'{pts[i][0]:.1f} {pts[i][1]:.1f}' for i in outline)+f'Z" fill="{cyan}" fill-opacity=".055"/>'
    for chain in [[0,1,2,3,4],[0,5,6,7,8],[0,9,10,11,12],[0,13,14,15,16],[0,17,18,19,20],[5,9,13,17]]:
        b+=path('M'+'L'.join(f'{pts[i][0]:.1f} {pts[i][1]:.1f}' for i in chain),cyan,2.2,.9)
    for i,(x,y) in enumerate(pts):b+=dot(x,y,4.5,a if i==8 else cyan)+ring(x,y,8,cyan,1,.2)
    x,y=pts[8]
    b+=ring(x,y,15,a,1.5)+path(f'M{x+16:.1f} {y:.1f}C330 60 432 93 339 197',a,1.7,.75,'stroke-dasharray="5 7"')
    b+=rect(672,93,205,99,'#0d2630','#446c6e',8)+text(688,119,'KEY_PRESS',21,a,'monob')+text(688,159,'{"key":"a"}',20,ink)
    b+=arrow('M633 222Q727 244 746 196',a,.8)
    b+=text(29,312,'21 landmarks · simulated key-event contract',17,soft)
    save('hand',b,'GhostDesk prototype diagram: simulated 21-landmark hand contract mapped to a KEY_PRESS event; camera tracking is still in progress')
