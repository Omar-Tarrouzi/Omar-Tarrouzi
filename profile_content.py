from html import escape
from xml.etree import ElementTree as E
from urllib.parse import quote
import base64,copy,hashlib,json,math,re

NS="http://www.w3.org/2000/svg"
E.register_namespace("",NS)
tag=lambda name:"{"+NS+"}"+name

def make_header(cfg,root,font_faces,tw,ff):
    tree=E.fromstring((root/"artwork/encoder-cortex.svg").read_text(encoding="utf-8"))
    group=tree.find(tag("g")); style=tree.find(tag("style"));h=cfg["header"]
    tree.find(tag("title")).text=h["name"]+" — illustrative encoder-to-cortex signal propagation"
    size=min(62,510/tw(h["name"],"display",1,-.5/62));width=tw(h["name"],"display",size,-.5)
    for t in tree.iter(tag("text")):
        plain="".join(t.itertext())
        if "[YOUR NAME]" in plain:t.text=h["name"];t.set("font-size",f"{size:.2f}")
        elif plain=="SYSTEM ONLINE — HELLO, I'M":t.text=h["greeting"]
        elif "[YOUR ROLE]" in plain:
            for child in list(t):t.remove(child)
            t.text=h["role"];t.set("font-size","18")
        elif plain.startswith(("L1 ·","L2 ·","L3 ·")):t.text="stage "+plain[1]
        elif plain=="FIG. 04 — ENCODER → CORTEX":t.text="ENCODER → CORTEX"
        elif plain=="3 rings · 40-neuron cortex · cascades":t.text="illustrative encoding and signal propagation"
    for el in tree.iter():
        if el.attrib.get("id")=="nameG":el.set("x2",str(64+width))
        if el.attrib.get("id")=="nameClip":el.find(tag("text")).set("font-size",f"{size:.2f}")
    command=next(t for t in group.iter(tag("text")) if t.attrib.get("clip-path")=="url(#typeClip)")
    command.text=h["command"];n=len(h["command"]);cell=tw("a","mono",15);x0=float(command.attrib["x"])
    ticks=";".join(f"{k/n:.5f}" for k in range(n+1))
    for el in group.iter():
        if el.attrib.get("id")=="typeClip":
            anim=el.find(tag("rect")).find(tag("animate"))
            anim.set("values",";".join(f"{k*cell:.2f}" for k in range(n+1)))
            anim.set("keyTimes",ticks);anim.set("dur",f"{n*.055:.3f}s")
        if el.attrib.get("class")=="cursor":
            anim=el.find(tag("animate"))
            anim.set("values",";".join(f"{x0+k*cell:.2f}" for k in range(n+1)))
            anim.set("keyTimes",ticks);anim.set("dur",f"{n*.055:.3f}s")
    # Match each cascade counter to distinct firing neurons in its three-second window.
    neurons=[]
    for child in group:
        if child.tag!=tag("g") or not child.attrib.get("transform","").startswith("translate("):continue
        vals=re.findall(r"-?[\d.]+",child.attrib["transform"])
        if len(vals)!=2 or float(vals[0])<900:continue
        for halo in child.findall(tag("circle")):
            anim=halo.find(tag("animate"))
            if anim is not None and anim.attrib.get("attributeName")=="opacity" and anim.attrib.get("dur")=="24s":
                neurons.append(anim);break
    assert len(neurons)==40
    counts=[0]*8
    for anim in neurons:
        times=[float(t)*24 for t in anim.attrib["keyTimes"].split(";")]
        values=[float(v) for v in anim.attrib["values"].split(";")]
        for wave in range(8):
            if any(v>.99 and wave*3<=t<(wave+1)*3 for t,v in zip(times,values)):counts[wave]+=1
    counters=[t for t in group.iter(tag("text")) if (t.text or "").startswith("CASCADE ·")]
    for t,count in zip(counters,counts):t.text=f"CASCADE · {count} FIRED"
    css=re.sub(r"@font-face\{[^}]*\}","",style.text)
    still=copy.deepcopy(group)
    for parent in still.iter():
        for child in list(parent):
            if child.tag in (tag("animate"),tag("animateTransform"),tag("animateMotion")):parent.remove(child)
    ids={a.attrib["id"]:"static-"+a.attrib["id"] for a in still.iter() if "id" in a.attrib}
    for el in still.iter():
        if "id" in el.attrib:el.set("id",ids[el.attrib["id"]])
        for k,v in list(el.attrib.items()):
            for old,new in ids.items():v=v.replace("url(#"+old+")","url(#"+new+")")
            el.set(k,v)
        if el.attrib.get("id")=="static-typeClip":el.find(tag("rect")).set("width",f"{n*cell:.2f}")
    group.set("class","animated-scene");still.set("class","static-scene");tree.append(still)
    css+=".static-scene{display:none}@media(prefers-reduced-motion:reduce){.animated-scene{display:none}.static-scene{display:inline}}"
    style.text=font_faces(E.tostring(tree,encoding="unicode"),["display","body","mono","monob"])+css
    return E.tostring(tree,encoding="unicode")

from project_art import make_media

