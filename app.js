const $=id=>document.getElementById(id);
let claims=[], active=null;
const statuses=['Submitted','Under review','Awaiting information','Approved','Rejected','Closed'];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cls=s=>s.toLowerCase().replaceAll(' ','-');
const date=s=>new Intl.DateTimeFormat('en-CA',{month:'short',day:'numeric'}).format(new Date(s));
async function api(path,opts={}){const response=await fetch(path,{...opts,headers:{'Content-Type':'application/json'}});const data=await response.json();if(!response.ok)throw new Error(data.error||'Request failed');return data}
function render(){
 const open=claims.filter(c=>!['Approved','Rejected','Closed'].includes(c.status));
 const metrics=[['Total claims',claims.length,'All recorded requests'],['Action required',open.length,'Submitted, review or awaiting information'],['High priority',open.filter(c=>c.priority==='High').length,'Open, high priority'],['Closed',claims.filter(c=>c.status==='Closed').length,'Completed workflow']];
 $('metrics').innerHTML=metrics.map(([label,val,detail],i)=>`<article class="metric ${i===2?'high':''}"><small>${label}</small><strong>${val}</strong><div class="sub">${detail}</div></article>`).join('');
 const q=$('search').value.trim().toLowerCase();
 const visible=claims.filter(c=>(!q||[c.title,c.claimant,c.owner,'CL-'+String(c.id).padStart(4,'0')].some(s=>s.toLowerCase().includes(q)))&&(!$('statusfilter').value||c.status===$('statusfilter').value)&&(!$('priorityfilter').value||c.priority===$('priorityfilter').value));
 $('count').textContent=`Showing ${visible.length} of ${claims.length}`;
 $('rows').innerHTML=visible.map(c=>`<tr><td><button class="claimlink" data-id="${c.id}">${esc(c.title)}<small>CL-${String(c.id).padStart(4,'0')} · ${esc(c.claimant)}</small></button></td><td>${esc(c.category)}</td><td><span class="pill ${cls(c.priority)}">${esc(c.priority)}</span></td><td>${esc(c.owner)}</td><td><span class="pill ${cls(c.status)}">${esc(c.status)}</span></td><td>${date(c.updated_at)}</td></tr>`).join('');
 $('empty').hidden=visible.length!==0;
}
async function refresh(){claims=await api('/api/claims'); render()}
function displayError(err){$('error').hidden=false;$('error').textContent=err.message}
async function openClaim(id){
 active=await api('/api/claims/'+id);const c=active;
 $('detailid').textContent='CL-'+String(c.id).padStart(4,'0');$('detailtitle').textContent=c.title;
 $('detailinfo').innerHTML=`<div class="info"><small>${esc(c.category)} · ${esc(c.claimant)}</small><p>${esc(c.description)}</p></div>`;
 const f=$('editform');f.elements.status.innerHTML=[c.status,...c.allowed_statuses].map(s=>`<option>${esc(s)}</option>`).join('');
 f.elements.priority.value=c.priority;f.elements.owner.value=c.owner;f.elements.note.value='';f.querySelector('.formerror').textContent='';
 $('events').innerHTML=c.events.map(e=>`<li>${esc(e.message)}<small>${esc(new Date(e.created_at).toLocaleString())}</small></li>`).join('');
 if(!$('detail').open)$('detail').showModal();
}
statuses.forEach(s=>$('statusfilter').add(new Option(s,s)));
for(const id of ['search','statusfilter','priorityfilter'])$(id).addEventListener(id==='search'?'input':'change',render);
$('rows').addEventListener('click',e=>{const btn=e.target.closest('[data-id]');if(btn)openClaim(btn.dataset.id).catch(displayError)});
$('new').addEventListener('click',()=>{$('createform').reset();$('createform').querySelector('.formerror').textContent='';$('create').showModal()});
document.querySelectorAll('[data-close]').forEach(btn=>btn.onclick=()=>$(btn.dataset.close).close());
for(const [form,method,path,done] of [['createform','POST',()=>'/api/claims',()=>{$('create').close()}],['editform','PATCH',()=>'/api/claims/'+active.id,async()=>{await openClaim(active.id)}]]) {
 $(form).addEventListener('submit',async e=>{e.preventDefault();const f=e.target, b=f.querySelector('[type=submit]');b.disabled=true;f.querySelector('.formerror').textContent='';try{await api(path(),{method,body:JSON.stringify(Object.fromEntries(new FormData(f)))});await done();await refresh()}catch(err){f.querySelector('.formerror').textContent=err.message}finally{b.disabled=false}});
}
refresh().catch(displayError);
