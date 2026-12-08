"""Local HTML interface and SQLite-backed practice workflow."""
import argparse
import json
import os
from contextlib import contextmanager
from datetime import date as local_date
from functools import lru_cache
from pathlib import Path
import sqlite3
import sys
import threading
import uuid
import webbrowser

from flask import Flask, abort, jsonify, request, send_from_directory
from werkzeug.serving import make_server

from questions import CONCEPT_SKILLS, ROOT, SKILLS, generate
import study

if getattr(sys,"frozen",False):
    default_db=Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"Linear Algebra Lab"/"progress.sqlite"
else:
    default_db=ROOT/"instance"/"progress.sqlite"

app=Flask(__name__,static_folder=str(ROOT/"web"),static_url_path="/assets")
app.config.update(MAX_CONTENT_LENGTH=32*1024*1024, DATABASE=Path(os.environ.get("LINEAR_ALGEBRA_DB",default_db)))


@contextmanager
def transaction():
    path=Path(app.config["DATABASE"])
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=25)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS study (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL)")
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT data FROM study WHERE id=1").fetchone()
        state=json.loads(row[0]) if row else study.new_state()
        original=json.dumps(state,ensure_ascii=False)
        yield state
        updated=json.dumps(state,ensure_ascii=False)
        if row is None or original!=updated:
            db.execute("INSERT INTO study(id,data) VALUES(1,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data",(updated,))
        db.commit()
    finally:
        db.close()


@app.before_request
def local_only():
    from urllib.parse import urlsplit
    if urlsplit("//"+request.host).hostname not in ("localhost","127.0.0.1"):
        abort(403)
    if request.method=="POST":
        if request.headers.get("Origin",request.host_url.rstrip("/"))!=request.host_url.rstrip("/"):
            abort(403)
        if not request.is_json:
            abort(415)


@app.errorhandler(400)
@app.errorhandler(409)
def problem(error):
    return jsonify(error=error.description),error.code


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/katex/<path:filename>")
def katex(filename):
    dist=ROOT/"katex" if getattr(sys,"frozen",False) else ROOT/"node_modules"/"katex"/"dist"
    return send_from_directory(dist,filename)


def body():
    obj=request.get_json()
    if not isinstance(obj,dict):
        abort(400,"Expected a JSON object.")
    return obj


@lru_cache(maxsize=300)
def question(key,seed,level,exam):
    return generate(key,seed,level,exam)


def content(spec):
    return question(spec["key"],spec["seed"],spec["level"],spec["exam"])


def public_card(spec):
    intro,parts=content(spec)
    return dict(spec=spec,intro=intro,parts=[part.public() for part in parts])


def time_spent(start):
    return min(7200,max(0,round((study.now()-study.date(start)).total_seconds())))


def answers_in(data,count):
    values=data.get("answers",[""]*count)
    if not isinstance(values,list) or len(values)!=count or any(not isinstance(v,str) or len(v)>800 for v in values):
        abort(400,"Enter one answer per part, up to 800 characters each.")
    return values


def confidence_in(data,optional=False):
    c=data.get("confidence")
    if c in ("confident","unsure","unable") or (optional and c is None):
        return c
    abort(400,"Choose a confidence level before revealing the answer.")


def practice_view(card):
    _,parts=content(card["spec"])
    obj={**public_card(card["spec"]),**{k:v for k,v in card.items() if k!="spec"}}
    obj["equation_text"]=[part.equations for part in parts] if card["equations"] else []
    cues={
        "rref":"The key concept is a pivot.","solve":"The key distinction is between pivot and free variables.",
        "diagonal":"Compare eigenspace dimensions with eigenvalue multiplicities.",
        "steady":"Look for a fixed point of the transition operation.",
        "polar":"Think about modulus and argument separately.",
        "hill":"This uses arithmetic modulo the size of the alphabet.",
        "gram":"Preserve the span while enforcing pairwise orthogonality.",
        "subspace":"Closure under linear combinations is the deciding property.",
        "markov":"The current state determines the distribution of the next state."
    }
    hints=[[cues.get(part.skill,"Focus on "+SKILLS[part.skill]["title"].lower()+"."),part.strategy,part.first]
           for part in parts]
    # The initial cue identifies the method's inputs without substituting values.
    obj["hint_text"]=[row[:card["hints"]] for row in hints]
    if card["revealed"]:
        obj["solutions"]=[part.solution(value) for part,value in zip(parts,card["answers"])]
        obj["gaps"]=list(dict.fromkeys(x for part in parts for x in (*part.used,*SKILLS[part.skill]["prereqs"])))
        if card["spec"]["seed"] < 0:
            from assignment_bank import source
            obj["source"] = source(-card["spec"]["seed"])
        else:
            obj["source"]=SKILLS[card["spec"]["key"]]["source"]
    return obj


@app.get("/api/status")
def status():
    with transaction() as state:
        return dict(**study.dashboard(state),card=practice_view(state["card"]) if state["card"] else None,
                    exam=exam_view(state["exam"]) if state["exam"] else None)


