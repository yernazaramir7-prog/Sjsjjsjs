<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>beedrop</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
:root{--bg:#0b0620;--card:#170f38;--card2:#241a52;--ac:#ffd200;--ac2:#ff8a00;--pk:#ff2d95;--cy:#00d4ff;--tx:#fff;--mu:#b3a6e8;--ok:#3dff9a;--bad:#ff5d6c;--line:rgba(190,150,255,.22)}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
body{background:radial-gradient(90% 40% at 12% -5%,rgba(255,45,149,.45),transparent 60%),radial-gradient(90% 45% at 100% 0%,rgba(0,212,255,.35),transparent 60%),var(--bg) fixed;color:var(--tx);font:15px system-ui,sans-serif;padding:0 14px 100px;min-height:100vh}
header{position:sticky;top:0;padding:12px 0 10px;display:flex;justify-content:space-between;align-items:center;gap:8px;z-index:5;background:linear-gradient(#0b0620 78%,transparent)}
.logo{font-size:20px;font-weight:900;background:linear-gradient(90deg,var(--pk),var(--ac2),var(--ac));-webkit-background-clip:text;background-clip:text;color:transparent;white-space:nowrap}
.hr{display:flex;align-items:center;gap:8px}
.bal{background:var(--card2);border:1px solid var(--line);padding:7px 12px;border-radius:22px;color:var(--ac);font-weight:800;font-size:14px;white-space:nowrap;box-shadow:0 0 16px rgba(255,210,0,.25)}
button.top{background:linear-gradient(90deg,var(--pk),#b43dff);color:#fff;padding:8px 12px;border-radius:20px;font-size:13px;box-shadow:0 0 16px rgba(255,45,149,.5)}
.ava{width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,var(--cy),#3a3df5);display:flex;align-items:center;justify-content:center;font-weight:800}
.hero{position:relative;overflow:hidden;border-radius:24px;padding:18px 16px;margin-bottom:14px;background:linear-gradient(120deg,#ff2d95,#ff8a1f 55%,#ffd200);color:#1a0838;box-shadow:0 12px 30px rgba(255,45,149,.35)}
.hero::after{content:"";position:absolute;right:-26px;top:-26px;width:130px;height:130px;border-radius:50%;background:repeating-linear-gradient(rgba(255,255,255,.55) 0 6px,transparent 6px 13px);opacity:.55}
.hero b{display:block;font-size:21px;font-weight:900;position:relative;z-index:1}.hero small{position:relative;z-index:1;font-weight:700}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:14px;margin-bottom:12px}
.case{position:relative;overflow:hidden;text-align:center;cursor:pointer;padding:24px 10px 14px;border-radius:24px;transition:transform .15s;box-shadow:0 10px 26px var(--gl);border:1px solid rgba(255,255,255,.3)}
.case::after{content:"";position:absolute;top:-40%;left:-60%;width:40%;height:180%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.38),transparent);transform:rotate(18deg);animation:sh 4s ease-in-out infinite}
@keyframes sh{0%,60%{left:-60%}100%{left:130%}}
.case:active{transform:scale(.96)}
.c0{background:linear-gradient(155deg,#ff2d95,#ff8a1f);--gl:rgba(255,45,149,.4)}
.c1{background:linear-gradient(155deg,#00d4ff,#3a3df5);--gl:rgba(0,212,255,.4)}
.c2{background:linear-gradient(155deg,#a63dff,#ff3ec9);--gl:rgba(166,61,255,.4)}
.c3{background:linear-gradient(155deg,#ff7a18,#e8004d);--gl:rgba(255,122,24,.4)}
.c4{background:linear-gradient(155deg,#00e08a,#0a7bd8);--gl:rgba(0,224,138,.4)}
.c5{background:linear-gradient(155deg,#ffd200,#ff6a00);--gl:rgba(255,210,0,.4)}
.badge{position:absolute;top:8px;left:8px;background:rgba(0,0,0,.45);padding:3px 8px;border-radius:10px;font-size:11px;font-weight:800;z-index:2}
.case .e{position:relative;z-index:1;font-size:68px;display:inline-block;filter:drop-shadow(0 8px 12px rgba(0,0,0,.45));animation:fl 3s ease-in-out infinite}
.case .n{position:relative;z-index:1;font-weight:900;font-size:17px;margin-top:6px;text-shadow:0 2px 6px rgba(0,0,0,.35)}
.case .p{position:relative;z-index:1;display:inline-block;margin-top:10px;background:#fff;color:#1a0838;font-weight:900;padding:6px 16px;border-radius:16px}
@keyframes fl{50%{transform:translateY(-6px)}}
@media (prefers-reduced-motion:reduce){.case::after,.case .e{animation:none}}
.r1{--rc:#b3a6e8;--rg:rgba(179,166,232,.2)}.r2{--rc:#00d4ff;--rg:rgba(0,212,255,.28)}
.r3{--rc:#c04dff;--rg:rgba(192,77,255,.32)}.r4{--rc:#ffd200;--rg:rgba(255,210,0,.36)}
.item{text-align:center;cursor:pointer;border-bottom:3px solid var(--rc);background:radial-gradient(circle at 50% 0%,var(--rg),transparent 70%),var(--card);outline:2px solid transparent}
.item.sel{outline-color:var(--pk)}
.item .e{font-size:38px}.item small,.mu{color:var(--mu);font-size:13px}
button{font:inherit;border:0;border-radius:14px;background:linear-gradient(90deg,var(--ac),var(--ac2));color:#1a0838;font-weight:900;padding:13px 14px;cursor:pointer}
button:active{transform:scale(.97)}
button.g{background:var(--card2);color:var(--tx);border:1px solid var(--line)}button:disabled{opacity:.4}.full{width:100%}
input{font:inherit;border:1px solid var(--line);background:#0e0828;color:var(--tx);border-radius:14px;padding:13px;width:100%;margin-bottom:8px}
nav{position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));display:flex;background:rgba(23,15,56,.95);backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:26px;padding:6px;z-index:6;box-shadow:0 0 28px rgba(255,45,149,.25)}
nav button{flex:1;background:none;color:var(--mu);font-size:11px;padding:7px 2px;font-weight:800;border-radius:20px}
nav button.on{color:#fff;background:linear-gradient(90deg,var(--pk),#b43dff)}nav span{display:block;font-size:20px}
h2{font-size:18px;margin:8px 0 10px}
.modal{position:fixed;inset:0;background:rgba(5,2,20,.82);display:none;align-items:flex-end;justify-content:center;z-index:10}
.modal.on{display:flex}.box{background:var(--card);border:1px solid var(--line);border-radius:28px 28px 0 0;padding:22px 18px calc(18px + env(safe-area-inset-bottom));width:100%;max-width:520px;max-height:88vh;overflow:auto;text-align:center;position:relative}
.box::before{content:"";display:block;width:44px;height:4px;border-radius:4px;background:var(--card2);margin:-10px auto 14px}
.roll{position:relative;overflow:hidden;background:#07031a;border-radius:16px;margin:12px 0;-webkit-mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent);mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent)}
.pin{position:absolute;left:50%;top:0;bottom:0;width:3px;background:var(--pk);box-shadow:0 0 14px var(--pk);z-index:2;transform:translateX(-50%)}
.strip{display:flex;transition:transform 4.5s cubic-bezier(.1,.7,.1,1)}
.tile{flex:0 0 96px;padding:14px 0;text-align:center;border-bottom:3px solid var(--rc);background:radial-gradient(circle at 50% 0%,var(--rg),transparent 70%)}
.tile .e{font-size:38px}.tile small{color:var(--mu)}
.big{font-size:72px;filter:drop-shadow(0 0 20px rgba(255,45,149,.6))}.pop{animation:pop .5s}
@keyframes pop{0%{transform:scale(.3);opacity:0}70%{transform:scale(1.15)}100%{transform:scale(1);opacity:1}}
.win{color:var(--ok)}.lose{color:var(--bad)}
.odds{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid #2c2258;text-align:left}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--rc);margin-right:6px}
.st{padding:3px 8px;border-radius:8px;font-size:12px;background:var(--card2)}
code{word-break:break-all;font-size:12px;color:var(--ac)}
#toast{position:fixed;top:14px;left:50%;transform:translateX(-50%);background:var(--bad);color:#000;padding:10px 16px;border-radius:14px;font-weight:700;display:none;z-index:20;max-width:90%}
.dial{position:relative;width:270px;max-width:78vw;margin:4px auto 10px}
.dial svg{width:100%;height:auto;display:block}
#arrow{transform-origin:100px 100px;transition:transform 4.5s cubic-bezier(.12,.7,.1,1)}
</style></head><body>
<div id="toast"></div>
<header><div class="logo">🌴 beedrop</div><div class="hr"><div class="bal">⭐ <span id="bal">0</span></div><button class="top" data-a="tab" data-k="wal">Пополнить</button><div class="ava" id="ava">B</div></div></header>
<div id="view"></div>
<nav id="nav"></nav>
<div class="modal" id="modal"><div class="box" id="mbox"></div></div>

<script>
const tg=(window.Telegram&&window.Telegram.WebApp)||{initData:'',ready(){},expand(){},close(){}};
try{tg.ready();tg.expand()}catch(e){}
const CUR='⭐';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rar=p=>p>=1000?'r4':p>=250?'r3':p>=50?'r2':'r1';
let S={me:null,cases:[],items:[],tab:'cases',sel:new Set(),target:null,busy:false};
const Q=new URLSearchParams(location.search);
let LT=Q.get('t')||'',LN=Q.get('n')||'';
try{if(LT){localStorage.setItem('lt',LT);localStorage.setItem('ln',LN)}else{LT=localStorage.getItem('lt')||'';LN=localStorage.getItem('ln')||''}}catch(e){}
async function api(p,body){
  const h={'X-Init-Data':tg.initData||'','Content-Type':'application/json'};
  if(LT){h['X-Login']=LT;h['X-Name']=encodeURIComponent(LN)}
  const r=await fetch('/api'+p,{method:body?'POST':'GET',headers:h,body:body?JSON.stringify(body):undefined});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||'Ошибка');return d;
}
function toast(t){const e=$('toast');e.textContent=t;e.style.display='block';setTimeout(()=>e.style.display='none',2800)}
function modal(h){$('mbox').innerHTML=h;$('modal').classList.add('on')}
function closeModal(){$('modal').classList.remove('on');S.busy=false}
async function load(){
  const [me,cases,items]=await Promise.all([api('/me'),api('/cases'),api('/items')]);
  S.me=me;S.cases=cases;S.items=items;
  S.sel=new Set([...S.sel].filter(id=>me.inventory.some(i=>i.id==id)));render();
}
const TABS=[['cases','🎁','Кейсы'],['up','⚡','Апгрейд'],['inv','🎒','Инвентарь'],['wal','⭐','Кошелёк'],['fair','🔒','Честность']];
function render(){
  $('bal').textContent=S.me.balance;
  $('ava').textContent=(String(S.me.name||'B').trim().charAt(0)||'B').toUpperCase();
  $('nav').innerHTML=TABS.map(([k,i,n])=>`<button data-a="tab" data-k="${k}" class="${S.tab===k?'on':''}"><span>${i}</span>${n}</button>`).join('');
  ({cases:vCases,up:vUp,inv:vInv,wal:vWal,fair:vFair,adm:vAdm})[S.tab]();
}
function vCases(){
  $('view').innerHTML='<div class="hero"><b>🌴 Неон-сезон</b><small>Новые кейсы: машины, яхты, острова</small></div><h2>Кейсы</h2><div class="grid">'+S.cases.map((c,i)=>`<div class="card case c${i%6}" data-a="case" data-id="${c.id}">${c.price>=1000?'<span class="badge">👑 VIP</span>':i===1?'<span class="badge">🔥 ХИТ</span>':''}<div class="e">${esc(c.emoji)}</div><div class="n">${esc(c.name)}</div><div class="p">${CUR} ${c.price}</div></div>`).join('')+'</div>';
}
function vInv(){
  const inv=S.me.inventory;
  $('view').innerHTML='<h2>Мои предметы</h2>'+(inv.length?'<div class="grid">'+inv.map(i=>`<div class="card item ${rar(i.price)}"><div class="e">${esc(i.emoji)}</div><div>${esc(i.name)}</div><small>${CUR} ${i.price}</small><button class="g full" style="margin-top:8px;padding:9px" data-a="sell" data-id="${i.id}">Продать</button></div>`).join('')+'</div>':'<div class="card mu">Подарков пока нет — откройте кейс</div>');
}
function stake(){return S.me.inventory.filter(i=>S.sel.has(i.id)).reduce((s,i)=>s+i.price,0)}
function vUp(){
  const inv=S.me.inventory,st=stake();
  const targets=S.items.filter(i=>i.price>st&&st/i.price*(1-S.me.house_edge)>=0.01);
  const tgt=S.items.find(i=>i.id==S.target&&i.price>st);
  const chance=tgt?(st/tgt.price*(1-S.me.house_edge)*100):0;
  const C=2*Math.PI*78,arc=C*chance/100;
  $('view').innerHTML=`<div class="card" style="text-align:center"><div class="dial"><svg viewBox="0 0 200 200">
   <defs><linearGradient id="gw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff2d95"/><stop offset="1" stop-color="#ffd200"/></linearGradient></defs>
   <circle cx="100" cy="100" r="92" fill="none" stroke="#3a2c78" stroke-width="1.5" stroke-dasharray="2 6"/>
   <circle cx="100" cy="100" r="78" fill="none" stroke="#241a52" stroke-width="18"/>
   <circle cx="100" cy="100" r="78" fill="none" stroke="url(#gw)" stroke-width="18" stroke-dasharray="${arc} ${C}" transform="rotate(-90 100 100)"/>
   <circle cx="100" cy="100" r="58" fill="#0e0828"/>
   <text x="100" y="96" text-anchor="middle" font-size="26" font-weight="800" fill="#ffd200">${chance.toFixed(1)}%</text>
   <text x="100" y="120" text-anchor="middle" font-size="22">${tgt?esc(tgt.emoji):'🎯'}</text>
   <g id="arrow"><polygon points="100,6 91,32 109,32" fill="#00d4ff"/></g>
  </svg></div>
  <div class="mu">Ставка ${CUR} ${st} · комиссия ${Math.round(S.me.house_edge*100)}%</div>
  <button class="full" style="margin-top:10px" data-a="upg" ${tgt?'':'disabled'}>⚡ Апгрейд</button></div>
  <h2>Ваши предметы (${S.sel.size})</h2>`+
  (inv.length?'<div class="grid">'+inv.map(i=>`<div class="card item ${rar(i.price)} ${S.sel.has(i.id)?'sel':''}" data-a="usel" data-id="${i.id}"><div class="e">${esc(i.emoji)}</div><small>${esc(i.name)} · ${i.price}</small></div>`).join('')+'</div>':'<div class="card mu">Нет предметов для апгрейда</div>')+
  `<h2>Цель</h2>`+(st?(targets.length?'<div class="grid">'+targets.map(i=>`<div class="card item ${rar(i.price)} ${tgt&&tgt.id==i.id?'sel':''}" data-a="utgt" data-id="${i.id}"><div class="e">${esc(i.emoji)}</div><small>${esc(i.name)} · ${i.price}</small></div>`).join('')+'</div>':'<div class="card mu">Нет подходящих целей</div>'):'<div class="card mu">Сначала выберите предметы</div>');
}
function vWal(){
  const m=S.me,L={pending:'⏳',approved:'✅',rejected:'❌'};
  $('view').innerHTML=`<div class="card" style="text-align:center"><h2>Пополнение ${CUR}</h2>
   <div class="mu" style="margin-bottom:10px">Пополняйте баланс звёздами прямо в чате с ботом: команда /deposit</div>
   <button class="full" data-a="dep">${CUR} Пополнить через бота</button></div>
   <div class="card"><h2>Вывод</h2>
   <input id="amt" type="number" min="1" placeholder="Сумма в ${CUR} (от 400 до 20000)">
   <input id="note" maxlength="200" placeholder="Комментарий / как с вами связаться">
   <button class="g full" data-a="req" data-k="withdraw">➖ Заявка на вывод</button>
   <div class="mu" style="margin-top:8px">Заявки обрабатывает админ вручную. При выводе сумма резервируется до решения.</div></div>
   <h2>Мои заявки</h2>`+(m.requests.length?m.requests.map(r=>`<div class="card"><b>${r.kind==='deposit'?'➕':'➖'} ${r.amount}</b> <span class="st">${L[r.status]} ${r.status}</span><div class="mu">${esc(r.note)}</div></div>`).join(''):'<div class="card mu">Заявок нет</div>');
}
function vFair(){
  const m=S.me;
  $('view').innerHTML=`<div class="card"><h2>Проверяемая честность</h2>
   <div class="mu">Хеш серверного сида (зафиксирован заранее)</div><code>${m.seed_hash}</code>
   <div class="mu" style="margin-top:10px">Ваш клиентский сид · nonce: ${m.nonce}</div>
   <input id="cs" value="${esc(m.client_seed)}" maxlength="32"><button class="g full" data-a="cseed">Сохранить сид</button>
   <button class="full" style="margin-top:8px" data-a="rot">Раскрыть сид и сменить</button>
   <div class="mu" style="margin-top:10px">Результат = HMAC-SHA256(серверный сид, «клиентский сид:nonce»), первые 13 hex-цифр / 16<sup>13</sup>. В кейсе число × сумма весов выбирает предмет (предметы по возрастанию id); в апгрейде выигрыш, если число меньше шанса. После раскрытия сида вы можете проверить все прошлые результаты.</div></div>
   <h2>Последние действия</h2>`+m.history.map(h=>{const d=h.detail;
    const t=h.kind==='case'?`📦 ${esc(d.case)} → ${esc(d.emoji)} ${esc(d.item)} · nonce ${d.nonce}`:h.kind==='upgrade'?`⚡ ${d.stake} → ${esc(d.target)} · ${d.chance}% · выпало ${d.roll}% · ${d.win?'✅':'❌'} · nonce ${d.nonce}`:h.kind==='sell'?`💰 ${esc(d.item)} +${d.price}`:h.kind==='deposit'?`⭐ пополнение +${d.stars}`:`🛠 админ ${d.delta>0?'+':''}${d.delta}`;
    return `<div class="card mu">${t}</div>`}).join('');
}
function spin(pool,win,done){
  const N=46,W=96,WI=40,tiles=[];
  for(let i=0;i<N;i++)tiles.push(i===WI?win:pool[Math.floor(Math.random()*pool.length)]);
  modal(`<div class="roll"><div class="pin"></div><div class="strip" id="strip">${tiles.map(t=>`<div class="tile ${rar(t.price)}"><div class="e">${esc(t.emoji)}</div><small>${t.price}</small></div>`).join('')}</div></div><div class="mu">Открываем…</div>`);
  const st=$('strip'),w=st.parentElement.clientWidth,off=WI*W+W/2-w/2+(Math.random()*40-20);
  setTimeout(()=>{st.style.transform=`translateX(${-off}px)`},60);
  let fin=false;const f=()=>{if(!fin){fin=true;done()}};
  st.addEventListener('transitionend',f,{once:true});setTimeout(f,5200);
}
const A={
 tab:d=>{S.tab=d.k;render()},
 case:d=>{
  const c=S.cases.find(x=>x.id==d.id);
  modal(`<div class="big">${esc(c.emoji)}</div><h2>${esc(c.name)}</h2>`+c.items.map(i=>`<div class="odds ${rar(i.price)}"><span><span class="dot"></span>${esc(i.emoji)} ${esc(i.name)} · ${CUR} ${i.price}</span><b>${i.odds}%</b></div>`).join('')+
   `<button class="full" style="margin-top:14px" data-a="open" data-id="${c.id}">Открыть за ${CUR} ${c.price}</button><button class="g full" style="margin-top:8px" data-a="close">Закрыть</button>`);
 },
 open:async d=>{
  if(S.busy)return;S.busy=true;
  try{
    const c=S.cases.find(x=>x.id==d.id),r=await api('/open',{case_id:c.id});
    spin(c.items,r.item,()=>{modal(`<div class="big pop">${esc(r.item.emoji)}</div><h2 class="win">${esc(r.item.name)}</h2><div class="mu">${CUR} ${r.item.price}</div>
     <button class="full" style="margin-top:14px" data-a="sell" data-id="${r.inv_id}" data-close="1">Продать за ${CUR} ${r.item.price}</button>
     <button class="g full" style="margin-top:8px" data-a="close">В инвентарь</button>`);load()});
  }catch(e){S.busy=false;closeModal();toast(e.message)}
 },
 close:()=>{closeModal();load()},
 sell:async d=>{await api('/sell',{inv_id:+d.id});if(d.close)closeModal();S.sel.delete(+d.id);await load()},
 usel:d=>{const id=+d.id;S.sel.has(id)?S.sel.delete(id):S.sel.add(id);S.target=null;render()},
 utgt:d=>{S.target=+d.id;render()},
 upg:async()=>{
  if(S.busy)return;S.busy=true;
  try{
    const r=await api('/upgrade',{inv_ids:[...S.sel],target_item_id:S.target});
    const a=$('arrow');
    await new Promise(res=>{
      let fin=false;const f=()=>{if(!fin){fin=true;res()}};
      a.addEventListener('transitionend',f,{once:true});setTimeout(f,5200);
      setTimeout(()=>{a.style.transform='rotate('+(360*5+r.roll*3.6)+'deg)'},50);
    });
    S.sel.clear();S.target=null;
    modal(`<div class="big pop">${r.win?esc(r.item.emoji):'💥'}</div><h2 class="${r.win?'win':'lose'}">${r.win?'Успех: '+esc(r.item.name):'Не повезло'}</h2>
     <div class="mu">Шанс ${r.chance}% · выпало ${r.roll}%</div><button class="full" style="margin-top:14px" data-a="close">Ок</button>`);
    await load();
  }catch(e){S.busy=false;toast(e.message)}
 },
 dep:()=>{toast('Напишите боту /deposit');setTimeout(()=>{try{tg.close()}catch(e){}},1400)},
 req:async d=>{
  const amount=parseInt($('amt').value);if(!amount)return toast('Укажите сумму');
  await api('/request',{kind:d.k,amount,note:$('note').value});toast('Заявка отправлена');await load();
 },
 cseed:async()=>{await api('/seed/client',{client_seed:$('cs').value});toast('Сид сохранён');await load()},
 rot:async()=>{
  const r=await api('/seed/rotate',{});
  modal(`<h2>Старый серверный сид</h2><code>${r.revealed}</code><div class="mu" style="margin-top:8px">sha256 = ${r.old_hash.slice(0,16)}…<br>Новый хеш: ${r.new_hash.slice(0,16)}…</div><button class="full" style="margin-top:14px" data-a="close">Ок</button>`);
 }
};
document.addEventListener('click',async e=>{
  const t=e.target.closest('[data-a]');if(!t)return;
  try{await A[t.dataset.a](t.dataset)}catch(err){toast(err.message)}
});

// ---- АДМИН-ПАНЕЛЬ ----
if(Q.get('admin')){TABS.push(['adm','🛠','Админ']);S.tab='adm'}
let ADM={key:'',stats:null,reqs:[],users:[],q:'',amt:''};
async function adminApi(p,body){
  const r=await fetch('/api/admin'+p,{method:body?'POST':'GET',headers:{'X-Admin-Key':ADM.key,'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||'Ошибка');return d;
}
async function admLoad(){
  const [st,rq]=await Promise.all([adminApi('/stats'),adminApi('/requests?status=pending')]);
  ADM.stats=st;ADM.reqs=rq;
}
async function admUsers(){ADM.users=await adminApi('/users?q='+encodeURIComponent(ADM.q))}
function vAdm(){
  if(!ADM.key){
    $('view').innerHTML='<div class="card"><h2>🛠 Админ-панель</h2><input id="apw" type="password" placeholder="Пароль админа"><button class="full" data-a="adm_in">Войти</button></div>';
    return;
  }
  const st=ADM.stats||{users:0,balances:0,pending:0};
  $('view').innerHTML=`<div class="card"><h2>🛠 Админ-панель</h2><div class="mu">Игроков: ${st.users} · сумма балансов: ⭐ ${st.balances} · заявок: ${st.pending}</div></div>
  <div class="card"><h2>Пополнить себе</h2><input id="aself" type="number" placeholder="Сколько ⭐ начислить себе"><button class="full" data-a="adm_self">➕ Начислить мне</button></div>
  <h2>Заявки</h2>`+
  (ADM.reqs.length?ADM.reqs.map(r=>`<div class="card"><b>${r.kind==='deposit'?'➕ Пополнение':'➖ Вывод'} ⭐ ${r.amount}</b><div class="mu">${esc(r.name)}${r.username?' · @'+esc(r.username):''} · id ${r.user_id}</div><div class="mu">${esc(r.note)}</div><div class="grid" style="margin-top:8px"><button data-a="adm_ok" data-id="${r.id}">✅ Одобрить</button><button class="g" data-a="adm_no" data-id="${r.id}">❌ Отклонить</button></div></div>`).join(''):'<div class="card mu">Новых заявок нет</div>')+
  `<h2>Игроки</h2><div class="card"><input id="aq" placeholder="Имя, @юзернейм или id" value="${esc(ADM.q)}"><input id="adel" type="number" placeholder="Сумма ⭐ для выдачи или списания" value="${esc(ADM.amt)}"><button class="g full" data-a="adm_find">🔍 Найти игроков</button></div>`+
  ADM.users.map(u=>`<div class="card"><b>${esc(u.name)}</b> <span class="mu">${u.username?'@'+esc(u.username)+' · ':''}id ${u.id}</span><div>⭐ ${u.balance}</div><div class="grid" style="margin-top:8px"><button data-a="adm_add" data-id="${u.id}">➕ Выдать</button><button class="g" data-a="adm_sub" data-id="${u.id}">➖ Списать</button></div></div>`).join('')+
  '<button class="g full" data-a="adm_out">Выйти из админки</button>';
}
async function admChange(id,sign){
  const v=parseInt($('adel').value);if(!v)return toast('Укажите сумму');
  ADM.amt='';
  await adminApi('/users/'+id+'/balance',{delta:sign*v});
  await admUsers();await admLoad();await load();toast('Готово');
}
Object.assign(A,{
 adm_in:async()=>{
  ADM.key=$('apw').value.trim();
  try{await admLoad()}catch(e){ADM.key='';throw e}
  render();
 },
 adm_out:()=>{ADM={key:'',stats:null,reqs:[],users:[],q:'',amt:''};render()},
 adm_self:async()=>{
  const v=parseInt($('aself').value);if(!v)return toast('Укажите сумму');
  await adminApi('/users/'+S.me.id+'/balance',{delta:v});
  await admLoad();await load();toast('Начислено');
 },
 adm_ok:async d=>{await adminApi('/requests/'+d.id,{approve:true});await admLoad();render();toast('Одобрено')},
 adm_no:async d=>{await adminApi('/requests/'+d.id,{approve:false});await admLoad();render();toast('Отклонено')},
 adm_find:async()=>{ADM.q=$('aq').value;ADM.amt=$('adel').value;await admUsers();render()},
 adm_add:d=>admChange(d.id,1),
 adm_sub:d=>admChange(d.id,-1)
});

if(!tg.initData&&!LT){$('view').innerHTML='<div class="card">Откройте приложение кнопкой из бота: напишите боту /start.</div>'}
else load().catch(e=>{$('view').innerHTML='<div class="card">Ошибка: '+esc(e.message)+'</div>'});
</script></body></html>
