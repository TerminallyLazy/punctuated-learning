'use strict';
const D=JSON.parse(document.querySelector('#data').textContent);
const $=id=>document.getElementById(id);
const esc=v=>String(v).replace(/[&<>"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const label=s=>esc(s.replaceAll('_',' '));
const keys=Object.keys(D.cases), last=D.revisions.length-1;
const name=(i)=>D.revisions[i].tag;
const short=i=>D.revisions[i].sha.slice(0,7);
const host=()=>$('host').value;
const row=(key,i)=>D.cases[key].states[key==='host'?host():'fixed'][i];
const nearest=(key,i)=>D.revisions.map((_,index)=>index).filter(j=>row(key,j)).sort((a,b)=>Math.abs(a-i)-Math.abs(b-i)||a-b)[0];
let key='stop_cutoff', index=24;
function advance(dir){
 for(let j=index+dir;j>=0&&j<=last;j+=dir)if(row(key,j))return j;
 return index;
}
const stateWord=b=>b?'Passed':'Failed';
const badge=b=>'<span class="tag '+(b?'pass':'fail')+'">'+(b?'✓ Passed':'× Failed')+'</span>';
const htmlCode=s=>'<code>'+esc(s)+'</code>';
function switchPage(view){
 for(const btn of document.querySelectorAll('button[data-view]')){
  const on=btn.dataset.view===view;
  btn.setAttribute('aria-pressed',String(on));$(btn.dataset.view).hidden=!on;
 }
 if(view==='history')center();
}
function center(){
 const box=$('scroll'), cell=box.querySelector('.selected');
 if(!cell||box.scrollWidth===box.clientWidth)return;
 const sticky=box.querySelector('.rowname').clientWidth;
 const delta=cell.getBoundingClientRect().x-box.getBoundingClientRect().x;
 if(delta<sticky+5||delta>box.clientWidth-cell.clientWidth-5)
    box.scrollLeft+=delta-(box.clientWidth+sticky-cell.clientWidth)/2;
}
function matrix(){
 const labels=D.revisions.map((r,i)=>'<div class="col '+(i===index?'chosen':'')+'" title="'+esc(r.sha)+'">'+r.tag+'</div>').join('');
 const lines=keys.map(k=>{
  const item=D.cases[k];
  const heading='<button class="rowname '+(k===key?'chosen':'')+'" data-key="'+k+'">'+item.short+'<small>'+item.ref+'</small></button>';
  const tiles=D.revisions.map((r,i)=>{
   const x=row(k,i), chosen=k===key&&index===i, caption=item.short+', '+r.caption+' '+short(i)+', '+(x?stateWord(x.ok):'untested')+(k==='host'?', a0lite '+host():'');
   const cls=(x?(x.ok?'pass':'fail'):'na')+(chosen?' selected':'')+(i===20?' line-start':'');
   return '<button class="tile '+cls+'" data-key="'+k+'" data-index="'+i+'" aria-label="'+esc(caption)+'" title="'+esc(caption)+'" aria-pressed="'+chosen+'" tabindex="'+(chosen?'0':'-1')+'" '+(!x?'disabled':'')+'>'+(x?x.ok?'✓':'×':'·')+'</button>';
  }).join('');
  return heading+tiles;
 }).join('');
 $('matrix').innerHTML='<div class="lab">Check / change</div>'+labels+lines;
 center();
}
function select(k,i,focus=false){
 key=k; index=nearest(key,Math.max(0,Math.min(last,i)));
 matrix(); detail();
 if(focus)$('matrix').querySelector('.selected').focus({preventScroll:true});
}
function detail(){
 showHistory(key);
 const info=D.cases[key], x=row(key,index), r=D.revisions[index];
 const available=D.revisions.map((_,i)=>i).filter(i=>row(key,i));
 const other=available.filter(i=>row(key,i).ok!==x.ok).sort((a,b)=>Math.abs(a-index)-Math.abs(b-index))[0];
 const chronology=other===undefined?'':(other<index?'Earlier contrast':'Later contrast');
 const pickOther=other===undefined?'':'<button class="jump" data-pick="'+key+':'+other+'">'+chronology+' · '+short(other)+' →</button>';
 const provenance=key==='stop_cutoff'?'The same controlled test ran twice on each local build. See the Safety stop tab for the sequence.':key==='guide_version'?'The version check compared the guide with the two compiled CLIs.':info.basis==='controlled_test'?'In follow-up tests we varied individual routines. Open Pick a test to compare explanations.':'The explanation comes from <a href="'+esc(info.url)+'" target="_blank" rel="noopener noreferrer">PR #'+info.pr+'</a>.';
 const extra=(key==='host'?' · a0lite '+esc(host()):'')+(x.calls!=null?' · '+x.calls+' provider call'+(x.calls===1?'':'s'):'');
 const tag=r.caption;
 const note=key==='host'&&index===17&&host()==='0.10.1'?'This success applied to a0lite 0.10.1. At this same commit the other two tested hosts failed before the model call.':info.lesson;
 const first=available[0], end=available[available.length-1];
 $('detail').innerHTML=
 '<div class="test"><span class="over">Selected observation</span><h2>'+esc(info.title)+'</h2>'+
 '<div class="measure">'+badge(x.ok)+'<span>'+esc(tag)+'</span>'+htmlCode(short(index))+'<span>v'+esc(r.version)+extra+'</span></div>'+
 '<p class="small">'+esc(info.tried)+'</p><div class="note '+(x.ok?'':'warm')+'" style="margin-top:13px"><strong>What happened</strong><p>'+esc(x.ok?info.after:info.before)+'</p></div>'+
 '<div class="line" style="margin-top:13px"><div class="actions"><button class="button" data-prev '+(index===first?'disabled':'')+' aria-label="Previous tested revision">← Previous</button><button class="button" data-next '+(index===end?'disabled':'')+' aria-label="Next tested revision">Next →</button></div>'+pickOther+'</div></div>'+
 '<div class="focus"><span class="over">Latest explanation · '+label(info.basis)+'</span><p>'+esc(info.why)+'</p>'+
 '<span class="over">What to verify next</span><p>'+esc(note)+'</p><div class="small">'+provenance+' The selected result was measured locally.</div>'+
 '<details><summary>Inspect the evidence</summary><div class="compact">Commit <span class="data">'+esc(r.sha)+'</span></div>'+
 (key==='host'?'<div class="compact">Host <span class="data">'+esc(D.hosts[host()])+'</span></div>':'')+
 '<p class="compact">Observation '+htmlCode(x.measure)+' · '+esc(x.origin)+'</p><p class="compact">Evidence digest <span class="data">'+esc(x.hash)+'</span></p>'+
 '<h4>Files in the current watch list</h4><ul class="inputlist">'+info.watch.map(p=>'<li>'+htmlCode(p)+'</li>').join('')+'</ul></details></div>';
}
$('matrix').addEventListener('click',e=>{
 const b=e.target.closest('[data-key]');if(!b||b.disabled)return;
 const k=b.dataset.key;select(k,b.dataset.index===undefined?D.cases[k].pivot:Number(b.dataset.index),true);
});
$('matrix').addEventListener('keydown',e=>{
 if(!e.target.matches('.tile'))return;
 const i=keys.indexOf(key);
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(e.key))return;
 e.preventDefault();
 if(e.key==='ArrowUp'||e.key==='ArrowDown')select(keys[Math.max(0,Math.min(keys.length-1,i+(e.key==='ArrowUp'?-1:1)))],index,true);
 else select(key,e.key==='Home'?0:e.key==='End'?last:advance(e.key==='ArrowLeft'?-1:1),true);
});
document.addEventListener('click',e=>{
 const target=e.target.closest('button');if(!target||target.disabled)return;
 if(target.dataset.view)switchPage(target.dataset.view);
 if(target.dataset.pick){
    const [k,i]=target.dataset.pick.split(':'); if(k==='host')$('host').value='0.11.3';
    switchPage('history');select(k,Number(i),true);$('matrix').scrollIntoView({block:'nearest'});
 }
 if(target.hasAttribute('data-prev')||target.hasAttribute('data-next')){
    const forward=target.hasAttribute('data-next');select(key,advance(forward?1:-1));
    const b=$('detail').querySelector(forward?'[data-next]':'[data-prev]');
    if(b&&!b.disabled)b.focus({preventScroll:true});
 }
 if(target.dataset.step!==undefined)showStep(Number(target.dataset.step));
 if(target.dataset.phase!==undefined)phase(Number(target.dataset.phase));
});
$('host').addEventListener('change',()=>select('host',key==='host'?index:17));
function table(headers,rows,hi=-1){
 return '<div class="tabular"><table><thead><tr>'+headers.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map((r,i)=>'<tr'+(i===hi?' class="important"':'')+'>'+r.map((x,j)=>j?'<td>'+esc(x)+'</td>':'<th scope="row">'+esc(x)+'</th>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function bars(rows){
 return '<div class="bars">'+rows.map(([label,n,den])=>'<div class="bar"><span>'+esc(label)+'</span><span class="track" aria-hidden="true"><i style="width:'+(100*n/den)+'%"></i></span><span>'+n+' / '+den+'</span></div>').join('')+'</div>';
}

function change(){
 const steps=D.stress.steps;
 const scores=D.scores;
 const labels={repeat:'Repeat the old result',commit:'Check every new commit',files:'Watch selected files',files_host:'Watch files and host',replay_all:'Recheck every result'};
 const rows=Object.entries(labels).map(([key,desc])=>[desc,scores[key].paused_changes,scores[key].stale_reuse,scores[key].paused_stable,scores[key].reused_stable]);
 $('change').innerHTML='<article class="sheet"><span class="over">Controlled edit · separate clone</span><h2>The reader was unchanged. The note disappeared.</h2>'+
 '<p class="lead">The original watch list covered the read path. In a temporary clone, I changed how the writer stored a hyphen in the project name. Follow the four edits to see what the team learned.</p>'+
 '<div class="steps">'+steps.map((s,i)=>'<button data-step="'+i+'" aria-pressed="false"><span class="step">0'+(i+1)+'</span>'+esc(s.name)+'</button>').join('')+'</div><div id="stepbody" aria-live="polite"></div></article>'+
 '<article class="sheet"><span class="over">Where the watch list looked better than it was</span><h2>Nine changed outcomes in 120 comparisons</h2>'+
 '<p class="lead">The initial replay used 121 measurements. Each edge compared one neighboring code revision or one host upgrade. These cases were chosen from known fixes. They share code and are statistically dependent.</p>'+
 table(['Reuse rule','Changes paused','Changes missed','Unchanged but paused','Unchanged and reused'],rows,3)+
 '<p class="small" style="margin-top:15px">Watching files and the host caught all nine changes in this panel. It also stopped 44 unchanged results. The controlled write-side edit above shows why even that result cannot certify a watch list. The default pilot requires the exact tested revision.</p></article>';
 showStep(2);
}
function showStep(i){
 const item=D.stress.steps[i];
 const notes=[
  'The documentation edit left the result unchanged. Exact matching still required a retest. The optional watch rule would have reused the earlier evidence.',
  'The comment changed a watched file. Both rules paused. Testing again confirmed that the note still reached the later workflow.',
  'The writer saved an underscore where the reader expected a hyphen. The optional rule would have reused the old result. The new check failed. Comparing the revisions suggested remember.rs as a missing dependency. A second test with that file included reproduced the failure.',
  'The expanded watch list caught the restoration immediately. The note returned when the writer stopped changing the label. The experiment also checked that the decoy project stayed hidden.'
 ];
 document.querySelectorAll('[data-step]').forEach((b,n)=>b.setAttribute('aria-pressed',String(n===i)));
 $('stepbody').innerHTML='<div class="line"><strong>'+esc(item.name)+'</strong><span class="mono">'+esc(item.revision.slice(0,7))+'</span></div>'+
 '<p class="small">'+htmlCode(item.path)+'</p>'+
 (i>=2?'<pre>'+esc((i===2?'- '+D.stress.before+'\n+ '+D.stress.after:'- '+D.stress.after+'\n+ '+D.stress.before))+'</pre>':'')+
 '<div class="states">'+[
    ['Exact commit','Paused',label(item.strict.status)],
    ['Optional watch rule',item.opt_in.used_bytes?'Would reuse':'Paused',label(item.opt_in.status)],
    ['Fresh test',item.check.ok?'Note found':'Note missing',label(item.recorded.comparison)]
 ].map(([title,v,why])=>'<div class="state"><span class="hint">'+title+'</span><b>'+v+'</b><span class="small">'+why+'</span></div>').join('')+'</div>'+
 '<div class="note '+(i===2?'warm':'')+'">'+notes[i]+'</div>'+
 '<details><summary>See the review decision</summary><p>Investigation result · '+label(item.investigation.review)+'</p><p>Proposed file · '+(item.investigation.suggested_watch.length?htmlCode(item.investigation.suggested_watch[0]):'None')+'</p><p>The new attempt supplied '+item.recorded.used_bytes+' bytes before local review and '+item.approved.used_bytes+' bytes after review. No dependency was adopted automatically.</p></details>';
}
function recovery(){
 const labels=['Original review','Change code','Stop advice','Roll back','Retry old proof','Rerun the test','Review recheck','Refile old proof'];
 $('recovery').innerHTML='<article class="sheet"><span class="over">Tree Ring testing its own memory</span><h2>Can an older result come back?</h2>'+
 '<p class="lead">Two real builds received the same sequence of operations on a disposable lesson. Both passed the rollback test. Only the second build rejected the old measurement when it was filed again after a new review.</p>'+
 '<div class="steps">'+labels.map((title,i)=>'<button data-phase="'+i+'" aria-pressed="false"><span class="step">0'+(i+1)+'</span>'+title+'</button>').join('')+'</div>'+
 '<div id="phasebody" aria-live="polite"></div></article>'+
 '<article class="sheet"><span class="over">What went wrong</span><h2>The receipt kept its original time</h2>'+
 '<p class="lead">The first build checked for a stop on the immediately preceding result. The fresh review put a new result in that position. The operator then filed the original proof again, changing only the predecessor in the draft. A second approval made the older measurement current. Reading the lesson by itself could never do that.</p>'+
 '<p class="lead">The repaired build stores the latest stop time for each lesson independently of the attempt. It checks when the test ran, even after later reviews and the removal of expired content. Both builds were exercised twice. These are controlled inputs on a local checkout.</p>'+
 '<div class="actions callout"><button class="button" data-pick="stop_cutoff:23">Inspect first build</button><button class="button" data-pick="stop_cutoff:24">Inspect repaired build</button></div></article>';
 phase(7);
}
function phase(i){
 const why=[
  'The operator measured and reviewed an initial result. A reader could now use it.',
  'A watched file changed. Returning to the old commit could restore eligibility at this point.',
  'The operator recorded a safety stop before repeating the test. The stop prevents reuse across checkouts.',
  'The recheck was interrupted. A new process returned to the original commit. Neither build released the old advice.',
  'An observation made before the stop was refused. The stop remained active.',
  'A measurement made after the stop was recorded. Its result was withheld for review.',
  'The operator approved the fresh result. It became the only current answer.',
  'The operator resubmitted the same pre-stop proof against the fresh result. The first build accepted it for another review. The repaired build refused the submission.'
 ];
 document.querySelectorAll('[data-phase]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.phase===i)));
 const sides=D.cutoff.map(({report},n)=>{
   const x=report.steps[i===7?report.steps.length-1:i];
   const caption=x.reading===null?'No advice':x.reading==='old'?'Original result':x.reading==='fresh'?'Fresh result':'Older result served again';
   const message=i===7&&n===0?'The older measurement became a candidate. The operator approved it again.':i===7?'The older measurement was refused. No second approval was available.':x.stage+'.';
   return '<div class="side '+(i===7&&n===0?'warm':'')+'"><span class="signal">'+(n?'Cutoff fix':'First stop')+' · '+esc(report.revision.slice(0,7))+'</span><h3>'+caption+'</h3>'+
    '<span class="mono">'+label(x.status)+'</span><p class="small">'+esc(message)+'</p></div>';
 }).join('');
 $('phasebody').innerHTML='<div class="two">'+sides+'</div><p class="lead">'+esc(why[i])+'</p>';
}
function readerLab(){
 const methods={no_record:'No record',current_only:'Current only',compact_pair:'Both results',quote:'Requested time'};
 const incidents={stop_cutoff:'Safety stop',guide_version:'Guide'};
 const choices=['stop_cutoff','guide_version'].flatMap(c=>['past','current','reason','action','scope'].map(k=>c+'/'+k));
 const title=key=>incidents[key.split('/')[0]]+' · '+key.split('/')[1];
 $('reader').insertAdjacentHTML('afterbegin',
  '<article class="sheet"><span class="over">Inspect a recorded answer · local a0lite reader</span>'+
  '<div class="line"><h2>Did the reader pick the right time?</h2><label class="select">Question <select id="qselect">'+
  choices.map(k=>'<option value="'+k+'">'+esc(title(k))+'</option>').join('')+'</select></label></div>'+
  '<p class="lead" id="qtext"></p><div class="steps">'+Object.entries(methods).map(([k,name])=>'<button data-condition="'+k+'" aria-pressed="false">'+name+'</button>').join('')+'</div>'+
  '<div id="answers" aria-live="polite"></div>'+
  '<p class="small callout">Each answer comes from a recorded one-token choice. The three orders rotate the reference answer through A, B and C. We tested the requested time after seeing the mistake and only on questions labelled current or past. A disabled choice has no run.</p></article>');
 let arm='compact_pair';
 function display(){
    const key=$('qselect').value;
    const item=D.cards[key];
    $('qtext').textContent=item.question;
    if(!item.conditions[arm])arm='compact_pair';
    document.querySelectorAll('[data-condition]').forEach(btn=>{
        btn.disabled=!item.conditions[btn.dataset.condition];
        btn.setAttribute('aria-pressed',String(btn.dataset.condition===arm));
    });
    const x=item.conditions[arm], answers=x.rotations;
    const score=answers.filter(r=>r.correct).length;
    const tableRows=answers.slice().sort((a,b)=>a.target.localeCompare(b.target)).map(r=>[r.target,r.output||'∅',r.answer,r.tokens]);
    $('answers').innerHTML='<div class="two"><div class="note quoted"><strong>Evidence shown</strong><p>'+esc(x.evidence)+'</p></div>'+
        '<div><div class="note '+(score===3?'':'warm')+'"><strong>'+score+' / 3 correct</strong><p>Reference answer · '+esc(item.answer)+'</p></div>'+
        table(['Key','Chose','Selected answer','Tokens'],tableRows)+
        '<p class="small callout">The case title and question were present in all conditions. Tokens count the full input to the reader.</p></div></div>';
 }
 $('qselect').addEventListener('change',display);
 document.querySelectorAll('[data-condition]').forEach(btn=>btn.addEventListener('click',()=>{arm=btn.dataset.condition;display()}));
 display();
}
function quotationLab(){
 const summary=D.quotation, discovery=D.fresh;
 const field=x=>({observed:'Observation',tried:'Procedure',why:'Explanation'})[x]||'No field';
 const outcome=q=>q.chosen===q.wanted?(q.chosen?'Match':'Unsupported'):(q.chosen?'Wrong field':'Declined');
 const answer=q=>q.response||'No quote returned.';
 const option=(q,i)=>'<option value="'+i+'">'+String(i+1).padStart(2,'0')+' · '+esc(D.cases[q.case].short)+' · '+outcome(q)+'</option>';
 $('reader').firstElementChild.insertAdjacentHTML('afterend',
  '<article class="sheet" id="verbatim"><span class="over">A new checkout · a wrong answer</span><h2>'+esc(discovery.question)+'</h2>'+
  '<div class="two"><div class="note warm"><strong>Incorrect free response</strong><p>'+esc(discovery.free.model_answer)+'</p></div>'+
  '<div class="note"><strong>Checked observation · two runs</strong><p>'+esc(discovery.direct.quotes[0].quote)+'</p></div></div>'+
  '<p class="lead">The reader reversed the result. We replaced free answers with a choice of fields. On this same question it declined to pick one. A direct lookup returned the observation above without a model call.</p>'+
  '<p class="small callout">This discovery case prompted the change. It is separate from the 40 follow-up questions below. The test used a fresh installation and a different ledger.</p></article>'+
  '<article class="sheet" id="selections"><span class="over">40 questions · one token to select a field</span>'+
  '<div class="line"><h2>Did it choose the right evidence?</h2><label class="select">Question <select id="fieldselect">'+D.questions.map(option).join('')+'</select></label></div>'+
  '<p class="lead">On '+summary.answerable+' answerable questions the reader picked '+summary.requested+' requested fields, chose '+summary.wrong_field+' other fields and declined '+summary.missed+'. It declined all four unrelated questions. All '+summary.shown_quotes+' quotations matched the source text. Repeating the questions in reverse order produced the same selections.</p>'+
  '<div id="fieldresult" aria-live="polite"></div>'+
  '<p class="small callout">The caller chose the time. The reader could select an observation, procedure, explanation or no field. The viewer compares the primary field with the label fixed before the run. The live command also includes the observation alongside a procedure or explanation.</p></article>');
 function display(){
  const q=D.questions[Number($('fieldselect').value)], bad=q.wanted!==q.chosen;
  const detail=(name,what,txt)=>'<strong>'+esc(name)+' · '+field(what)+'</strong><p>'+esc(txt)+'</p>'+(what==='why'?'<small>Basis · '+label(q.basis)+'</small>':'');
  $('fieldresult').innerHTML='<h4>'+esc(D.cases[q.case].title)+' · '+esc(q.time)+' · '+esc(q.revision.slice(0,7))+'</h4>'+
    '<p class="lead" id="fieldquestion">'+esc(q.question)+'</p><div class="two">'+
    '<div class="note quoted" id="fieldref">'+detail('Requested',q.wanted,q.reference||'Outside the record.')+'</div>'+
    '<div class="note quoted '+(bad?'warm':'')+'" id="fieldanswer">'+detail(outcome(q),q.chosen,answer(q))+'</div></div>';
 }
 $('fieldselect').addEventListener('change',display);
 $('fieldselect').value=String(D.questions.findIndex(q=>q.chosen&&q.chosen!==q.wanted));
 display();
}
function showHistory(k){
 const seq=D.episodes[k];
 const chosen=seq.at(-1).contrast;
 const names=Object.fromEntries(Object.entries(D.hosts).map(([v,sha])=>[sha,v]));
 const rows=seq.map((x,i)=>[i+1,x.revision.slice(0,7),names[x.host]||'—',x.measurement.replaceAll('_',' '),x.outcome,
    i===seq.length-1?'Latest review':x.id===chosen?'Chosen contrast':x.stopped_at?'Suspended':'Historical']);
 $('chronology').innerHTML='<span class="over">Team history · '+esc(D.cases[k].short)+'</span>'+
    '<h2>'+rows.length+' saved attempts</h2>'+
    '<p class="lead">The team kept selected attempts in this order. The larger grid also includes repeatable tests that were never saved as team lessons. An earlier recommendation cannot become current by appearing here.</p>'+
    table(['Order','Commit','a0lite','Measurement','Result','At this snapshot'],rows,rows.length-1)+
    '<div class="line sep"><h3>Inspect a saved attempt</h3><label class="select">Attempt <select id="attempt">'+seq.map((x,i)=>'<option value="'+i+'">'+(i+1)+' · '+esc(x.revision.slice(0,7))+' · '+esc(x.outcome)+'</option>').join('')+'</select></label></div>'+
    '<div id="trialtext" aria-live="polite"></div>';
 const input=$('attempt');input.value=String(rows.length-1);
 function paint(){
    const a=seq[Number(input.value)], t=D.descriptions[a.id];
    $('trialtext').innerHTML='<div class="two"><div><h4>What the team tried</h4><p>'+esc(t.tried)+'</p><h4>What happened</h4><p>'+esc(t.observed)+'</p></div>'+
     '<div><h4>Explanation then · '+label(a.basis)+'</h4><p>'+esc(t.why||'Unknown')+'</p><h4>Source</h4><span class="mono">'+esc(t.source)+'</span></div></div>'+
     '<details><summary>Times and evidence identifiers</summary><p class="small">Times refer to the replay or test run. The original pull requests can be much older. Some historical results share the time the batch ended.</p>'+
     [['Observed',a.observed_at],['Recorded',a.recorded_at],['Reviewed',a.reviewed_at||'No review recorded'],['Stopped',a.stopped_at||'No stop on this attempt'],['Contributor',a.contributor],['Attempt',a.id],['Receipt',t.receipt],['Check digest',a.probe]].map(([name,data])=>'<div>'+name+' <span class="mono">'+esc(data)+'</span></div>').join('')+'</details>';
 }
 input.addEventListener('change',paint);
 paint();
}

function study(){
 const s=D.reading;
 const r=s.balanced;
 const initial=s.initial;
 const current=D.compare.current_only,pair=r.compact_pair,none=r.no_record;
 const modeNames={no_record:'No record',current_only:'Current only',full_packet:'Full JSON',compact_pair:'Compact pair'};
 const labels=['no_record','current_only','full_packet','compact_pair'];
 const fields=['Current outcome','Past outcome','Boundary case','Reported reason'];
 const match=D.routes,t=D.focus;
 const inc=D.incidents,methods=['no_record','current_only','compact_pair'];
 const localLabels={'guide_version':'Guide','stop_cutoff':'Safety stop'};
 const items=Object.keys(inc.no_record.items);
 $('reader').innerHTML='<article class="sheet"><span class="over">Local Qwen2.5 1.5B · a0lite 0.19.0</span><h2>When did the earlier result help?</h2>'+
 '<p class="lead">Adding one earlier failure improved four answers. All four asked about the past. Seeing the current record alone produced the same three losses against the no-record baseline as seeing both records.</p>'+
 '<div class="two sep"><div><h3>Correct in all three positions</h3>'+bars([['No record',none.robust,32],['Current only',current.robust,32],['Compact pair',pair.robust,32]])+
 '<p class="small">Eight cases and four questions each. An answer had to be right in every order for the question to count here.</p></div>'+
 '<div><h3>Correct individual choices</h3>'+bars([['No record',none.correct,96],['Current only',current.correct,96],['Compact pair',pair.correct,96]])+'<p class="small">Against no evidence, the compact pair corrected '+r.gains+' choices and spoiled '+r.losses+'. The same 32 questions appeared in three orders.</p></div></div>'+
 table(['Question type','No record','Current only','Compact pair'],fields.map((f,i)=>[f+' / 24',none.kinds[i],current.kinds[i],pair.kinds[i]]).concat([['Mean prompt tokens',none.tokens,current.tokens,pair.tokens]]))+
 '<p class="small callout">Every choice used a fresh tool-free session with one output token. The current-only comparison was added after review using the same cases and answer orders. The current explanation may still discuss the old problem. The operator chose the case.</p>'+
 '<p class="small">A repeat shuffled all '+D.replication.choices+' prompts together and used the same CPU settings throughout. '+D.replication.response_changes+' responses and '+D.replication.prompt_length_changes+' prompt lengths changed. The repeat adds no new questions.</p></article>'+
 '<article class="sheet"><span class="over">Follow-up · 16 time-specific questions</span><h2>Let the caller name the time</h2><p class="lead">The reader got '+t.quote.past+' of 24 historical choices right when given only the requested observation, up from '+t.compact_pair.past+' with both results. The count for current questions stayed at '+t.quote.current+' of 24.</p>'+
 table(['Evidence','Correct / 48','All orders / 16','Mean prompt tokens'],[['Compact pair',t.compact_pair.correct,t.compact_pair.robust,t.compact_pair.tokens],['Selected quotation',t.quote.correct,t.quote.robust,t.quote.tokens]])+
 '<p class="small callout">The caller supplied the time label after the full evidence check. Both length and content changed. This test cannot establish that the model can infer which time a question means.</p></article>'+
 '<article class="sheet"><span class="over">New questions about our own two failures</span><h2>Can the reader apply the lesson?</h2><p class="lead">These two cases were outside the original eight. Each has five questions, including a next action and a limit on what the evidence supports. All three conditions ran in a single shuffled sequence.</p>'+
 table(['Evidence shown','All orders / 10','Correct / 30','Mean prompt tokens'],methods.map(a=>[modeNames[a],inc[a].robust,inc[a].correct,inc[a].tokens]))+
 '<details><summary>Compare all ten questions by answer position</summary>'+table(['Question','No record / 3','Current only / 3','Pair / 3'],items.map(k=>[localLabels[k.split('/')[0]]+' · '+k.split('/')[1], ...methods.map(a=>inc[a].items[k])]))+'</details>'+
 '<p class="small callout">In the four time-specific questions, the pair scored 9/12. The later quotation scored 12/12. The three gains came from the first safety implementation. These are related choices from two incidents, one author and one small model. They measure comprehension of supplied evidence. They do not measure autonomous repair or performance on unseen repositories.</p></article>'+
 '<article class="sheet"><span class="over">First run · seven cases</span><h2>What counted as correct?</h2><p class="lead">The original scorer required one exact letter. Some replies included the option text. The original score is preserved next to a count of the leading selections, added after seeing the answers.</p>'+
 table(['Evidence shown','Exact letter / 28','Selected option / 28','Mean prompt tokens'],labels.map(k=>[modeNames[k],initial[k].exact,initial[k].leading,initial[k].tokens]))+
 '<p class="small callout">The compact pair keeps the current finding, a reviewed historical contrast, reasons, sources and current guidance. The full receipt identities remain in the ledger.</p></article>'+
 '<article class="sheet"><span class="over">Finding the right test</span><h2>Search can suggest the wrong lesson</h2><p class="lead">The ten-case catalog uses public test descriptions. Forty questions have a known case. Twelve unrelated questions test whether the system stays silent.</p>'+
 table(['Search','Top match / 40','Correct suggestions','Wrong suggestions','No suggestion','False matches / 12'],[['words','Words'],['semantic','MiniLM'],['combined','Combined']].map(([k,l])=>[l,match[k].top_correct,match[k].right,match[k].wrong||0,match[k].abstain,match[k].false_suggestion]))+
 '<p class="small callout">A request about an unrelated search plugin suggested the host check in all three modes. The caller selects the case explicitly. Search has no authority to release a result.</p></article>';
}
function operate(){
 const steps=D.delivery.turns;
 $('operate').innerHTML='<article class="sheet"><span class="over">Workspace commands</span><h2>Inspect the live pilot</h2><p class="lead">This page contains a historical snapshot. To check the current branch, run these read-only commands in the prepared Cloud workspace. The companion checks Git and the ledger again on every call.</p>'+
 '<pre>python3 -B /workspace/lessons/live.py list\npython3 -B /workspace/lessons/live.py show stop_cutoff\npython3 -B /workspace/lessons/live.py show stop_cutoff --time past --field observed\npython3 -B /workspace/lessons/live.py show inferred_project --time current --field why\npython3 -B /workspace/lessons/live.py show guide_version</pre>'+
 '<h4>Find a possible test, then check it separately</h4><pre>echo "Finder metadata beside receipts" | python3 -B /workspace/lessons/live.py find --semantic\npython3 -B /workspace/lessons/live.py show finder</pre>'+
 '<h4>Let a fresh a0lite reader choose a field</h4><pre>echo "Did startup permit a link named .DS_Store?" | python3 -B /workspace/lessons/live.py ask finder\necho "What prevented another import of the old measurement?" | python3 -B /workspace/lessons/live.py ask stop_cutoff</pre>'+
 '<p class="small">The model can decline or choose an irrelevant field. Use show with an explicit field for a direct quotation without a model call.</p>'+
 '<p class="small" style="margin-top:15px">These shortcuts require the prepared workspace. The accompanying reproduction guide covers another machine. Local statements are evidence, never permission to execute a command.</p></article>'+
 '<article class="sheet"><span class="over">Handoff in a disposable clone</span><h2>Only two of 14 requests reached the provider</h2><p class="lead">The local provider counted requests on a real Finder metadata check. Every withheld or malformed result delivered zero bytes. The three malformed envelopes were controlled test inputs.</p>'+
 table(['Request','Reader status','Model calls','Evidence bytes'],steps.map(s=>[s.stage,s.status.replaceAll('_',' '),s.provider_requests,s.bytes]))+
 '<p class="small" style="margin-top:15px">The table shows the field selector. Its request counts matched two earlier free-response runs. A new read can withhold a withdrawn source. It cannot erase external copies, saved conversations or earlier summaries.</p></article>'+
 '<article class="sheet"><span class="over">The point of delivery · separate timing experiment</span><h2>How late can the team stop a request?</h2>'+
 '<p class="lead">In this fixture the full prompt needed '+D.inflight[2].prompt_tokens+' tokens. With one more token reserved for field selection, a limit of '+D.inflight[1].limit+' blocked the request. A limit of '+D.inflight[2].limit+' let it through.</p>'+
 table(['Timing','Decision','Calls','Evidence bytes','Answer shown'],D.inflight.map(t=>[t.stage,t.status.replaceAll('_',' '),t.requests,t.evidence_bytes,t.shown?'Yes':'No']),5)+
 '<p class="small callout">When the operator stopped the lesson between the two reads, no request left the wrapper. When the local provider had already parsed the evidence, it finished generating. The wrapper discarded the reply. A later call received no evidence.</p></article>'+
 '<article class="sheet"><span class="over">Local timing · warm build</span><h2>What does a recheck cost?</h2>'+
 table(['Operation','Median ms','Fastest ms','Slowest ms'],[['recall_one','One checked read'],['scan_ten','Scan ten lessons'],['check_one','Rerun Finder check'],['check_eight','Rerun eight checks']].map(([id,title])=>[title,D.costs[id].median,Math.min(...D.costs[id].milliseconds),Math.max(...D.costs[id].milliseconds)]))+
 '<p class="small callout">Five measurements per operation on this workspace. Rechecks include the warm Cargo invocation and the test. They exclude operator review and model generation. The eight-check batch includes one scripted host turn.</p></article>'+
 '<article class="sheet"><span class="over">Limits of the rehearsal</span><h2>The operator owns the release decision</h2>'+
 '<p class="lead">The contributor and reviewer labels identify one local Codex operator. No independent review or release is implied. The pilot uses a separate SQLite database, 30-day review and 90-day expiry for these examples. Nothing starts automatically. Production sharing would require authenticated users, scoped writes and an independent review process.</p></article>';
}
$('figures').innerHTML=[[D.entries,'attempts'],[keys.length,'lessons'],[D.revisions.length,'revisions']].map(([num,unit])=>'<div><strong>'+num+'</strong>'+unit+'</div>').join('');
$('footcommit').textContent=short(last);
matrix();detail();recovery();change();study();readerLab();quotationLab();operate();


function exercise(){
 const study=D.selection;
 const items=study.items;
 const order=['scanner','cleanup','worker','chat','omitted','override'];
 const names=['Finder · scanner','Finder · cleanup','Plugin · worker flag','Plugin · local field','Writer · missing name','Writer · supplied name'];
 const arms={none:'No record',prior:'Prior explanation',revised:'Revised explanation'};
 const options={status:'Status',startup:'Startup',link:'Link',reply:'Reply',old:'Proof 0.10.1',new:'Proof 0.19.0',implicit:'Omitted label',explicit:'Explicit label',decoy:'Other project'};
 const intro='<article class="sheet"><span class="over">Six proposed edits · before running the tests</span>'+
 '<div class="line"><h2>Which check would you run first?</h2><label class="select">Edit <select id="editselect">'+order.map((k,i)=>'<option value="'+k+'">'+names[i]+'</option>').join('')+'</select></label></div>'+
 '<p class="lead">You have time for one check. Pick one, then see what happened on a temporary copy of Tree Ring Memory. Your choice stays on this page.</p>'+
 '<div class="example"><span class="over">Proposed change</span><strong id="proposal"></strong></div>'+
 '<div id="choices" class="steps three"></div><div id="chosenresult" aria-live="polite"></div>'+
 '<div id="comparewhy" class="sep"></div></article>';
 const rollup=Object.entries(arms).map(([k,name])=>[name,study.arms[k].robust+' / 6',study.arms[k].catches+' / 18',study.arms[k].mean_tokens]);
 const diff=study.matched.prior_to_revised;
 const itemTable=order.map((k,i)=>[names[i],...Object.keys(arms).map(a=>items[k].by_arm[a].catches+' / 3')]);
 const hits=D.host_routes.filter(r=>r[4]&&!r[5]);
 $('exercise').innerHTML=intro+
 '<article class="sheet"><span class="over">Tool-free a0lite readers · recorded decisions</span><h2>Did the revised explanation help?</h2>'+
 '<p class="lead">Before the edits were built, a fresh reader made each choice three times with the option order rotated. All tests passed on the base. We then ran every check twice on its modified build. A choice counted if that check failed both times.</p>'+
 table(['Reader evidence','Edits caught in all positions','Choices that caught the edit','Mean prompt tokens'],rollup,2)+
 '<p class="callout">The revision gained '+diff.gains+' choices and lost '+diff.losses+' against the earlier explanation. These are repeated decisions on six intentional edits from three familiar parts of one repository.</p>'+
 table(['Proposed edit','No record','Prior','Revised'],itemTable)+
 '<p class="small callout">Choosing the best fixed option in each family after seeing the results would catch '+study.best_fixed_edits+' edits. Running all three checks caught '+study.all_three_edits+' of six. The test menu was chosen by the author and the checks can have different costs. A model answer has no permission to skip required tests or release code.</p></article>'+
 '<article class="sheet"><span class="over">A seventh change · a smaller suite</span><h2>One more edit broke the shortcut</h2>'+
 '<p class="lead">The two project checks that caught the first two writer errors used an omitted label and an unrelated note. Neither needed the explicit-label control. Then we made a different edit. Only supplied labels changed hyphens into underscores.</p>'+
 table(['Tested build','Reduced pair','All three','Earlier inferred test','Earlier explicit test','Ledger comparison'], D.coverage.map(([name,...v])=>[name,...v.slice(0,4).map(ok=>ok?'Passed':'Failed'),v.at(-1)]),2)+
 '<p class="small callout">The explicitly named note was stored under Willow_A and missed in Willow-A. The inferred note returned. The unrelated note stayed hidden. The existing explicit test caught this, too. A test with no recent failures can still protect a distinct condition.</p>'+
 '<p class="small">Each revision withheld prior advice until a new test and local review. During the failure, the operator released a caution. On restoration the verified failure became a historical contrast. This extra edit was designed to test the omission and does not estimate its frequency.</p></article>'+
 '<article class="sheet" id="handover"><span class="over">Rehearsal · fresh recipients</span><h2>What reached the next agent?</h2>'+
 '<p class="lead">We repeated the writer change in a separate clone. Four builds established the facts. We tested the restoration again and reviewed the explanation separately. Choose what to retrieve.</p>'+
 '<div class="steps" id="handoverfields"></div><div id="handed" aria-live="polite"></div>'+
 '<p class="small callout">The optional reader was asked “'+esc(D.rehearsal.question)+'” It declined to choose a field. Direct lookup returned the exact explanation. A later stop withheld the next request with '+D.rehearsal.blocked.model_calls+' model calls and '+D.rehearsal.blocked.context_bytes+' evidence bytes.</p>'+
 '<p class="small">These are historical quotes from a temporary ledger. Run <code>python3 -B rehearse.py</code> in the downloaded folder to verify the sequence.</p></article>'+
 '<article class="sheet"><span class="over">Why the explanation changed · Finder</span><h2>Status and startup can disagree</h2>'+
 '<p class="lead">On the #78 base, we swapped three routines between #77 and #78. With regular Finder metadata, the preflight scanner controlled status. Single-adapter cleanup controlled startup. Each row repeated twice. Startup refused the symlink in all eight.</p>'+
 table(['Scanner','Per-adapter','All receipts','Status','Startup'],D.finder_routes.map(([a,b,c,s,ok])=>[...[a,b,c].map(x=>x?'#78':'#77'),s==='active'?'Active':'Awaiting proof',ok?'Passed':'Failed']))+'</article>'+
 '<article class="sheet"><span class="over">Why the explanation changed · a0lite</span><h2>A reply can hide missing memory</h2>'+
 '<p class="lead">In '+hits.length+' of '+D.host_routes.length+' plugin configurations, the scripted provider replied and the Global layer was absent. The combinations below restore direct access to the old field while retaining the broad exception handler. These were deliberate changes in isolated copies.</p>'+
 table(['Tree Ring base','a0lite','Provider calls','Global receipt'],hits.map(([rev,version,compat,broad,count,proof])=>[rev,version,count,proof?'Present':'Missing']))+
 '<details><summary>Show all 24 configurations</summary>'+table(['Base','Host','Field access','Handler','Calls','Receipt'],D.host_routes.map(([rev,v,c,b,n,ok])=>[rev,v,c?'Compatible':'Direct',b?'Broad':'Narrow',n,ok?'Present':'Missing']))+'</details></article>';
 const selector=$('editselect');
 const stages={procedure:'What we tried',earlier:'What failed',current:'What worked',reason:'Why it changed'};
 $('handoverfields').innerHTML=Object.keys(stages).map(k=>'<button data-handover="'+k+'" aria-pressed="false">'+stages[k]+'</button>').join('');
 function provide(field){
   const item=D.rehearsal[field];
   const title=field==='earlier'?'Earlier observation only':field==='reason'?'Explanation · controlled test':'Restored build';
   $('handed').innerHTML='<div class="note quoted '+(field==='earlier'?'warm':'')+'"><strong>'+title+'</strong><p>'+esc(item.quote)+'</p><small>Commit '+esc(item.revision.slice(0,10))+' · Trial '+esc(item.id.slice(0,12))+'</small></div>';
   document.querySelectorAll('[data-handover]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.handover===field)));
 }
 document.querySelectorAll('[data-handover]').forEach(b=>b.addEventListener('click',()=>provide(b.dataset.handover)));
 provide('earlier');
 function picked(id){
   const test=items[selector.value], caught=test.detectors.includes(id);
   document.querySelectorAll('[data-option]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.option===id)));
   const outcomes=Object.entries(arms).map(([arm,name])=>{
     const v=test.by_arm[arm];return [name,...v.choices.map(c=>options[c]||'Invalid'),v.catches+' / 3'];
   });
   const detected=test.detectors.map(k=>options[k]).join(', ')||'None';
   $('chosenresult').innerHTML='<div class="note '+(caught?'':'warm')+'"><span class="signal">'+(caught?'Caught the regression':'Missed the regression')+'</span><p class="lead">'+
      esc(options[id])+' passed on the base and '+(caught?'failed':'still passed')+' on the edit. The detecting check was <strong>'+esc(detected)+'</strong>.</p></div>'+
      '<h4>What each reader chose</h4>'+table(['Evidence','Order 1','Order 2','Order 3','Caught'],outcomes,2);
 }
 function refresh(){
   const test=items[selector.value];
   const rec=D.cases[test.case];
   $('proposal').textContent=test.proposal;
   $('choices').innerHTML=Object.entries(study.options[test.case]).map(([k,desc])=>'<button data-option="'+k+'" aria-pressed="false"><span class="step">'+esc(options[k])+'</span>'+esc(desc)+'</button>').join('');
   $('chosenresult').innerHTML='';
   $('comparewhy').innerHTML='<h3>What changed in team memory</h3><p class="small">The latest observation stayed the same. The team repeated it and reviewed a new explanation and recommendation.</p>'+
    '<div class="two" style="margin-top:14px"><div class="side"><span class="over">Prior · source report</span><p>'+esc(rec.earlier_reason)+'</p><p class="small">'+esc(rec.earlier_guidance)+'</p></div>'+
    '<div class="side" style="background:var(--fog)"><span class="over">Revised · controlled test</span><p>'+esc(rec.why)+'</p><p class="small">'+esc(rec.lesson)+'</p></div></div>';
 }
 $('choices').addEventListener('click',e=>{const elm=e.target.closest('[data-option]');if(elm)picked(elm.dataset.option);});
 selector.addEventListener('change',refresh);
 refresh();
}
exercise();

function reviewTiming(){
 const c=D.cadence, variants=D.ranking;
 const policies={immediate:'Every revision',periodic:'Every fourth',triggered:'Triggered'};
 const descriptions={
  immediate:'Spend the slot immediately.',
  periodic:'Save slots and spend every fourth revision.',
  triggered:'Spend when two or more checks have new alerts, or after four revisions.'
 };
 const pretty=s=>s.includes('@')?'a0lite '+s.split('@')[1]:D.cases[s].short;
 const series=items=>items.map(pretty).join(' · ')||'None';
 const tick=i=>i===20?'T':'#'+(i+59);
 const value=x=>Number(x.mean.toFixed(2));
 let mode='triggered', current=18;
 $('cadence').innerHTML='<article class="sheet"><span class="over">Replay · 20 check slots · 8 changed results</span>'+
  '<div class="line"><h2>When should the team recheck?</h2><label class="select">Priority <select id="ranking"><option value="age">Least recently checked</option><option value="first">First recheck priority</option></select></label></div>'+
  '<p class="lead">Each revision funds one check. A team can save slots and spend several together. Old advice stays unavailable. Try changing the schedule, then give newly enrolled checks priority.</p>'+
  '<div class="steps three">'+Object.keys(policies).map(k=>'<button data-schedule="'+k+'" aria-pressed="false"><span class="step">'+policies[k]+'</span>'+descriptions[k]+'</button>').join('')+'</div>'+
  '<div id="budgetline"></div><div class="rechecks" id="rechecks" role="group" aria-label="Checks per revision"></div>'+
  '<p class="small">Each bar shows the checks spent on one revision in tie order zero. Pick a bar to inspect that revision. T is the local timeline branch.</p>'+
  '<div id="whichchecks" aria-live="polite"></div></article>'+
  '<article class="sheet"><span class="over">Same history · 256 tie orders</span><h2>Who waited for an answer?</h2><div id="policyavg"></div>'+
  '<p class="small callout">These are averages over different ways of settling ties on one history. Delay adds up the revisions that each changed result went unverified, including the end of the window. The two affected plugin hosts count separately. The allowance assumes equal costs and instant review.</p></article>'+
  '<article class="sheet"><span class="over">Pressure test · one hypothetical change at a time</span><h2>Which checks lost a slot?</h2><div id="prioritycost"></div>'+
  '<p class="small callout">For each of 112 opportunities, suppose a result changed there and stayed changed while file alerts remained the same. A later check could detect it. These are hypothetical opportunities, separate from the eight measured changes. There is no assumed probability for any one of them.</p></article>'+
  '<article class="sheet"><span class="over">What counts as a signal</span><h2>Keep the stop independent</h2>'+
  '<p class="lead">Each check receives a baseline when it joins. The planner sees changes to watched files. It never sees the next result. Both rankings put pending alerts first. The original ranking chooses the least recently checked. The follow-up gives a stream its first recheck before repeats.</p>'+
  '<p class="small callout">This replay excludes eight comparisons between hosts on the same source revision. It measures time to repeat a test. It supplies no authority to reuse an unchecked lesson or to change a model, team policy or release rule. Any safety stop takes effect immediately.</p></article>';
 function paint(){
  const first=$('ranking').value==='first';
  const example=first?variants[mode].first_example:c.seed_zero[mode];
  const chosen=example.steps[current-1];
  const costs=variants[mode].exposure;
  document.querySelectorAll('[data-schedule]').forEach(b=>b.setAttribute('aria-pressed',String(mode===b.dataset.schedule)));
  $('budgetline').innerHTML='<h4>'+policies[mode]+' · '+example.score.batches+' batches · '+example.score.used+' checks</h4>';
  $('rechecks').innerHTML=example.steps.map((a,i)=>'<button data-arrival="'+(i+1)+'" aria-pressed="'+String(current===i+1)+'" aria-label="'+tick(i+1)+', '+a.length+' checks"><em>'+a.length+'</em><i aria-hidden="true" style="height:'+a.length*8+'px"></i><b>'+tick(i+1)+'</b></button>').join('');
  const truth=c.changes.filter(x=>x.start===current).map(x=>x.stream);
  const right=truth.filter(k=>chosen.includes(k));
  const bank=current-example.steps.slice(0,current).reduce((n,v)=>n+v.length,0);
  $('whichchecks').innerHTML='<div class="two"><div class="note"><strong>'+tick(current)+' · '+esc(c.arrival_ids[current-1].slice(0,7))+'</strong><p>New alerts · '+esc(series(c.signals[current-1]))+'</p><p id="ran">Checked · '+esc(series(chosen))+'</p><p>Saved slots · '+bank+'</p></div>'+
   '<div class="note '+(truth.length>right.length?'warm':'')+'"><strong>Hidden during planning</strong><p>Changed here · '+esc(series(truth))+'</p><p>Detected immediately · '+esc(series(right))+'</p><p>Across all 20 revisions, this order found '+example.score.eventually+' of 8 changed results.</p></div></div>';
  const rows=Object.keys(policies).map(k=>{
    const m=first?variants[k].first:c.primary[k];
    return [policies[k],value(m.used),value(m.batches),value(m.same_revision),value(m.eventually),value(m.waiting)];
  });
  $('policyavg').innerHTML='<p class="lead">'+(first?'After seeing the misses, we tried giving a new check its first slot sooner. The fixed schedule now detects all eight by the end. It still takes longer to verify them.':'The three schedules all miss the same changes near the end. The older checks take priority over Finder and the new plugin hosts.')+'</p>'+
    table(['Schedule','Checks','Batches','Same revision / 8','By the end / 8','Delay'],rows,Object.keys(policies).indexOf(mode));
  $('prioritycost').innerHTML='<p class="lead">With '+policies[mode].toLowerCase()+' reviews, prioritizing first checks gained '+value(costs.gained_new)+' opportunities to see a problem in a new check. It lost '+value(costs.lost_old)+' in established checks.</p>'+
    table(['Coverage by the end','Original ranking','First recheck priority'],[
    ['Established checks',value(costs.checked_old)+' / 100',value(costs.revised_old)+' / 100'],
    ['Later checks',value(costs.checked_new)+' / 12',value(costs.revised_new)+' / 12']]);
 }
 $('ranking').addEventListener('change',paint);
 document.querySelectorAll('[data-schedule]').forEach(b=>b.addEventListener('click',()=>{ mode=b.dataset.schedule;paint(); }));
 $('rechecks').addEventListener('click',e=>{
    const b=e.target.closest('[data-arrival]');
    if(b){current=Number(b.dataset.arrival);paint();document.querySelector('[data-arrival="'+current+'"]').focus({preventScroll:true});}
 });
 paint();
}
reviewTiming();
