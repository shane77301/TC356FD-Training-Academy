const projector=new URLSearchParams(location.search).get('instructor')==='1'&&!location.pathname.includes('manual')

import {createClient} from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/+esm';
const db=createClient('https://wnopuxyhqyhbaltysxbp.supabase.co','sb_publishable_gUuWwCbxD_DOAOE9Fi5ISQ_3ZuVOoS4');const el=id=>document.getElementById(id), status=t=>el('authstatus').textContent=t;let me;const logo=el('departmentLogo');
const branding=db.storage.from('academy-branding');
const logoURL=branding.getPublicUrl('department-logo').data.publicUrl;
let logoVersion=0;
async function displayLogo(file){
 const version=++logoVersion;
 let src;
 try{
  if(!file){
   const response=await fetch(logoURL,{cache:'no-cache'});
   if(!response.ok)throw new Error('Logo unavailable');
   file=await response.blob()
  }
  // Keep the bundled shield unless an administrator has replaced the old stored patch.
  if(file.size===3335526 && crypto.subtle){
   const digest=await crypto.subtle.digest('SHA-256',await file.arrayBuffer());
   if(Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('')==='0e257aad125fb9a8d68fb885076ca899510305d54f159a0786f18b5249718544')return
  }
  if(version!==logoVersion)return;
  src=URL.createObjectURL(file)
 }catch{return}
 const prev=logo.src;

 logo.onload=()=>logo.style.display='block';
 logo.src=src;
 if(prev.startsWith('blob:'))URL.revokeObjectURL(prev)
}
displayLogo();
const username=()=>((el('first').value.trim()[0]||'')+el('last').value.trim()).toLowerCase().replace(/[^a-z0-9]/g,'');el('first').oninput=el('last').oninput=()=>el('username').value=username();el('register').onsubmit=async e=>{e.preventDefault();if(el('regpass').value!==el('confirm').value)return status('Passwords do not match');const email=el('regemail').value.trim().toLowerCase();const {data,error}=await db.auth.signUp({email,password:el('regpass').value,options:{data:{program:el('program').value}}});if(error)return status(error.message);if(!data.session){el('regpass').value=el('confirm').value='';return status('Check your inbox for a confirmation link, then sign in and complete your department profile. Existing members can sign in or reset their password.')}const result=await db.from('registration_profiles').insert({user_id:data.user.id,program:el("program").value,first_name:el('first').value.trim(),last_name:el('last').value.trim(),dob:el('dob').value,unit_number:el('unit').value.trim(),username:username(),email});el('regpass').value=el('confirm').value='';if(result.error)return status(result.error.message);el('register').hidden=true;dashboard()};
function line(parent,t){const p=document.createElement('p');p.textContent=t;parent.append(p)}
async function dashboard(){const {data:{user}}=await db.auth.getUser();const panel=el('memberpanel');panel.replaceChildren();el('login').hidden=!!user;el('registerToggle').hidden=!!user;el('reset').hidden=!!user;if(user){window.removeEventListener('hashchange',chooseRegistration);el('register').hidden=true}if(!user){chooseRegistration();me=null;window.academyMember?.('guest');return;}const {data:m,error}=await db.from('members').select('*').eq('id',user.id).maybeSingle();me=m;const logout=document.createElement('button');logout.textContent='Sign out';logout.onclick=async()=>{await db.auth.signOut();location.replace('./#login');location.reload()};panel.append(logout);if(error){status('Unable to load member record: '+error.message);return}if(!m){
 const {data:profile,error:profileError}=await db.from('registration_profiles').select('user_id,program,junior_approved').eq('user_id',user.id).maybeSingle();
 if(profileError)return status(profileError.message);
 if(profile?.program==='junior' && profile.junior_approved){
  const {data:key,error}=await db.rpc('junior_material_key')
  if(error||!key)return status('Unable to verify junior access. Reload to retry.')
  try{return await unlock(key,user.id,true)}catch{return status('Junior lessons unavailable. Reload to retry.')}
 }
 if(!profile){
  const form=document.createElement('form');
  const fields={};
  line(form,'Complete department registration for '+user.email);
  for(const [k,title] of [['first_name','First name'],['last_name','Last name'],['dob','Birth date'],['unit_number','Unit number'],['username','Username (letters and digits)']]){
   const label=document.createElement('label');label.textContent=title;
   const field=fields[k]=document.createElement('input');field.required=true;field.type=k==='dob'?'date':'text';label.append(field);form.append(label)
  }
  const program=el('program').parentElement.cloneNode(true);
  fields.program=program.querySelector('select');fields.program.removeAttribute('id');
  fields.program.value=user.user_metadata?.program||'';
  fields.program.disabled=fields.program.value==='junior';
  form.append(program);
  const submit=document.createElement('button');submit.textContent='Request approval';form.append(submit);
  form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;
   const input=Object.fromEntries(Object.entries(fields).map(([k,x])=>[k,x.value.trim()]));
   input.username=input.username.toLowerCase();
   const {error}=await db.from('registration_profiles').insert({...input,user_id:user.id,email:user.email.toLowerCase()});
   if(error){status(error.message);submit.disabled=false}else dashboard()
  };panel.append(form);return status('Department profile required.')
 }
}
if(!m||!m.active){status('Account awaiting department approval.');const retry=document.createElement('button');retry.textContent='Check approval';retry.onclick=()=>location.reload();panel.append(retry);return}
 const {data:key,error:issue}=await db.rpc(projector?'station_material_key':'academy_material_key')
 if(projector&&(issue||!key))return location.replace('./#memberpanel');
 if(issue||!key)return status('Unable to verify access. Reload to try again.')
 await unlock(key,user.id)
}
let recovering=location.hash.includes('type=recovery')||location.hash.includes('type=invite');function showRecovery(){recovering=true;el('account').hidden=false;el('newpass').hidden=false;el('login').hidden=true;el('registerToggle').hidden=el('register').hidden=el('reset').hidden=true;status('Choose a new password of at least 12 characters.')}db.auth.onAuthStateChange((event)=>{if(event==='PASSWORD_RECOVERY'||(recovering&&event==='SIGNED_IN'))showRecovery()});el('reset').onclick=async()=>{const email=el('email').value.trim();if(!email){status('Enter your email address first.');return}const {error}=await db.auth.resetPasswordForEmail(email,{redirectTo:location.origin+'/'});status(error?error.message:'If eligible, check your email for a password reset link.')};el('newpass').onsubmit=async e=>{e.preventDefault();const {error}=await db.auth.updateUser({password:el('newpassword').value});if(error){status(error.message);return}recovering=false;el('newpassword').value='';el('newpass').hidden=true;history.replaceState(null,'',location.pathname);dashboard()};el('login').onsubmit=async e=>{e.preventDefault();const button=el('login').querySelector('button');if(button.disabled)return;button.disabled=true;try{status('Signing in…');const {error}=await db.auth.signInWithPassword({email:el('email').value,password:el('password').value});el('password').value='';if(error)status(error.message);else {if(!location.hash)history.replaceState(null,'','#memberpanel');dashboard().catch(()=>status('Unable to open the academy. Refresh and try again.'))}}finally{button.disabled=false}};if(recovering)showRecovery();else dashboard().catch(()=>status('Unable to open the academy. Refresh and try again.'));

