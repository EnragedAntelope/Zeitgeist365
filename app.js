{
const $=id=>document.getElementById(id), DAYS=window.DAYS, KEYS=Object.keys(DAYS).sort();
const MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December'];
const KIND={said:'They say the date',canon:'It happens today',holiday:"Today's holiday",aired:'Premiered today',born:'Birthday',real:'True story'};
const SHOWS=[['simpsons','The Simpsons',o=>o.show=='The Simpsons'],['starwars','Star Wars',o=>o.show.startsWith('Star Wars')],['twinpeaks','Twin Peaks',o=>o.show.startsWith('Twin Peaks')],['futurama','Futurama',o=>o.show=='Futurama'],['trek','Star Trek',o=>o.show.startsWith('Star Trek')],['zone','The Twilight Zone',o=>o.show=='The Twilight Zone'],['born','Birthdays',o=>o.kind=='born'],['said','Says the date',o=>o.kind=='said'||o.kind=='canon']];
const calm=matchMedia('(prefers-reduced-motion:reduce)');
const store={get(k,d){try{return JSON.parse(localStorage.getItem('z365.'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('z365.'+k,JSON.stringify(v))}catch{}}};
const two=n=>String(n).padStart(2,'0');
const todayKey=()=>{const d=new Date();return two(d.getMonth()+1)+'-'+two(d.getDate())};
const pretty=md=>MONTHS[+md.slice(0,2)-1]+' '+ +md.slice(3);
const channel=md=>KEYS.indexOf(md)+1;
// A day opens on a picture whose quote says the date. "Another one" goes through the rest
const openers=list=>list.filter(o=>o.main).length||list.length;
const STILL={episode:'The line is from this episode; the picture may be another moment in it.',film:'The line is from this film; the picture may be another moment in it.',show:'The line is from this episode; the picture is from elsewhere in the show.',series:'The line is from this show; the picture may be from another episode.'};
const favs=new Set(store.get('favs',[]));
let md=todayKey(), at=0, opened=todayKey(), ticket=0, room='';

// ---- the TV ----
const cv=$('static'), cx=cv.getContext('2d'); let fuzz=0;
function snow(on){
  cancelAnimationFrame(fuzz);$('screen').classList.toggle('static',on);if(!on)return;
  const im=cx.createImageData(cv.width,cv.height);
  const draw=()=>{for(let i=0;i<im.data.length;i+=4){const v=Math.random()*210|0;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255}cx.putImageData(im,0,0);if(!calm.matches)fuzz=requestAnimationFrame(draw)};draw();
}
// Keep hyphenated words (twenty-fourth) on one line
function subtitle(el,t){el.replaceChildren(...t.replace(/ \/ /g,'\n').split(/(\S+-\S+)/).map((x,i)=>{if(!(i%2)||x.length>18)return x;const n=document.createElement('span');n.className='nb';n.textContent=x;return n}))}
let osdT;
function show(day,option,quiet){
  const list=DAYS[day]; md=day;
  if(option==null){const last=store.get('last',{})[day];const n=openers(list);do at=Math.random()*n|0;while(n>1&&at===last)}else at=(option+list.length)%list.length;
  const last=store.get('last',{});last[day]=at;store.set('last',last);
  const o=list[at], me=++ticket, t0=performance.now(), pic=$('pic');
  $('date').textContent=pretty(day); $('title').textContent=o.title; $('led').textContent=String(channel(day)).padStart(3,'0');
  $('kind').textContent=KIND[o.kind]; $('show').textContent=o.show; $('where').textContent=o.where; $('why').textContent=o.why;
  $('credit').textContent='Image: '; const c=document.createElement(o.creditUrl?'a':'span'); if(o.creditUrl)c.href=o.creditUrl; c.textContent=o.credit; $('credit').append(c,o.still?'. '+STILL[o.still]:'');
  $('another').hidden=list.length<2; $('count').textContent=`${at+1} of ${list.length}`;
  $('dcard').src=`cards/${o.id}.jpg`; $('dphone').src=`phone/${o.id}.jpg`;
  heart(o); snow(true); $('sub').textContent='';
  const ready=()=>{ if(me!==ticket)return;
    const wait=calm.matches?0:Math.max(0,260-(performance.now()-t0));
    setTimeout(()=>{ if(me!==ticket)return;
      $('room').dataset.theme=room||o.theme; $('screen').style.setProperty('--ar',Math.min(1.85,Math.max(1.3333,o.ar)));
      pic.src=`img/${o.id}.webp`; pic.alt=`${o.show}: ${o.quote||o.title}`;
      const s=$('sub'); subtitle(s,o.baked?'':o.quote); $('screen').classList.toggle('clear',!!(o.clear&&o.quote)); s.classList.toggle('long',o.quote.length>85);
      snow(false); $('osd').textContent=`CH ${String(channel(day)).padStart(3,'0')}  ${pretty(day).slice(0,3).toUpperCase()} ${+day.slice(3)}`; $('osd').classList.add('on'); clearTimeout(osdT); osdT=setTimeout(()=>$('osd').classList.remove('on'),1800);
    },wait)};
  const pre=new Image(); pre.onload=ready; pre.onerror=ready; pre.src=`img/${o.id}.webp`;
  document.title=`${pretty(day)}: ${o.title} · Zeitgeist365`;
  document.body.classList.toggle('backward',!!o.backward);
  if(!quiet&&location.hash!=='#'+o.id)location.hash=o.id;
  mark();
}
const step=n=>show(KEYS[(KEYS.indexOf(md)+n+KEYS.length)%KEYS.length]);
const surf=()=>{let d;do d=KEYS[Math.random()*KEYS.length|0];while(d===md);show(d)};
const another=()=>{if(DAYS[md].length>1)show(md,at+1)};
function heart(o){const on=favs.has(o.id);$('fav').setAttribute('aria-pressed',on);$('fav').lastElementChild.textContent=on?'Favorited':'Favorite'}
function toast(t){$('toast').textContent=t;$('toast').classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>$('toast').classList.remove('on'),3200)}
const copy=async t=>{try{await navigator.clipboard.writeText(t);toast('Link copied')}catch{toast(t)}};

$('prev').onclick=()=>step(-1); $('next').onclick=()=>step(1); $('surf').onclick=surf; $('another').onclick=another;
// After a mouse click or tap, let go of the button so the space bar means "another one" again
document.querySelector('.panel').addEventListener('click',e=>{if(e.detail)document.activeElement.blur()});
$('today').onclick=()=>{opened=todayKey();show(opened)}; $('logo').onclick=e=>{e.preventDefault();$('today').click();scrollTo({top:0})};
$('fav').onclick=()=>{const o=DAYS[md][at];favs.has(o.id)?favs.delete(o.id):favs.add(o.id);store.set('favs',[...favs]);heart(o);chips();if(pick=='favs')render()};
$('share').onclick=async()=>{const o=DAYS[md][at],url=location.href.split('#')[0]+'#'+o.id;if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'Zeitgeist365',text:`${pretty(md)}: ${o.title} (${o.show})`,url});return}catch(e){if(e.name=='AbortError')return}}copy(url)};

