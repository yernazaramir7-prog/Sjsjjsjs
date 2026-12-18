const tg=(window.Telegram&&window.Telegram.WebApp)||{initData:'',ready(){},expand(){},close(){}};
try{tg.ready();tg.expand()}catch(e){}
const CUR='⭐';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rar=p=>p>=1000?'r4':p>=250?'r3':p>=50?'r2':'r1';
const tier=p=>p>=500?'t3':p>=100?'t2':'t1';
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
const TABS=[['cases','🎁','Кейсы'],['up','❄️','Апгрейд'],['inv','🎒','Инвентарь'],['wal','⭐','Кошелёк'],['fair','🔒','Честность']];
function render(){
  $('bal').textContent=S.me.balance;
  $('ava').textContent=(String(S.me.name||'B').trim().charAt(0)||'B').toUpperCase();
  $('nav').innerHTML=TABS.map(([k,i,n])=>`<button data-a="tab" data-k="${k}" class="${S.tab===k?'on':''}"><span>${i}</span>${n}</button>`).join('');
  ({cases:vCases,up:vUp,inv:vInv,wal:vWal,fair:vFair,adm:vAdm})[S.tab]();
}
function nyYear(){const n=new Date();return(n.getMonth()===0&&n.getDate()<=10)?n.getFullYear():n.getFullYear()+1}
function nyText(){
  const n=new Date();
  if(n.getMonth()===0&&n.getDate()<=10)return 'С Новым годом! 🎉';
  const t=new Date(n.getFullYear()+1,0,1),s=Math.max(0,Math.floor((t-n)/1000));
  const d=Math.floor(s/86400),h=String(Math.floor(s%86400/3600)).padStart(2,'0'),m=String(Math.floor(s%3600/60)).padStart(2,'0'),c=String(s%60).padStart(2,'0');
  return d+' д '+h+':'+m+':'+c;
}
function vCases(){
  $('view').innerHTML=`<div class="ny"><div><b>🎄 Новый ${nyYear()}</b><small>Праздничные кейсы и подарки</small></div><div class="ny-c" id="nyc">${nyText()}</div></div><h2>Кейсы</h2><div class="grid">`+S.cases.map(c=>`<div class="card case ${tier(c.price)}" data-a="case" data-id="${c.id}"><div class="e">${esc(c.emoji)}</div><div class="n">${esc(c.name)}</div><div class="p">${CUR} ${c.price}</div></div>`).join('')+'</div>';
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
   <defs><linearGradient id="gw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd24a"/><stop offset="1" stop-color="#ff9d00"/></linearGradient></defs>
   <circle cx="100" cy="100" r="92" fill="none" stroke="#34407a" stroke-width="1.5" stroke-dasharray="2 6"/>
   <circle cx="100" cy="100" r="78" fill="none" stroke="#1b2550" stroke-width="18"/>
   <circle cx="100" cy="100" r="78" fill="none" stroke="url(#gw)" stroke-width="18" stroke-dasharray="${arc} ${C}" transform="rotate(-90 100 100)"/>
   <circle cx="100" cy="100" r="58" fill="#0a1030"/>
   <text x="100" y="96" text-anchor="middle" font-size="26" font-weight="800" fill="#ffd24a">${chance.toFixed(1)}%</text>
   <text x="100" y="120" text-anchor="middle" font-size="22">${tgt?esc(tgt.emoji):'🎯'}</text>
   <g id="arrow"><polygon points="100,6 91,32 109,32" fill="#ff4d5a"/></g>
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