function unlock(hex,id,junior=false){
 if(!window.tcOpening)window.tcOpening=openAcademy(hex,id,junior).catch(error=>{
   window.tcOpening=null
   throw error
 })
 return window.tcOpening
}
async function openAcademy(hex,id,junior){
 const key=await crypto.subtle.importKey('raw',Uint8Array.from(hex.match(/../g),x=>parseInt(x,16)),'AES-GCM',false,['decrypt'])
 const decode=new TextDecoder()
 async function read(path){
   const response=await fetch((junior?'junior/':projector?'classroom/':'locked/')+path+'.bin')
   if(!response.ok)throw Error('Material unavailable')
   const bytes=new Uint8Array(await response.arrayBuffer())
   return crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12),additionalData:new TextEncoder().encode(path)},key,bytes.slice(12))
 }
 const manual=!junior&&location.pathname.includes('manual')
 const page=manual?'manual.html':'index.html'
 let html=decode.decode(await read(page))
 const urls={}
 const names=[...html.matchAll(/<script src="([^"?]+)(?:[^"]*)"/g)].map(m=>m[1])
 if(!manual&&!junior)names.push('TC356-training-sources.pdf')
 await Promise.all(names.map(async name=>{
   const content=await read(name)
   urls[name]=URL.createObjectURL(new Blob([content],{type:name.endsWith('.js')?'text/javascript':'application/pdf'}))
 }))
 html=html.replace(/<script src="([^"?]+)(?:[^"]*)"/g,(_,name)=>'<script src="'+urls[name]+'"')
 const {data:{user}}=await db.auth.getUser()
 if(user?.id!==id)return location.reload()
 window.memberClient=db
 window.tcPracticeUser=id
 window.memberFile=read
 window.referencePDF=urls['TC356-training-sources.pdf']
 if(!manual&&['#login','#register'].includes(location.hash))history.replaceState(null,'','./#memberpanel')
 document.open()
 window.lockAcademy=()=>{
   document.documentElement.hidden=true
   location.replace('./?signedout#login')
 }
 db.auth.onAuthStateChange((event,session)=>{
   if(event==='SIGNED_OUT'||session?.user.id!==id)window.lockAcademy()
 })
 let busy=false
 async function verify(){
   if(busy||document.hidden)return
   busy=true
   try{
     const {data}=await db.rpc(junior?'junior_material_key':projector?'station_material_key':'academy_material_key')
     if(data!==hex)window.lockAcademy()
   }catch{window.lockAcademy()}finally{busy=false}
 }
 window.addEventListener('pagehide',()=>document.documentElement.hidden=true)
 window.addEventListener('pageshow',async e=>{if(e.persisted)location.reload()})
 document.addEventListener('visibilitychange',verify)
 setInterval(verify,60000)
 document.write(html)
 document.close()
}