const wall=$('wall');
$('card').onclick=()=>{const o=DAYS[md][at];for(const [k,d] of [['phone','phone'],['card','cards']]){$('w'+k).src=`${d}/${o.id}.jpg`;$('l'+k).href=`${d}/${o.id}.jpg`}$('wallh').textContent=`${pretty(md)} wallpaper`;wall.showModal()};
$('wallx').onclick=()=>wall.close(); wall.onclick=e=>{if(e.target==wall)wall.close()};

let sx=null,sy=0; const sc=$('screen');
sc.addEventListener('pointerdown',e=>{sx=e.clientX;sy=e.clientY});
addEventListener('pointerup',e=>{if(sx==null)return;const dx=e.clientX-sx,dy=e.clientY-sy;sx=null;if(Math.abs(dx)>44&&Math.abs(dx)>Math.abs(dy)*1.4)step(dx<0?1:-1)});
addEventListener('pointercancel',()=>sx=null);

const CODE='ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight b a'.split(' '); let typed=[],word='';
addEventListener('keydown',e=>{
  if(wall.open||e.ctrlKey||e.metaKey||e.altKey||/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName))return;
  typed=[...typed,e.key].slice(-10); word=(word+e.key.toLowerCase()).slice(-4);
  if(typed.join()==CODE.join()){room=room?'':'twinpeaks';$('room').dataset.theme=room||DAYS[md][at].theme;toast(room?'You are in the Red Room now. Same code to leave. Probably.':'You left the Lodge. Did all of you leave?');return}
  if(word=='bort'){$('show').textContent='Bort';toast('We need more Bort license plates in the gift shop.');return}
  const onKey=/^(BUTTON|A)$/.test(e.target.tagName);
  if(e.key=='ArrowLeft')step(-1);else if(e.key=='ArrowRight')step(1);else if(e.key==' '&&!onKey&&scrollY<innerHeight*.6){e.preventDefault();another()}
  else if(e.key=='r')surf();else if(e.key=='t')$('today').click();else if(e.key=='f')$('fav').click();
});
document.addEventListener('visibilitychange',()=>{const t=todayKey();if(!document.hidden&&t!==opened&&md===opened){opened=t;show(t)}});