def active(state,data):
    card=state["card"]
    if not card or card["id"]!=data.get("id"):
        abort(409,"This review has changed. Reload to resume.")
    return card


def question_signature(spec):
    intro, parts=content(spec)
    if spec["key"] in CONCEPT_SKILLS:
        return intro, [(part.prompt, frozenset(part.options)) for part in parts]
    return intro, [part.prompt for part in parts]


@app.post("/api/card/new")
def new_card():
    data=body()
    mode=data.get("mode","Smart Review")
    if mode not in study.MODES or mode=="Exam Simulation":
        abort(400,"Choose a practice mode.")
    with transaction() as state:
        requested=data.get("skill")
        if requested is not None and requested not in SKILLS:
            abort(400,"Unknown skill.")
        if state["card"] and (not data.get("replace") or state["card"]["revealed"]):
            return practice_view(state["card"])
        for _ in range(8):
            spec=study.descriptor(requested) if requested else study.select(state,mode,data.get("filter",""))
            if not spec:
                return dict(empty=True)
            signature=question_signature(spec)
            history=state["history"][-30:]
            repeated=any(signature==question_signature(e) for e in history if e["key"]==spec["key"])
            if not repeated:
                break
        state["card"]=dict(id=uuid.uuid4().hex,spec=spec,mode=mode,start=study.stamp(),hints=0,
                           equations=False,revealed=False,confidence=None,seconds=None,answers=[],scratch="")
        return practice_view(state["card"])


@app.post("/api/card/action")
def card_action():
    data=body()
    with transaction() as state:
        card=active(state,data)
        action=data.get("action")
        _,parts=content(card["spec"])
        if action=="report":
            reason=str(data.get("reason","")).strip()[:1200]
            if not reason:
                abort(400,"Describe the issue before submitting a report.")
            state["reports"].append(dict(**card["spec"],reason=reason,at=study.stamp()))
        elif not card["revealed"]:
            card["answers"]=answers_in(data,len(parts))
            card["scratch"]=str(data.get("scratch",""))[:12000]
            card["confidence"]=confidence_in(data,True)
            if action=="equations":
                card["equations"]=True
            elif action=="hint":
                card["hints"]=min(3,card["hints"]+1)
            elif action=="reveal":
                card["confidence"]=confidence_in(data)
                card["revealed"]=True
                card["seconds"]=time_spent(card["start"])
            elif action!="save":
                abort(400,"Unknown review action.")
        return practice_view(card)


@app.post("/api/card/rate")
def rate():
    data=body()
    with transaction() as state:
        card=active(state,data)
        if not card["revealed"]:
            abort(400,"Reveal the answer before rating.")
        _,parts=content(card["spec"])
        ratings=data.get("ratings")
        if not isinstance(ratings,list) or len(ratings)!=len(parts) or any(v not in ("correct","wrong","partial","skip") for v in ratings):
            abort(400,"Rate each part.")
        if card["confidence"]=="unable":
            ratings=["wrong"]*len(parts)
        before=len(state["history"])
        study.record(state,card["spec"],parts,ratings,card["seconds"],card["confidence"],
                     bool(card["hints"] or card["equations"]),card["answers"],data.get("gap"))
        if len(state["history"])>before:
            state["history"][-1].update(hints=card["hints"],equations=card["equations"],
                                       viewed_before_answering=[not value.strip() for value in card["answers"]],
                                       mode=card["mode"])
        state["card"]=None
        return dict(ok=True)


def exam_view(exam):
    specs=exam["specs"]
    submitted=bool(exam["submitted"])
    return dict(id=exam["id"],profile=exam["profile"],start=exam["start"],submitted=submitted,
                minutes=exam["minutes"],index=exam["index"],score=exam.get("score"),
                cards=[public_card(spec) for spec in specs],responses=exam["responses"],
                solutions=exam.get("solutions") if submitted else None)


@app.post("/api/exam/new")
def exam_new():
    data=body()
    profile=data.get("profile","33")
    if profile not in study.PROFILES:
        abort(400,"Choose a sample format.")
    with transaction() as state:
        if state["exam"] and not state["exam"]["submitted"]:
            return exam_view(state["exam"])
        specs=study.exam_set(profile)
        state["exam"]=dict(id=uuid.uuid4().hex,profile=profile,start=study.stamp(),minutes={"33":150,"44":120}[profile],
                           specs=specs,responses={},index=0,submitted=None)
        return exam_view(state["exam"])


