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

// ---- ОФОРМЛЕНИЕ ----
(function(){
  const cols=['#ff4d5a','#ffd24a','#4ade80','#5ab0ff'];
  $('gl').innerHTML=Array.from({length:15},(_,i)=>`<i style="--c:${cols[i%4]};animation-delay:${(i%4)*0.4}s"></i>`).join('');
  let h='';
  for(let i=0;i<34;i++){
    const z=2+Math.random()*4;
    h+=`<i style="left:${Math.random()*100}%;width:${z}px;height:${z}px;--dx:${Math.random()*60-30}px;animation-duration:${6+Math.random()*9}s;animation-delay:-${Math.random()*12}s;opacity:${0.45+Math.random()*0.5}"></i>`;
  }
  $('snow').innerHTML=h;
  setInterval(()=>{const e=$('nyc');if(e)e.textContent=nyText()},1000);
})();

// ---- ЗАПУСК ----
if(!tg.initData&&!LT){$('view').innerHTML='<div class="card">Откройте приложение кнопкой из бота: напишите боту /start.</div>'}
else load().catch(e=>{$('view').innerHTML='<div class="card">Ошибка: '+esc(e.message)+'</div>'});