// ---- the guide ----
let pick='all', month=+md.slice(0,2), q='', limit=60;
const ALL=KEYS.flatMap(k=>DAYS[k].map((o,i)=>({k,i,o,hay:[o.title,o.show,o.where,o.quote,o.why,pretty(k)].join(' ').toLowerCase()})));
function chips(){
  const c=[['all','All 366 days',KEYS.length],...SHOWS.map(([id,n,f])=>[id,n,ALL.filter(x=>f(x.o)).length]),['favs','Favorites',favs.size]];
  $('filters').replaceChildren(...c.map(([id,n,k])=>{const b=document.createElement('button');b.type='button';b.dataset.f=id;b.setAttribute('aria-pressed',pick==id);b.append(n+' ');if(id!='all'){const s=document.createElement('small');s.textContent=k;b.append(s)}return b}));
}
function render(){
  const plain=pick=='all'&&!q.trim(); $('months').hidden=!plain; $('months').style.display=plain?'':'none';
  for(const b of $('months').children)b.setAttribute('aria-pressed',b.dataset.m==month);
  let items;
  if(plain)items=KEYS.filter(k=>+k.slice(0,2)==month).map(k=>({k,i:0,o:DAYS[k][0]}));
  else{const f=SHOWS.find(s=>s[0]==pick)?.[2]??(pick=='favs'?o=>favs.has(o.id):()=>true),w=q.toLowerCase().split(/\s+/).filter(Boolean);items=ALL.filter(x=>f(x.o)&&w.every(t=>x.hay.includes(t)))}
  $('status').textContent=plain?'':items.length?`${items.length} screenshot${items.length==1?'':'s'}`:pick=='favs'&&!q?'No favorites yet. Press the heart under the TV to save one.':'Nothing on. Try another search.';
  const cut=plain?items:items.slice(0,limit), g=$('grid'); g.classList.toggle('wide',!plain);
  g.replaceChildren(...cut.map(({k,i,o})=>{
    const b=document.createElement('button');b.type='button';b.dataset.k=k;b.dataset.i=i;b.setAttribute('aria-label',`${pretty(k)}: ${o.title}, ${o.show}`);
    const im=new Image();im.loading='lazy';im.alt='';im.width=320;im.height=240;im.src=`thumb/${o.id}.webp`;
    const n=document.createElement('b');n.textContent=plain?+k.slice(3):MONTHS[+k.slice(0,2)-1].slice(0,3)+' '+ +k.slice(3);
    const s=document.createElement('span');s.textContent=o.title;const sm=document.createElement('small');sm.textContent=o.show;s.append(sm);b.append(im,n,s);
    if(favs.has(o.id))b.insertAdjacentHTML('beforeend','<svg class="heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20S4 15 4 9a4.3 4.3 0 0 1 8-2 4.3 4.3 0 0 1 8 2c0 6-8 11-8 11z"/></svg>');
    return b}));
  document.querySelector('.more')?.remove();
  if(cut.length<items.length){const m=document.createElement('button');m.type='button';m.className='more';m.textContent=`Show more (${items.length-cut.length} left)`;m.onclick=()=>{limit+=60;render()};g.after(m)}
  mark();
}
function mark(){for(const b of $('grid').children)b.dataset.k==md?b.setAttribute('aria-current','date'):b.removeAttribute('aria-current')}
$('filters').onclick=e=>{const b=e.target.closest('button');if(b){pick=b.dataset.f;limit=60;chips();render();$('filters').querySelector(`[data-f=${pick}]`).focus({preventScroll:true})}};
$('months').replaceChildren(...MONTHS.map((m,i)=>{const b=document.createElement('button');b.type='button';b.dataset.m=i+1;b.textContent=m;return b}));
$('months').onclick=e=>{const b=e.target.closest('button');if(b){month=+b.dataset.m;render()}};
$('q').oninput=e=>{q=e.target.value;limit=60;render()};
$('grid').onclick=e=>{const b=e.target.closest('button');if(!b)return;show(b.dataset.k,+b.dataset.i);scrollTo({top:0})};
$('jm').replaceChildren(...MONTHS.map((m,i)=>new Option(m,i+1)));
const days=()=>{const v=+$('jd').value||1,n=new Date(2024,+$('jm').value,0).getDate();$('jd').replaceChildren(...Array.from({length:n},(_,i)=>new Option(i+1,i+1)));$('jd').value=Math.min(v,n)};
$('jm').value=+md.slice(0,2);days();$('jd').value=+md.slice(3);$('jm').onchange=days;
$('jump').onsubmit=e=>{e.preventDefault();show(two($('jm').value)+'-'+two($('jd').value));scrollTo({top:0})};

// ---- start: #MM-DD, #MM-DD-2, ?date=MM-DD, or today ----
function route(first){
  const m=/^#?(\d\d-\d\d)(?:-(\d+))?$/.exec(location.hash)||(first&&/(?:^|[?&])date=(\d\d-\d\d)/.exec(location.search));
  if(m&&DAYS[m[1]])show(m[1],m[2]?m[2]-1:location.hash?0:null,!first);else if(first||location.hash=='#today')show(todayKey(),null,true);
}
// Our own changes to the address already match what is on screen, so only outside ones (links, Back) do anything
addEventListener('hashchange',()=>{if(location.hash!=='#'+DAYS[md][at].id)route(false)});
chips();render();route(true);
}