@app.post("/api/exam/action")
def exam_action():
    data=body()
    with transaction() as state:
        exam=state["exam"]
        if not exam or exam["id"]!=data.get("id") or exam["submitted"]:
            abort(409,"This exam is no longer open.")
        i=data.get("index")
        target=data.get("target",i)
        if type(i) is not int or type(target) is not int or not all(0<=x<len(exam["specs"]) for x in (i,target)):
            abort(400,"Unknown exam question.")
        _,parts=content(exam["specs"][i])
        old_seconds=exam["responses"].get(str(i),{}).get("seconds",0)
        delta=data.get("seconds",0)
        if type(delta) is not int:
            abort(400,"Invalid timer.")
        expired=(study.now()-study.date(exam["start"])).total_seconds()>=exam["minutes"]*60
        if not expired:
            exam["responses"][str(i)]=dict(answers=answers_in(data,len(parts)),confidence=confidence_in(data,True),
                                          seconds=min(7200,old_seconds+max(0,delta)))
        exam["index"]=target
        if data.get("submit") or expired:
            solutions=[]
            marks=0
            for j,spec in enumerate(exam["specs"]):
                _,parts=content(spec)
                response=exam["responses"].get(str(j),{})
                raw=response.get("answers",[""]*len(parts))
                ss=[part.solution(value) for part,value in zip(parts,raw)]
                question_ok=all(part["correct"] for part in ss)
                marks+=int(question_ok)
                solutions.append(ss)
                if any(raw) or response.get("confidence")=="unable":
                    confidence=response.get("confidence") or "unsure"
                    ratings=["correct" if obj["correct"] else "wrong" if value or confidence=="unable" else "skip"
                             for obj,value in zip(ss,raw)]
                    study.record(state,spec,parts,ratings,response.get("seconds",0),confidence,False,raw,exam=True)
            exam.update(submitted=study.stamp(),score=marks,solutions=solutions)
            state["exams"].append(dict(at=exam["submitted"],score=marks,total=len(exam["specs"]),profile=exam["profile"],
                                       seconds=time_spent(exam["start"])))
        return exam_view(exam)


def validate_settings(obj):
    clean=study.new_state()["settings"]
    clean.update({k:obj[k] for k in clean if k in obj})
    try:
        retention=float(clean["retention"])
        minutes=int(clean["minutes"])
        if not .70<=retention<=.97 or not 5<=minutes<=480 or clean["theme"] not in ("system","light","dark"):
            raise ValueError
        if clean["exam_date"]:
            local_date.fromisoformat(clean["exam_date"])
    except (TypeError,ValueError):
        abort(400,"Use 70–97% retention, 5–480 minutes, and a valid exam date.")
    return {**clean,"retention":retention,"minutes":minutes}


@app.post("/api/settings")
def settings():
    data=body()
    with transaction() as state:
        old=state["settings"]["retention"]
        state["settings"]=validate_settings({**state["settings"],**data})
        if old!=state["settings"]["retention"]:
            for item in state["skills"].values():
                raw=item["card"]
                if raw and raw["state"]==2 and raw["last_review"]:
                    # FSRS-6 normalized power curve. Preserve short learning steps.
                    from datetime import timedelta
                    engine=study.scheduler(state["settings"])
                    decay=-engine.parameters[20]
                    factor=.9**(1/decay)-1
                    days=round(raw["stability"]/factor*(state["settings"]["retention"]**(1/decay)-1))
                    raw["due"]=study.stamp(study.date(raw["last_review"])+timedelta(days=max(1,days)))
        return state["settings"]


@app.post("/api/skill")
def skill_action():
    data=body()
    key=data.get("key")
    if key not in SKILLS or type(data.get("suspended")) is not bool:
        abort(400,"Choose a skill and suspension state.")
    with transaction() as state:
        state["skills"].setdefault(key,study.progress())["suspended"]=data["suspended"]
        return dict(ok=True)


@app.get("/api/export")
def export():
    with transaction() as state:
        return jsonify(version=1,progress=state),200,{"Content-Disposition":"attachment; filename=linear-algebra-progress.json"}


@app.post("/api/import")
def import_progress():
    data=body()
    if data.get("version")!=1 or not isinstance(data.get("progress"),dict):
        abort(400,"Choose a Linear Algebra Lab version 1 backup.")
    uploaded=data["progress"]
    try:
        candidate=study.new_state()
        candidate.update({k:uploaded[k] for k in candidate})
        candidate["settings"]=validate_settings(candidate["settings"])
        if not set(candidate["skills"])<=set(SKILLS):
            raise ValueError
        for key,item in candidate["skills"].items():
            candidate["skills"][key]={**study.progress(),**item}
        study.dashboard(candidate)
        if candidate["card"]:
            practice_view(candidate["card"])
        if candidate["exam"]:
            exam_view(candidate["exam"])
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError,IndexError):
        abort(400,"The backup is incomplete or invalid.")
    with transaction() as state:
        state.clear()
        state.update(candidate)
    return dict(ok=True)


def main():
    parser=argparse.ArgumentParser(description="Run Linear Algebra Lab on this computer.")
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    server=make_server("127.0.0.1",args.port,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}/"
    print(f"Linear Algebra Lab\n{url}\nKeep this window open while studying. Close it to quit.",flush=True)
    if not args.no_browser:
        threading.Timer(.35,webbrowser.open,args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__=="__main__":
    main()