def community_svg(cfg,root,p,ff,doc):
    users=json.loads((root/"data/visitors.json").read_text())
    users=[u for u in users if isinstance(u,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}",u)]
    body=f'<rect width="900" height="310" rx="16" fill="{p["bg1"]}"/>'
    for r in (67,108,140):body+=f'<circle cx="450" cy="155" r="{r}" stroke="{p["line2"]}" stroke-dasharray="2 7" fill="none"/>'
    for i,user in enumerate(users[-50:]):
        phi=int(hashlib.sha256(user.lower().encode()).hexdigest()[:8],16)/0xffffffff*math.tau
        rad=78+(i%3)*28;x=450+rad*math.cos(phi)*1.6;y=155+rad*math.sin(phi)*.8
        body+=f'<path d="M450 155L{x:.1f} {y:.1f}" stroke="{p["hot"]}" stroke-opacity=".4"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{p["mid"]}"/>'
    body+=f'<circle cx="450" cy="155" r="14" fill="{p["hot"]}"/><circle cx="450" cy="155" r="26" fill="none" stroke="{p["hot"]}" stroke-opacity=".4"/>'
    for x,y,text,size,anchor in [(25,38,f"{len(users)} visitors connected",19,"start"),(450,260,"@"+cfg["github_username"],15,"middle"),(450,288,"Add your neuron through a GitHub issue",13,"middle")]:
        body+=f'<text x="{x}" y="{y}" fill="{p["soft"]}" font-family="{ff("mono")}" font-size="{size}" text-anchor="{anchor}">{escape(text)}</text>'
    return doc(900,310,body,fonts=("mono",),title="Community network, "+str(len(users))+" visitors")

def make_readme(cfg,picture,stats_urls):
    h=cfg["header"];o=['<!-- Generated from profile.yml. Edit that file and run python build.py. -->','<div align="center">',f'<img src="assets/header.svg" width="100%" alt="{escape(h["name"])} — {escape(h["role"])}"/>','<br/><br/>',picture("assets/typewriter","90%","Things I build"),'<br/><br/>']
    o+=[" &nbsp; ".join(f'<a href="{escape(v["url"],quote=True)}"><img src="assets/buttons/button-{i+1}.svg" height="42" alt="{escape(v["label"])}"/></a>' for i,v in enumerate(cfg["links"])),"</div>",""]
    section=lambda k,title:f'<div align="center">{picture("assets/titles/"+k,"100%",title)}</div>'
    o+=[section("about","About me"),""]+["- "+x for x in cfg["about"]["bullets"]]
    code=cfg["about"]["code"];pad=max(map(len,code["fields"]));fence=chr(96)*3
    o+=["",fence+"python","class "+code["class_name"]+":"]
    o += [f"    {k.ljust(pad)} = "+json.dumps(v,ensure_ascii=False) for k,v in code["fields"].items()]
    o+=[fence,"",section("stack","Tech stack"),'<div align="center">']
    for i,g in enumerate(cfg["stack"]):o.append(f'<img src="assets/stack/stack-{i+1}.svg" width="100%" alt="{escape(g["title"]+" — "+", ".join(g["items"]))}"/>')
    o+=['</div>',"",section("projects","Featured projects"),""]
    for row in range(0,len(cfg["projects"]),2):
        o+=['<p align="center">']
        for i in range(row,min(row+2,len(cfg["projects"]))):
            p=cfg["projects"][i];o.append(f'<a href="{escape(p.get("open",p["repo"]),quote=True)}"><img width="388" src="assets/cards/card-{i+1}.svg" alt="{escape(p["title"]+" — "+p["description"],quote=True)}"/></a>')
        o+=["</p>",""]
    o+=['<details>','<summary><strong>More projects</strong></summary>',"<ul>"]
    for m in cfg["more_projects"]:o.append(f'<li><a href="{escape(m["url"],quote=True)}">{escape(m["name"])}</a> · {escape(m["what"])} · {escape(m["stack"])}</li>')
    o+=["</ul>","</details>","",'<details>','<summary><strong>Lab notebook</strong> · how the projects work</summary>']
    for case in cfg["labs"]:
        p=cfg["projects"][case["project"]]
        o+=['<details>',f'<summary><strong>{escape(p["title"])}</strong> · {escape(case["summary"])}</summary>','<table>']
        for name,words in case["rows"]:o.append(f'<tr><th align="left">{escape(name)}</th><td>{escape(words)}</td></tr>')
        o += [f'<tr><th align="left">Source</th><td><a href="{escape(p["source"],quote=True)}">Read the implementation</a></td></tr>',"</table>","</details>"]
    o+=["</details>","",section("activity","GitHub activity"),'<p align="center">']
    urls=stats_urls(cfg["github_username"])
    for key,alt in [("stats","GitHub stats"),("langs","Top languages")]:o.append(f'<a href="https://github.com/{cfg["github_username"]}?tab=repositories"><img height="165" src="{escape(urls[key],quote=True)}" alt="{alt}"/></a>')
    o+=["</p>","",f'[Browse all repositories](https://github.com/{cfg["github_username"]}?tab=repositories)',"","### Feed the network",""]
    issue=f'https://github.com/{cfg["github_username"]}/{cfg["github_username"]}/issues/new?title='+quote("feed: add my neuron")+"&body="+quote("Add my GitHub username to the community network.")
    o+=[f'<a href="{issue}"><img src="assets/community.svg" width="100%" alt="Community network built by visitors"/></a>',"",f"[Add your neuron]({issue})","","Create the pre-filled GitHub issue to connect your username. The included workflow updates the image and closes the request.","",section("ending","One more thing"),"",cfg["ending"]["caption"],"",f'[Play ASCENT ↗]({cfg["ending"]["url"]}) · [Watch the guided demo]({cfg["ending"]["url"]}?demo=1)',"",'<p align="center"><sub>'+escape(cfg["footer"])+'</sub></p>']
    return "\n".join(o)+"\n"
