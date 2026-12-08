"use strict";
const main=document.querySelector("#main"), nav=document.querySelector("#navigation");
const dialog=document.querySelector("#dialog"), toast=document.querySelector("#toast");
const modes=["Smart Review","Learn New Material","Topic Practice","Weakness Review","Exam Simulation","Rapid Review","Concept Checks","Method Practice","Assignment Practice"];
const views=["Mastery","History","Settings"];
const icons=["◈","+","▤","◎","◷","≋","✓","≡","▧","▥","◴"];
const themeQuery=matchMedia("(prefers-color-scheme: dark)");
let draftRequest=Promise.resolve();
let state, card, exam, page="Smart Review", filter="", timer, pending, busy=false, examOpened=0;
const h=value=>String(value??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
const pct=value=>value==null?"—":Math.round(100*value)+"%";
const when=value=>value?new Date(value).toLocaleString([],{dateStyle:"medium",timeStyle:"short"}):"—";
const label=key=>state.skills.find(skill=>skill.id===key)?.title??key;
const opts=(values,selected="")=>values.map(([id,name])=>`<option value="${h(id)}" ${id===selected?"selected":""}>${h(name)}</option>`).join("");
function math(text) {
  return String(text??"").split("$").map((part,i)=>i%2 && window.katex
    ? katex.renderToString(part,{throwOnError:false,strict:"ignore"}) : h(part)).join("");
}
async function api(path,data,method="POST") {
  const res=await fetch("/api/"+path,data===undefined?{}:{method,headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  const obj=await res.json().catch(()=>({}));
  if(!res.ok) throw Error(obj.error||"The local app could not complete this action.");
  return obj;
}
function message(text) {
  clearTimeout(timer); toast.textContent=text;
  timer=setTimeout(()=>toast.textContent="",4200);
}
async function run(callback) {
  if(busy) return;
  busy=true;
  main.inert=true;
  main.setAttribute("aria-busy","true");
  try { await draftRequest; await callback(); } catch(error) { message(error.message); }
  finally {
    main.inert=false;
    main.removeAttribute("aria-busy");
    busy=false;
  }
}
function showModal(html) {
  dialog.innerHTML=html;
  if(!dialog.open) dialog.showModal();
}
function theme() {
  const chosen=state?.settings.theme||"system";
  document.documentElement.dataset.theme=chosen==="system"?(themeQuery.matches?"dark":"light"):chosen;
}
themeQuery.addEventListener("change",theme);
function navUpdate() {
  nav.innerHTML='<div class="nav-label">Study</div>'+modes.map((mode,i)=>navButton(mode,icons[i])).join("")+
    '<div class="nav-label">Progress</div>'+views.slice(0,2).map((mode,i)=>navButton(mode,icons[i+modes.length])).join("");
  document.querySelector("[data-page=Settings]").toggleAttribute("aria-current",page==="Settings");
  document.querySelector("#crumb").textContent=(modes.includes(page)?"Study":"Workspace")+" / "+page;
  document.querySelector("#daily").textContent=Math.round(state.today_seconds/60)+" / "+state.settings.minutes+" min";
  const progress=document.querySelector("#progress");
  progress.max=state.settings.minutes; progress.value=state.today_seconds/60;
  theme();
}
function navButton(mode,icon) {
  return `<button class="nav-item" data-page="${mode}" ${mode===page?"aria-current='page'":""}><span aria-hidden="true">${icon}</span>${mode}</button>`;
}
async function refresh() {
  state=await api("status"); card=state.card; exam=state.exam; navUpdate();
}
function title(name,caption="",action="") {
  return `<div class="hero"><div><h1>${h(name)}</h1>${caption?"<p>"+h(caption)+"</p>":""}</div>${action}</div>`;
}
function assurance(selected,disabled=false) {
  return `<fieldset class="confidence" ${disabled?"disabled":""}>
    <legend>How confident are you in your answer?</legend><div class="row">
    ${[["confident","Confident"],["unsure","Unsure"],["unable","Unable to solve"]].map(([id,name])=>
      `<label><input type="radio" name="confidence" value="${id}" ${selected===id?"checked":""}><span>${name}</span></label>`).join("")}
    </div></fieldset>`;
}
function entry(part,i,value="",disabled=false) {
  const attrs=disabled?"disabled":"";
  if(part.options.length) return `<div role="group" aria-label="Answer options">
    ${part.options.map((option,index)=>`<label class="choice"><input name="part${i}" type="radio" data-answer="${i}" value="${h(option)}" ${value===option?"checked":""} ${attrs}><strong>${String.fromCharCode(65+index)}.</strong><span>${math(option)}</span></label>`).join("")}
    </div>`;
  return `<label class="block" for="answer${i}">${part.manual?"Your justification":"Your answer (optional)"}</label>
    <input id="answer${i}" data-answer="${i}" maxlength="800" autocomplete="off" placeholder="${h(part.placeholder)}" value="${h(value)}" ${attrs}>`;
}
function proposed(obj,value) {
  if(!value || obj.correct==null) return "";
  return `<p class="feedback ${obj.correct?"":"wrong"}">${obj.correct?"Your entry is correct.":"Your entry differs from the answer."}</p>`;
}
function isReasoningSkill(key) {
  return key.startsWith("quick_")||key.startsWith("step_");
}
function solution(obj,value) {
  return `${proposed(obj,value)}<div class="solution-answer">${math(obj.answer)}</div>
    <details class="details" ${isReasoningSkill(obj.skill)?"open":""}><summary>Worked solution</summary><ol>${obj.steps.map(step=>`<li>${math(step)}</li>`).join("")}</ol>
    <h3>Principle</h3><p>${math(obj.principle)}</p>${obj.mistake?`<h3>Common mistake</h3><p>${math(obj.mistake)}</p>`:""}</details>`;
}
function modeOptions() {
  if(page==="Assignment Practice") {
    const assignments=Array.from({length:6},(_,i)=>["assignment:"+(i+1),"Assignment "+(i+1)]);
    const counts=[11,12,10,7,11,10];
    const problems=counts.flatMap((count,i)=>Array.from({length:count},(_,q)=>["problem:"+(100*(i+1)+q+1),"Assignment "+(i+1)+" · Problem "+(q+1)]));
    return `<select id="topicFilter" aria-label="Assignment or problem"><option value="">All assignments</option><optgroup label="Assignments">${opts(assignments,filter)}</optgroup><optgroup label="Specific problems">${opts(problems,filter)}</optgroup></select>`;
  }
  const topics=state.topics.map(name=>[name,name]);
  const skills=state.skills.map(skill=>[skill.id,skill.title]);
  const chapters=[1,2,3,4,5,6,7,10].map(n=>["chapter:"+n,"Chapter "+n]);
  return `<select id="topicFilter" aria-label="Practice topic or skill"><option value="">All topics</option>
      <optgroup label="Topics">${opts(topics,filter)}</optgroup><optgroup label="Chapters">${opts(chapters,filter)}</optgroup><optgroup label="Skills">${opts(skills,filter)}</optgroup></select>`;
}
function practice() {
  const descriptions={"Smart Review":"Mixed practice based on retention, gaps, and exam relevance.",
    "Learn New Material":"Start with untested skills in prerequisite order.",
    "Topic Practice":"Choose the material you want to practice.",
    "Weakness Review":"Work on missed concepts and prerequisite gaps.",
    "Rapid Review":"Practice definitions, conceptual traps, and short questions.",
    "Concept Checks":"Reinforce key definitions and recognize examples in seconds.",
    "Method Practice":"Choose the next step or diagnose a mistake without doing the full calculation.",
    "Assignment Practice":"Work through the 61 source problems from Assignments 1–6, with exact answers and explanations."};
  let html=title(page,descriptions[page]);
  if(page==="Topic Practice"||page==="Assignment Practice") html+=`<div class="skill-filter">${modeOptions()}</div>`;
  if(!card) {
    main.innerHTML=html+`<section class="panel"><p>${page==="Learn New Material"?"Every active skill in this mode has a direct attempt.":"No questions are available for this selection."}</p></section>`;
    return;
  }
  const skill=state.skills.find(item=>item.id===card.spec.key);
  const isMethod=card.spec.key.startsWith("step_");
  const isConcept=isReasoningSkill(card.spec.key);
  const showSkill=card.revealed||(page!=="Smart Review"&&!isConcept);
  const parts=card.parts.map((p,i)=>`<section class="part">
    ${card.parts.length>1?`<h3>Part ${i+1}</h3>`:""}
    <div class="prompt">${math(p.prompt)}</div>
    ${entry(p,i,card.answers[i],card.revealed)}
    ${card.revealed?solution(card.solutions[i],card.answers[i]):""}
    </section>`).join("");
  const aids=card.equation_text.length||card.hint_text.some(row=>row.length);
  const assistance=aids?`<div class="extras">
    ${card.equation_text.length?`<div class="details"><strong>Relevant equations</strong>${card.equation_text.map(x=>`<p>${math(x)}</p>`).join("")}</div>`:""}
    ${card.hint_text.some(row=>row.length)?`<div class="details"><strong>Hints</strong>${card.hint_text.map((row,i)=>
      `${card.parts.length>1?`<h3>Part ${i+1}</h3>`:""}<ol>${row.map(x=>`<li>${math(x)}</li>`).join("")}</ol>`).join("")}</div>`:""}</div>`:"";
  html+=`<article class="panel question"><div class="meta"><strong>${showSkill?h(skill.title):isMethod?"Problem-solving steps":isConcept?"Core concepts":"Mixed review"}</strong><span class="pill">${isMethod?"Method practice · "+card.spec.level+" / 5":isConcept?"Concept check":"Difficulty "+card.spec.level+" / 5"}</span></div>
    <div class="question-body">${card.intro?`<div class="prompt">${math(card.intro)}</div>`:""}${parts}
    <details class="details" ${card.scratch?"open":""}><summary>Scratch work</summary>
      <label class="block" for="scratch">Notes</label><textarea id="scratch" maxlength="12000" ${card.revealed?"readonly":""}>${h(card.scratch)}</textarea>
    </details></div>
    ${assistance}
    <div class="actions spread"><div class="row">
    ${!card.revealed?`<button data-card-action="equations" ${card.equations?"disabled":""}>Reveal Relevant Equations</button>
       <button data-card-action="hint" ${card.hints>=3?"disabled":""}>Hint ${card.hints?card.hints+"/3":""}</button>`:""}
    </div><button class="ghost" id="report">Report Problem</button></div></article>`;
  if(!card.revealed) html+=`<section class="panel">${assurance(card.confidence)}
    <div class="row spread"><button class="primary" data-card-action="reveal">Reveal Answer</button><button id="newCard" class="ghost">Skip question</button></div></section>`;
  else html+=ratingPanel(skill);
  main.innerHTML=html;
}
function ratingPanel(skill) {
  const tag=card.confidence==="confident"?"Confident":"Unsure";
  const rateOptions=[["correct",tag+" & Correct"],["wrong",tag+" & Wrong"],["partial","Partially correct"],["skip","Leave unrated"]];
  return `<section class="panel"><h2>Record your result</h2>
    <p class="muted">${card.confidence==="unable"?"Unable to solve":tag} · ${card.hints||card.equations?"Assisted":"Independent"} · ${card.seconds}s</p>
    ${card.confidence==="unable"?"":card.parts.map((_,i)=>{
      const correct=card.solutions[i].correct;
      return `<label class="block" for="rate${i}">${card.parts.length===1?"Result":"Part "+(i+1)}</label>
        <select data-rate id="rate${i}">${opts([["","Choose a rating"],...rateOptions],correct==null?"":correct?"correct":"wrong")}</select>`;
    }).join("")}
    ${card.gaps.length?`<label class="block" for="gap">What specifically blocked you? (optional)</label>
      <select id="gap">${opts([["","Choose a prerequisite"],...card.gaps.map(key=>[key,label(key)])])}</select>`:""}
    <p class="muted">${h(skill.section)} · ${h(card.source)} · Seed ${card.spec.seed}</p>
    <button id="rate" class="primary">Save and continue</button></section>`;
}
function currentEntries(count) {
  return Array.from({length:count},(_,i)=>{
    const matches=[...main.querySelectorAll(`[data-answer="${i}"]`)];
    return matches[0]?.type==="radio"?matches.find(x=>x.checked)?.value||"":matches[0]?.value||"";
  });
}
function autosave(callback) {
  if(busy) return;
  draftRequest=draftRequest.then(callback).catch(error=>message(error.message));
}
function draft() {
  return {answers:currentEntries(card.parts.length),scratch:document.querySelector("#scratch")?.value??"",
    confidence:document.querySelector("[name=confidence]:checked")?.value??null};
}
async function newCard(replace=false,skill=null) {
  clearTimeout(pending);
  const result=await api("card/new",{mode:page,filter,replace,skill});
  card=result.empty?null:result;
  if(card?.revealed&&card.mode!==page) page=card.mode;
}
async function action(type,extras={}) {
  clearTimeout(pending);
  const data=card.revealed?{}:draft();
  const result=await api("card/action",{id:card.id,action:type,...data,...extras});
  if(type!=="report" && type!=="save" && !result.revealed) result.confidence=data.confidence;
  card=result;
  practice();
  if(type==="reveal") document.querySelector(".solution-answer")?.scrollIntoView({block:"nearest"});
}
async function switchPage(name) {
  clearTimeout(pending);
  if(modes.includes(page)&&page!=="Exam Simulation"&&card&&!card.revealed&&main.querySelector(".question"))
    await api("card/action",{id:card.id,action:"save",...draft()});
  if(page==="Exam Simulation"&&exam&&!exam.submitted&&main.querySelector(".exam-map")) await saveExam(exam.index,false);
  const previous=page;
  page=name;
  if(name!==previous) filter="";
  await refresh();
  if(modes.includes(name)&&name!=="Exam Simulation") {
    const replace=name!==previous&&card?.mode!==name;
    if(card?.revealed&&replace) {page=card.mode;message("Save your revealed review before changing modes.");}
    if(!card||replace) await newCard(replace);
  }
  render();
}
function render() {
  navUpdate();
  if(page==="Exam Simulation") examination();
  else if(page==="Mastery") mastery();
  else if(page==="History") history();
  else if(page==="Settings") settings();
  else practice();
}


function examination() {
  if(!exam) {
    main.innerHTML=title("Exam Simulation","Cumulative multiple-choice practice under timed conditions.")+`<section class="panel"><h2>Choose a sample format</h2>
      <div class="row"><button class="primary" data-exam-start="33">33 questions · 150 min</button><button data-exam-start="44">44 questions · 120 min</button></div>
      <p class="muted">One mark per question. Feedback is available after submission.</p></section>`;
    return;
  }
  const i=exam.index, item=exam.cards[i], response=exam.responses[i]||{};
  const answered=Object.values(exam.responses).filter(r=>r.answers.every(Boolean)).length;
  const correct=j=>exam.solutions?.[j].every(p=>p.correct);
  const subtitle=exam.submitted?"Score "+exam.score+" / "+exam.cards.length:answered+" / "+exam.cards.length+" answered";
  main.innerHTML=title("Exam Simulation",subtitle,
    exam.submitted?`<div class="row"><button data-exam-start="33">New 33-question exam</button><button data-exam-start="44">New 44-question exam</button></div>`:'<span class="pill exam-clock" id="examClock"></span>')+
    `<div class="exam-map" aria-label="Exam questions">${exam.cards.map((_,j)=>`<button data-exam-go="${j}" ${i===j?"aria-current='true'":""} class="${
      exam.submitted?(correct(j)?"answered":"wrong"):(exam.responses[j]?.answers.every(Boolean)?"answered":"")
    }" aria-label="Question ${j+1}">${j+1}</button>`).join("")}</div>
    <article class="panel question"><div class="meta"><strong>Question ${i+1} of ${exam.cards.length}</strong></div>
    <div class="question-body">${item.intro?`<p class="prompt">${math(item.intro)}</p>`:""}
    ${item.parts.map((part,j)=>`<div class="part"><div class="prompt">${math(exam.submitted?part.prompt:part.prompt.replace(" Justify your choice.",""))}</div>
      ${entry(part,j,response.answers?.[j],!!exam.submitted)}
      ${exam.submitted?solution(exam.solutions[i][j],response.answers?.[j]):""}</div>`).join("")}
    ${exam.submitted?`<p class="muted">${h(state.skills.find(skill=>skill.id===item.spec.key).source)} · Seed ${item.spec.seed}</p>`:assurance(response.confidence)}
    </div><div class="actions spread"><div class="row"><button data-exam-go="${i-1}" ${i===0?"disabled":""}>Previous</button>
      <button data-exam-go="${i+1}" ${i===exam.cards.length-1?"disabled":""}>Next question</button></div>
      ${exam.submitted?"":'<button class="primary" id="submitExam">Submit Exam</button>'}</div></article>`;
  examOpened=Date.now();
  clock();
}
async function saveExam(target,submit) {
  if(exam.submitted) {exam.index=target;return;}
  const count=exam.cards[exam.index].parts.length;
  exam=await api("exam/action",{id:exam.id,index:exam.index,target,submit,
    answers:currentEntries(count),confidence:document.querySelector("[name=confidence]:checked")?.value??null,
    seconds:Math.round((Date.now()-examOpened)/1000)});
  examOpened=Date.now();
}
function clock() {
  const element=document.querySelector("#examClock");
  if(!element||!exam||exam.submitted) return;
  const elapsed=Math.floor((Date.now()-new Date(exam.start).getTime())/1000);
  const remaining=Math.max(0,exam.minutes*60-elapsed);
  element.textContent=`${Math.floor(remaining/60)}:${String(remaining%60).padStart(2,"0")} remaining`;
  if(remaining===0&&!busy) run(async()=>{await saveExam(exam.index,true); examination(); message("Time expired. Your exam was submitted.");});
}
setInterval(clock,1000);

function mastery() {
  const stats=state.skills, due=stats.filter(x=>!x.suspended&&x.due&&new Date(x.due)<=new Date()).sort((a,b)=>a.due.localeCompare(b.due));
  const weak=stats.filter(x=>x.direct&&!x.suspended).sort((a,b)=>Number(b.focus)-Number(a.focus)||a.mastery-b.mastery);
  const line=(skill,metric)=>`<li><button class="skill-link" data-skill="${skill.id}">${h(skill.title)}</button><span>${h(metric)}</span></li>`;
  const tiles=[["Estimated mastery",pct(state.mastery)],["Direct coverage",state.tested+" / "+state.total],
    ["Estimated readiness",pct(state.readiness)],["Questions completed",state.completed],
    ["Independent accuracy",pct(state.independent)],["Assisted accuracy",pct(state.assisted)],
    ["Confident & Wrong",state.confidently_wrong],["Avg. solving time",state.avg_seconds==null?"—":state.avg_seconds+"s"]];
  main.innerHTML=title("Mastery","Readiness is a study estimate, not a predicted exam grade.")+
    `<div class="tiles">${tiles.map(([name,value])=>`<div class="tile"><strong>${h(value)}</strong><span>${h(name)}</span></div>`).join("")}</div>
    <div class="grid"><section class="panel"><h2>Review queue</h2>${due.length?`<ul class="list">${due.map(x=>line(x,x.focus?"Targeted":"Due")).join("")}</ul>`:"<p>No scheduled skills are due.</p>"}</section>
    <section class="panel"><h2>Weakest practiced skills</h2>${weak.length?`<ul class="list">${weak.slice(0,6).map(x=>line(x,pct(x.mastery))).join("")}</ul>`:"<p>Complete a review to see your weakest skills.</p>"}</section></div>
    <section class="panel"><h2>Skills and prerequisites</h2><p class="muted">${state.total-state.tested} untested · Confident-answer accuracy ${pct(state.confident_accuracy)}</p>
    ${state.topics.map(topic=>{
      const skills=stats.filter(x=>x.topic===topic);
      const practiced=skills.filter(x=>x.direct>0).length;
      const m=skills.reduce((sum,x)=>sum+x.mastery,0)/skills.length;
      return `<details class="details"><summary>${h(topic)} · ${practiced}/${skills.length} tested · ${pct(m)} mastery</summary>
      <div class="table-wrap"><table><thead><tr><th>Skill</th><th>Direct</th><th>Inferred</th><th>Retention</th></tr></thead><tbody>
      ${skills.map(x=>`<tr><td><button class="skill-link" data-skill="${x.id}">${h(x.title)}</button><small>${h(x.section)}</small></td><td>${x.direct}${x.suspended?" · Suspended":""}</td>
        <td>${x.inferred>=.01?x.inferred.toFixed(2):"—"}</td><td>${pct(x.retention)}</td></tr>`).join("")}
      </tbody></table></div></details>`;
    }).join("")}</section>`;
}
function skillDetail(key) {
  const skill=state.skills.find(item=>item.id===key);
  const linked=list=>list.length?list.map(k=>`<button class="skill-link" data-skill="${k}">${h(label(k))}</button>`).join(" · "):"None";
  const children=state.skills.filter(x=>x.prereqs.includes(key)).map(x=>x.id);
  showModal(`<h2>${h(skill.title)}</h2><p>${h(skill.reason)}</p><div class="table-wrap"><table>
    <tr><th>Mastery / retention</th><td>${pct(skill.mastery)} / ${pct(skill.retention)}</td></tr>
    <tr><th>Stability / difficulty</th><td>${skill.stability?.toFixed(2)??"—"} days / ${skill.difficulty_memory?.toFixed(2)??"—"}</td></tr>
    <tr><th>Direct performance</th><td>${skill.independent_ok}/${skill.independent} independent · ${skill.assisted_ok}/${skill.assisted} assisted</td></tr>
    <tr><th>Conceptual / computational</th><td>${skill.conceptual_ok}/${skill.conceptual} conceptual · ${skill.computational_ok}/${skill.computational} computational</td></tr>
    <tr><th>Inferred evidence</th><td>${skill.inferred.toFixed(2)}</td></tr>
    <tr><th>Last direct review</th><td>${when(skill.last_direct)}</td></tr>
    <tr><th>Next due</th><td>${when(skill.due)}</td></tr>
    <tr><th>Success / failure streak</th><td>${skill.success_streak} / ${skill.failure_streak}</td></tr>
    <tr><th>Prerequisites</th><td>${linked(skill.prereqs)}</td></tr>
    <tr><th>Needed for</th><td>${linked(children)}</td></tr>
    <tr><th>Sources</th><td>${h(skill.section)} · ${h(skill.source)}</td></tr>
    </table></div><p></p><div class="row"><button class="primary" data-practice-skill="${key}">Practice this skill</button>
    <button data-suspend="${key}">${skill.suspended?"Resume skill":"Suspend skill"}</button><button data-close>Close</button></div>`);
}
function history() {
  const daily=new Map();
  [...state.history].reverse().forEach(event=>{
    const day=new Date(event.at).toLocaleDateString();
    const data=daily.get(day)||{correct:0,total:0};
    data.correct+=event.parts.filter(x=>x.outcome==="correct").length;
    data.total+=event.parts.length; daily.set(day,data);
  });
  main.innerHTML=title("History","Review your progress and revisit patterns in your results.")+
    `<div class="grid"><section class="panel"><h2>Accuracy by day</h2>
      ${daily.size?`<ul class="list">${[...daily].reverse().slice(0,14).map(([day,x])=>`<li><span>${h(day)}</span><strong>${pct(x.correct/x.total)} · ${x.correct}/${x.total}</strong></li>`).join("")}</ul>`:"<p>No completed reviews.</p>"}</section>
    <section class="panel"><h2>Exam sessions</h2>${state.exam_history.length?`<ul class="list">${state.exam_history.map(x=>`<li><span>${h(when(x.at))}</span><strong>${x.score} / ${x.total}</strong></li>`).join("")}</ul>`:"<p>No submitted exams.</p>"}</section></div>
    <section class="panel"><h2>Recent attempts</h2>${state.history.length?`<div class="table-wrap"><table><thead><tr><th>Date</th><th>Skill</th><th>Result</th><th>Conditions</th><th>Time</th></tr></thead><tbody>
      ${state.history.map(e=>`<tr><td>${h(when(e.at))}</td><td><button class="skill-link" data-skill="${e.key}">${h(label(e.key))}</button><small>Seed ${e.seed}</small></td>
       <td>${e.parts.map(x=>h(x.outcome)).join(", ")}${e.gap?`<small>Gap: ${h(label(e.gap))}</small>`:""}</td>
       <td>${h(e.confidence)} · ${e.exam_attempt?"Exam":e.equations||e.hints?[e.equations?"equations":"",e.hints?"hint "+e.hints:""].filter(Boolean).join(" + "):"Independent"}</td><td>${e.seconds}s</td></tr>`).join("")}</tbody></table></div>`:"<p>No attempts yet.</p>"}</section>
    <section class="panel"><h2>Problem reports</h2>${state.reports.length?`<ul class="list">${state.reports.map(r=>`<li><span>${h(r.reason)}<br><small>${h(label(r.key))} · Seed ${r.seed}</small></span><span>${h(when(r.at))}</span></li>`).join("")}</ul>`:"<p>No saved reports.</p>"}</section>`;
}
function settings() {
  const set=state.settings;
  main.innerHTML=title("Settings","Set your exam date, retention target, and daily study time.")+
    `<form class="panel" id="preferences"><div class="grid"><div><label class="block" for="examDate">Final exam date</label>
    <input id="examDate" name="exam_date" type="date" value="${h(set.exam_date)}"></div><div><label class="block" for="minutes">Minutes available per day</label>
    <input id="minutes" name="minutes" type="number" min="5" max="480" required value="${set.minutes}"></div>
    <div><label class="block" for="retention">Target retention (%)</label><input id="retention" name="retention" type="number" min="70" max="97" required value="${Math.round(set.retention*100)}"></div>
    <div><label class="block" for="theme">Appearance</label><select id="theme" name="theme">${opts([["system","System"],["light","Light"],["dark","Dark"]],set.theme)}</select></div></div>
    <p></p><button class="primary">Save settings</button></form>
    <section class="panel"><h2>Study progress backup</h2><div class="row"><a href="/api/export" download>Export progress</a>
    <button id="import">Import progress</button><input id="file" type="file" accept=".json,application/json" hidden></div></section>`;
}


document.addEventListener("click",event=>{
  const el=event.target.closest("button");
  if(!el) return;
  const {page:name,cardAction,examStart,examGo,skill,practiceSkill,suspend}=el.dataset;
  if(name) run(()=>switchPage(name));
  else if(cardAction) run(async()=>{
    if(cardAction==="reveal"&&!draft().confidence) {message("Choose a confidence level first.");return;}
    await action(cardAction);
  });
  else if(el.id==="newCard") run(async()=>{await newCard(true); practice();});
  else if(el.id==="rate") run(async()=>{
    const ratings=card.confidence==="unable"?card.parts.map(()=>"wrong"):[...main.querySelectorAll("[data-rate]")].map(x=>x.value);
    if(ratings.some(x=>!x)) {message("Choose a result for each part.");return;}
    await api("card/rate",{id:card.id,ratings,gap:document.querySelector("#gap")?.value||null});
    await refresh(); await newCard(); practice();
    message("Review saved.");
  });
  else if(el.id==="report") showModal(`<form id="problemReport"><h2>Report a problem</h2>
    <p>Saved on this computer with seed ${card.spec.seed}.</p><label class="block" for="reason">What went wrong?</label>
    <textarea id="reason" required maxlength="1200"></textarea><p></p><div class="row"><button class="primary">Save report</button>
    <button type="button" data-close>Cancel</button></div></form>`);
  else if(el.id==="keyboard") showModal(`<h2>Keyboard shortcuts</h2><ul>
    <li><kbd>1</kbd> Confident · <kbd>2</kbd> Unsure · <kbd>3</kbd> Unable to solve</li>
    <li><kbd>E</kbd> Reveal relevant equations</li><li><kbd>H</kbd> Next hint</li>
    <li><kbd>R</kbd> Reveal answer</li><li><kbd>N</kbd> Save and continue after rating</li>
    </ul><button data-close>Close</button>`);
  else if(el.hasAttribute("data-close")) dialog.close();
  else if(skill) skillDetail(skill);
  else if(practiceSkill) run(async()=>{
    dialog.close(); page="Topic Practice";filter=practiceSkill;
    await refresh();await newCard(true,practiceSkill);render();
  });
  else if(suspend) run(async()=>{
    const p=state.skills.find(x=>x.id===suspend);
    await api("skill",{key:suspend,suspended:!p.suspended});await refresh();mastery();skillDetail(suspend);
  });
  else if(examStart) run(async()=>{exam=await api("exam/new",{profile:examStart});examination();});
  else if(examGo!=null) run(async()=>{clearTimeout(pending);await saveExam(Number(examGo),false);examination();});
  else if(el.id==="submitExam") {
    showModal(`<h2>Submit this exam?</h2><p>Any unanswered questions will receive zero marks.</p>
    <div class="row"><button id="confirmExam" class="primary">Submit Exam</button><button data-close>Keep working</button></div>`);
  } else if(el.id==="confirmExam") run(async()=>{
    dialog.close();clearTimeout(pending);await saveExam(exam.index,true);examination();message("Exam submitted.");
  });
  else if(el.id==="import") document.querySelector("#file").click();
  else if(el.id==="confirmImport") run(async()=>{
    if(!stagedImport) return;
    await api("import",stagedImport);stagedImport=null;dialog.close();await refresh();settings();message("Progress restored.");
  });
});
let stagedImport=null;
document.addEventListener("change",event=>{
  if(event.target.id==="topicFilter") {
    filter=event.target.value;
    run(async()=>{await newCard(true);practice();});
  } else if(event.target.id==="file"&&event.target.files[0]) {
    run(async()=>{
      stagedImport=JSON.parse(await event.target.files[0].text());
      event.target.value="";
      showModal('<h2>Restore a progress backup?</h2><p>This replaces your current progress and settings. You can export a copy first.</p><div class="row"><button id="confirmImport" class="primary">Restore progress</button><button data-close>Cancel</button></div>');
    });
  }
});
document.addEventListener("input",event=>{
  if(!main.contains(event.target) || !event.target.matches("[data-answer],#scratch,[name=confidence]")) return;
  clearTimeout(pending);
  if(page==="Exam Simulation"&&exam&&!exam.submitted) {
    pending=setTimeout(()=>autosave(()=>saveExam(exam.index,false)),350);
  } else if(card&&!card.revealed) {
    const data=draft();
    pending=setTimeout(()=>autosave(()=>api("card/action",{id:card.id,action:"save",...data})),350);
  }
});
document.addEventListener("submit",event=>{
  event.preventDefault();
  if(event.target.id==="preferences") run(async()=>{
    const values=Object.fromEntries(new FormData(event.target));
    values.retention=Number(values.retention)/100;
    state.settings=await api("settings",values);navUpdate();message("Settings saved.");
  });
  if(event.target.id==="problemReport") run(async()=>{
    const reason=document.querySelector("#reason").value;
    await api("card/action",{id:card.id,action:"report",reason});dialog.close();message("Problem report saved.");
  });
});
document.addEventListener("keydown",event=>{
  if(event.ctrlKey||event.altKey||event.metaKey||event.repeat||dialog.open||event.target.matches("input,textarea,select,button,a")) return;
  if(!modes.includes(page)||page==="Exam Simulation") return;
  const key=event.key.toLowerCase();
  if(["1","2","3"].includes(key)) {
    const value={1:"confident",2:"unsure",3:"unable"}[key];
    document.querySelector(`[name=confidence][value=${value}]:enabled`)?.click();
  }
  const actionKey={e:"equations",h:"hint",r:"reveal"}[key];
  if(actionKey) document.querySelector(`[data-card-action=${actionKey}]:enabled`)?.click();
  if(key==="n") document.querySelector("#rate")?.click();
});
run(async()=>{await refresh(); if(card) page=card.mode;else await newCard();render();});
