"""Skill-level evidence, FSRS scheduling, and selection."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from math import log1p, sqrt
from random import SystemRandom
import re

from fsrs import Card, Rating, Scheduler

from questions import CONCEPT_SKILLS, METHOD_SKILLS, RECOGNITION_SKILLS, SKILLS

RNG = SystemRandom()
RAPID = {"shape","classify","identity","invertible","axioms","subspace","span",
         "similar","stochastic","orthmatrix","matlab","complex"}
MODES = ["Smart Review","Learn New Material","Topic Practice","Weakness Review","Exam Simulation","Rapid Review","Concept Checks","Method Practice","Assignment Practice"]
PROFILES = {
    "33": [8,2,3,13,5,2,0],
    "44": [4,2,5,22,7,2,2],
}
EXCLUDE_FROM_EXAMS = CONCEPT_SKILLS | {"cramer", "qr", "matlab"}
TOPICS = list(dict.fromkeys(skill["topic"] for skill in SKILLS.values()))
ADAPTIVE = {"eigen","eigenvector","diagonal","powers","markov","steady"}


def now():
    return datetime.now(timezone.utc)


def stamp(value=None):
    return (value or now()).isoformat()


def date(value):
    return datetime.fromisoformat(value)


def new_state():
    return dict(settings=dict(retention=.9, minutes=30, exam_date="", theme="system"),
                skills={}, history=[], reports=[], exams=[], card=None, exam=None)


def progress():
    return dict(card=None, direct=0, independent=0, assisted=0, independent_ok=0, assisted_ok=0,
                wrong_confident=0, success_streak=0, failure_streak=0, inferred=0.0, inferred_at=None,
                focus_until=None, last_direct=None, suspended=False, seconds=0,
                conceptual=0, conceptual_ok=0, computational=0, computational_ok=0)


def scheduler(settings):
    return Scheduler(desired_retention=settings["retention"], enable_fuzzing=False)


def due(item, dt):
    if item["focus_until"] and date(item["focus_until"]) > dt:
        return dt
    return date(item["card"]["due"]) if item["card"] else None


def skill_stats(state, dt):
    engine=scheduler(state["settings"])
    results={}
    for key, skill in SKILLS.items():
        item={**progress(),**state["skills"].get(key,{})}
        card=Card.from_dict(item["card"]) if item["card"] else None
        retention=engine.get_card_retrievability(card,dt) if card else None
        inferred=item["inferred"]
        if item["inferred_at"]:
            inferred*=2**(-max(0,(dt-date(item["inferred_at"])).total_seconds())/(5*86400))
        independent=item["independent"]
        standalone=(item["independent_ok"]/(independent+1.5)) if independent else 0
        mastery=min(.99,(standalone*(retention if retention is not None else 1))+.22*min(1,inferred))
        focus=bool(item["focus_until"] and date(item["focus_until"])>dt)
        next_due=due(item,dt)
        reasons=[]
        if not item["direct"]:
            reasons.append("No direct attempts")
        if inferred>.06:
            reasons.append("Recent evidence from an integrated problem")
        if focus:
            reasons.append("Targeted prerequisite practice")
        if item["wrong_confident"]:
            reasons.append(f'{item["wrong_confident"]} confidently wrong response(s)')
        if next_due and next_due<=dt:
            reasons.append("Review due")
        if not reasons:
            reasons.append("Scheduled from recent direct attempts")
        results[key]={**skill,**item,"inferred":inferred,"mastery":mastery,"retention":retention,
                      "difficulty_memory":card.difficulty if card else None,
                      "stability":card.stability if card else None, "due":stamp(next_due) if next_due else None,
                      "focus":focus,"reason":" · ".join(reasons)}
        results[key].pop("card")
    return results


def descriptor(key,stats=None,exam=False):
    skill=SKILLS[key]
    level=skill["difficulty"]
    if stats and key in ADAPTIVE and not exam:
        if stats["failure_streak"]>=2:
            level=min(level,2)
        elif stats["success_streak"]>=2:
            level=min(5,max(4,level+1))
    return dict(key=key,level=level,seed=RNG.randrange(2**32),exam=exam)


def select(state,mode,filter_value=""):
    dt=now()
    stats=skill_stats(state,dt)
    if mode == "Assignment Practice":
        from assignment_bank import CATALOG
        candidates = [(code, item) for code, item in CATALOG.items() if not stats[item["key"]]["suspended"]]
        if filter_value.startswith("assignment:"):
            candidates = [(code, item) for code, item in candidates if str(item["assignment"]) == filter_value.split(":",1)[1]]
        elif filter_value.startswith("problem:"):
            candidates = [(code, item) for code, item in candidates if str(code) == filter_value.split(":",1)[1]]
        elif filter_value:
            candidates = [(code, item) for code, item in candidates if item["key"] == filter_value or stats[item["key"]]["topic"] == filter_value]
        if not candidates:
            return None
        attempts = Counter(-event["seed"] for event in state["history"] if event["seed"] < 0)
        recent = {-event["seed"] for event in state["history"][-5:] if event["seed"] < 0}
        available = [(code,item) for code,item in candidates if code not in recent] or candidates
        code, item = max(available, key=lambda entry: -3*attempts[entry[0]] + (1-stats[entry[1]["key"]]["mastery"]) + RNG.random()*.4)
        return dict(key=item["key"], seed=-code, level=SKILLS[item["key"]]["difficulty"], exam=False)
    candidates=[k for k, v in stats.items() if not v["suspended"]]
    recent=[event["key"] for event in state["history"][-5:]]
    if mode=="Smart Review" and CONCEPT_SKILLS.intersection(recent[-3:]):
        candidates=[k for k in candidates if k not in CONCEPT_SKILLS] or candidates
    if mode=="Topic Practice" and filter_value:
        candidates=[k for k in candidates if k==filter_value or stats[k]["topic"]==filter_value
                    or (filter_value.startswith("chapter:") and filter_value.split(":",1)[1] in
                        re.findall(r"(?<![\w.])(\d+)\.\d+",stats[k]["section"]))]
    elif mode=="Rapid Review":
        candidates=[k for k in candidates if k in RAPID or k in RECOGNITION_SKILLS]
    elif mode=="Concept Checks":
        candidates=[k for k in candidates if k in RECOGNITION_SKILLS]
    elif mode=="Method Practice":
        candidates=[k for k in candidates if k in METHOD_SKILLS]
    elif mode=="Learn New Material":
        candidates=[k for k in candidates if not stats[k]["direct"]]
        ready=[k for k in candidates if not any(p in candidates for p in stats[k]["prereqs"])]
        candidates=ready or candidates
    elif mode=="Weakness Review":
        weak=[k for k in candidates if stats[k]["focus"] or
              (stats[k]["direct"] and stats[k]["mastery"]<.62)]
        candidates=weak or candidates
    if not candidates:
        return None
    used_today=sum(event["seconds"] for event in state["history"] if date(event["at"]).astimezone().date()==dt.astimezone().date())
    remaining=max(1,state["settings"]["minutes"]-used_today/60)
    deadline=state["settings"]["exam_date"]
    days=(datetime.fromisoformat(deadline).date()-dt.astimezone().date()).days if deadline else None
    dependents=Counter(p for skill in SKILLS.values() for p in skill["prereqs"])

    def score(k):
        v=stats[k]
        due_now=v["due"] and date(v["due"])<=dt
        r=v["retention"]
        value=1.7*(1-v["mastery"])+.23*v["weight"]+.1*dependents[k]
        value+=1.25 if not v["direct"] else 0
        value+=1.05 if due_now else 0
        value+=2.6 if v["focus"] else 0
        value+=.45*min(3,v["failure_streak"])+.35*min(3,v["wrong_confident"])
        value+=1-r if r is not None else 0
        if k in CONCEPT_SKILLS and mode=="Rapid Review":
            value+=.6
        # Indirect evidence decays and only defers an eventual direct check.
        value-=.55*min(2,v["inferred"])
        if days is not None and 0<=days<=16:
            future_retention=r
            card=state["skills"].get(k,{}).get("card")
            if card:
                future_retention=scheduler(state["settings"]).get_card_retrievability(Card.from_dict(card),dt+timedelta(days=days))
            value+=.27*v["weight"]*(1 if not v["direct"] else 1-(future_retention or 0))
            if k in {"diagonal","steady","qr"} and days<=5:
                value+=.48
        typical=(v["seconds"]/60/v["direct"]) if v["direct"] and v["seconds"] else v["minutes"]
        value/=sqrt(1+.16*typical)
        if typical>remaining:
            value-=min(.75,.13*(typical-remaining))
        if recent and not v["focus"]:
            value-=2.7*(k==recent[-1])
            value-=.35*recent.count(k)+.30*(stats[recent[-1]]["topic"]==v["topic"])
        return value+RNG.random()*.42

    key=max(candidates,key=score)
    return descriptor(key,stats[key])


def exam_set(profile):
    quotas=PROFILES[profile]
    result=[]
    for topic,count in zip(TOPICS,quotas):
        keys=[k for k,v in SKILLS.items() if v["topic"]==topic and k not in EXCLUDE_FROM_EXAMS]
        group=[]
        while len(group)<count:
            batch=sorted(keys,key=lambda k:RNG.random()**(1/SKILLS[k]["weight"]),reverse=True)
            group.extend(batch[:count-len(group)])
        for k in group:
            item=descriptor(k,exam=True)
            item["level"]=min(item["level"],4)
            result.append(item)
    RNG.shuffle(result)
    return result


def record(state, spec, parts, ratings, seconds, confidence, assisted, answers, gap=None, exam=False):
    dt=now()
    engine=scheduler(state["settings"])
    events=[]
    direct={part.skill for part in parts}
    inferred=set()
    for part,result,outcome in zip(parts,ratings,answers):
        k=part.skill
        v=state["skills"].setdefault(k,progress())
        if result=="skip":
            continue
        independent=not assisted and confidence!="unable"
        success=result=="correct"
        previous=v["direct"]
        v["direct"]+=1
        v["last_direct"]=stamp(dt)
        v["seconds"]+=round(seconds/len(parts))
        axis="independent" if not assisted else "assisted"
        v[axis]+=1
        v[axis+"_ok"]+=int(success)
        kind="conceptual" if part.conceptual else "computational"
        v[kind]=v.get(kind,0)+1
        v[kind+"_ok"]=v.get(kind+"_ok",0)+int(success)
        v["wrong_confident"]+=int(result=="wrong" and confidence=="confident")
        v["success_streak"]=v["success_streak"]+1 if success and independent else 0
        v["failure_streak"]=v["failure_streak"]+1 if not success else 0
        if success and independent:
            v["focus_until"]=None
            inferred.update(x for x in part.used if x not in direct)
        if not success and len(parts)>1:
            v["focus_until"]=stamp(dt+timedelta(hours=12))
        rating=(Rating.Easy if success and independent and confidence=="confident" else
                Rating.Good if success and independent else Rating.Hard if success or result=="partial"
                else Rating.Again)
        card=Card.from_dict(v["card"]) if v["card"] else Card(due=dt)
        # A bundled review may assess the same skill twice within one card.
        if card.last_review and card.last_review>=dt:
            dt=card.last_review+timedelta(microseconds=1)
        card,_=engine.review_card(card,rating,dt,round(seconds*1000/len(parts)))
        if result=="wrong" and confidence=="confident":
            card.due=min(card.due,dt+timedelta(minutes=1))
        v["card"]=card.to_dict()
        events.append(dict(skill=k,outcome=result,previous_attempts=previous,entered=outcome,kind=kind))
    for k in inferred:
        v=state["skills"].setdefault(k,progress())
        old=v["inferred"]
        if v["inferred_at"]:
            old*=2**(-max(0,(dt-date(v["inferred_at"])).total_seconds())/(5*86400))
        v["inferred"]=min(2.0,old+(.42 if confidence=="confident" else .23))
        v["inferred_at"]=stamp(dt)
    acceptable={x for part in parts for x in (*part.used,*SKILLS[part.skill]["prereqs"])}
    if gap in acceptable and any(result in ("wrong","partial") for result in ratings):
        state["skills"].setdefault(gap,progress())["focus_until"]=stamp(dt+timedelta(days=1))
    if events:
        state["history"].append(dict(**spec,at=stamp(dt),seconds=seconds,confidence=confidence,
                                     assisted=assisted,exam_attempt=exam,parts=events,
                                     inferred=sorted(inferred), gap=gap))


def dashboard(state):
    stats=skill_stats(state,now())
    history=state["history"]
    parts=[p for event in history for p in event["parts"]]
    totals=Counter(x["outcome"] for x in parts)
    independent=sum(v["independent"] for v in stats.values())
    assisted=sum(v["assisted"] for v in stats.values())
    def rate(ok,total):
        return ok/total if total else None
    tested=sum(v["direct"]>0 for v in stats.values())
    weighted=sum(v["mastery"]*v["weight"] for v in stats.values())/sum(v["weight"] for v in stats.values())
    confident=[p for event in history if event["confidence"]=="confident" for p in event["parts"]]
    return dict(skills=list(stats.values()),topics=TOPICS,settings=state["settings"],
                completed=len(history),tested=tested,total=len(stats),mastery=weighted,
                readiness=min(weighted,.7+.30*tested/len(stats)),
                accuracy=rate(totals["correct"],len(parts)),
                independent=rate(sum(v["independent_ok"] for v in stats.values()),independent),
                assisted=rate(sum(v["assisted_ok"] for v in stats.values()),assisted),
                confident_accuracy=rate(sum(p["outcome"]=="correct" for p in confident),len(confident)),
                confidently_wrong=sum(v["wrong_confident"] for v in stats.values()),
                avg_seconds=round(sum(x["seconds"] for x in history)/len(history)) if history else None,
                today_seconds=sum(x["seconds"] for x in history if date(x["at"]).astimezone().date()==now().astimezone().date()),
                history=history[-100:][::-1],exam_history=state["exams"][-30:][::-1],reports=state["reports"][-30:][::-1])
