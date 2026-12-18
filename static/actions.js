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
  if(S.busy)return;
  const amount=parseInt($('amt').value);if(!amount)return toast('Укажите сумму');
  S.busy=true;
  try{await api('/request',{kind:d.k,amount,note:$('note').value});toast('Заявка отправлена');await load()}
  finally{S.busy=false}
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
