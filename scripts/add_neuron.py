"""Process one explicit community request from GitHub's event payload."""
from pathlib import Path
import json,os,re,subprocess,sys

ROOT=Path(__file__).resolve().parents[1]
def main():
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    issue=event.get("issue",{})
    if issue.get("title")!="feed: add my neuron" or "pull_request" in event:
        return
    login=issue.get("user",{}).get("login","")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}",login):
        raise ValueError("Unexpected GitHub login")
    path=ROOT/"data/visitors.json"
    users=json.loads(path.read_text(encoding="utf-8"))
    if login.lower() not in {u.lower() for u in users}:
        if len(users)>=200:raise ValueError("The community list has reached 200 visitors")
        users.append(login)
        temp=path.with_suffix(".tmp")
        temp.write_text(json.dumps(users,indent=2)+"\n",encoding="utf-8")
        temp.replace(path)
    sys.path.insert(0,str(ROOT))
    import build,yaml
    cfg=yaml.safe_load((ROOT/"profile.yml").read_text(encoding="utf-8"))
    build.set_theme(cfg["theme"])
    svg=build.community_svg(cfg,ROOT,build.P,build.ff,build.svg_doc)
    output=ROOT/"assets/community.svg";temp=output.with_suffix(".tmp")
    temp.write_text(svg,encoding="utf-8");temp.replace(output)
if __name__=="__main__":main()
