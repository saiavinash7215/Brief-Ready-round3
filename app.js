const requestText = document.getElementById('requestText');
const analyzeBtn = document.getElementById('analyzeBtn');
const results = document.getElementById('results');
let currentQuestions = [];
requestText.addEventListener('input', () => document.getElementById('charCount').textContent = `${requestText.value.length.toLocaleString()} / 12,000`);
document.getElementById('sampleBtn').addEventListener('click', () => {
  requestText.value = 'Build a modern shopping website quickly with payment options. We need customers to browse products and place orders.';
  requestText.dispatchEvent(new Event('input'));
  requestText.focus();
});
document.getElementById('resetBtn').addEventListener('click', () => { results.classList.add('hidden'); requestText.focus(); window.scrollTo({top:0,behavior:'smooth'}); });
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function renderItems(id, items, empty){
  const el=document.getElementById(id);
  if(!items.length){el.innerHTML=`<div class="empty-state">${escapeHtml(empty)}</div>`;return;}
  el.innerHTML=items.map(x=>`<div class="analysis-item"><strong>${escapeHtml(x.item)}</strong><p>${x.evidence?`Source: “${escapeHtml(x.evidence)}”`:escapeHtml(x.reason||'Needs confirmation.')}</p></div>`).join('');
}
function updateProgress(){
  const checks=[...document.querySelectorAll('#deliverablesList input[type=checkbox]')];
  const done=checks.filter(x=>x.checked).length;const pct=checks.length?done/checks.length*100:0;
  document.getElementById('progressBar').style.width=pct+'%';document.getElementById('progressText').textContent=`${done} of ${checks.length} completed`;
  checks.forEach(x=>x.closest('.check-row').classList.toggle('done',x.checked));
}
function showToast(message){const el=document.getElementById('toast');el.textContent=message;setTimeout(()=>{el.textContent='';},2600);}
analyzeBtn.addEventListener('click', async()=>{
  const value=requestText.value.trim();if(value.length<12){alert('Please enter a project request with at least 12 characters.');return;}
  analyzeBtn.disabled=true;analyzeBtn.innerHTML='<span>Analyzing request…</span><span>◌</span>';
  try{
    const response=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({request:value})});
    const data=await response.json();if(!response.ok)throw new Error(data.error||'Could not analyze this request.');
    document.getElementById('resultNotice').textContent=data.notice;
    document.getElementById('statsGrid').innerHTML=[['Confirmed',data.summary.confirmed_count,'#17836d'],['Unclear',data.summary.unclear_count,'#b77a19'],['Missing',data.summary.missing_count,'#c65a54'],['Questions',data.summary.question_count,'#315fbd']].map(x=>`<div class="stat"><strong style="color:${x[2]}">${x[1]}</strong><span>${x[0]}</span></div>`).join('');
    renderItems('confirmedList',data.confirmed,'No explicit requirements detected yet.');
    renderItems('unclearList',data.unclear,'No vague wording detected by the current rules.');
    renderItems('missingList',data.missing,'No obvious missing fields detected. Review with the client.');
    currentQuestions=data.questions||[];
    document.getElementById('questionsList').innerHTML=currentQuestions.length?currentQuestions.map(q=>`<div class="question"><span class="priority">${escapeHtml(q.priority)} PRIORITY</span>${escapeHtml(q.question)}</div>`).join(''):'<div class="empty-state">No questions suggested. Review the request with the client.</div>';
    document.getElementById('deliverablesList').innerHTML=data.deliverables.map((d,i)=>`<label class="check-row"><input type="checkbox" data-index="${i}"><span>${escapeHtml(d.task)}</span></label>`).join('');
    document.querySelectorAll('#deliverablesList input').forEach(x=>x.addEventListener('change',updateProgress));updateProgress();
    document.getElementById('briefEditor').value=data.brief;
    results.classList.remove('hidden');results.scrollIntoView({behavior:'smooth',block:'start'});
  }catch(err){alert(err.message);}finally{analyzeBtn.disabled=false;analyzeBtn.innerHTML='<span>Analyze request</span><span>→</span>';}
});
document.getElementById('copyQuestionsBtn').addEventListener('click',async()=>{const text=currentQuestions.map((q,i)=>`${i+1}. [${q.priority}] ${q.question}`).join('\n');if(!text){showToast('No questions to copy.');return;}try{await navigator.clipboard.writeText(text);showToast('Client questions copied.');}catch{showToast('Clipboard access unavailable in this browser.');}});
document.getElementById('copyBriefBtn').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(document.getElementById('briefEditor').value);showToast('Project brief copied.');}catch{showToast('Clipboard access unavailable in this browser.');}});
document.getElementById('downloadBriefBtn').addEventListener('click',()=>{const blob=new Blob([document.getElementById('briefEditor').value],{type:'text/plain;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='BriefReady_Project_Brief.txt';a.click();URL.revokeObjectURL(url);showToast('Brief downloaded.');});

document.getElementById('saveProjectBtn').addEventListener('click', async()=>{
  const btn=document.getElementById('saveProjectBtn');
  const original=requestText.value.trim(); const brief=document.getElementById('briefEditor').value.trim();
  if(!original || !brief){showToast('Analyze a request before saving.');return;}
  btn.disabled=true; btn.textContent='Saving…';
  try{
    const response=await fetch('/api/projects',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:original.split(/[.!?\n]/)[0].slice(0,70)||'New project',original_request:original,brief})});
    const data=await response.json(); if(!response.ok) throw new Error(data.error||'Could not save project.');
    window.location.href=data.url;
  }catch(e){showToast(e.message);btn.disabled=false;btn.textContent='Save to dashboard';}
});

document.getElementById('projectTemplate').addEventListener('change',e=>{
  const guides={
    general:'Clarify goals, target users, scope, deliverables, timeline, budget, and acceptance criteria.',
    website:'Consider required pages, responsive layouts, content ownership, integrations, accessibility, hosting, and acceptance criteria.',
    ecommerce:'Consider product catalogue, search/filter, cart, checkout, payment provider, shipping, taxes, inventory, refunds, and admin roles.',
    mobile:'Consider target platforms, user roles, key screens, offline needs, notifications, backend integrations, and release expectations.',
    internal:'Consider staff roles, workflows, permissions, reports, data sources, audit needs, and approval steps.'
  };
  document.getElementById('templateGuide').textContent=guides[e.target.value];
});

document.getElementById('uiLanguage').addEventListener('change',e=>{
  if(e.target.value==='te') showToast('తెలుగు interface preference selected. Analyzer output remains English in this build.');
  else showToast('English interface selected.');
});
