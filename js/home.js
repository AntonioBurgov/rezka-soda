import {$,$$} from './shop.js';import './page.js';import {FL,BOX} from './data.js';import {fizz,psst} from './fizz.js';
const hero=$('.hero'),cans=$$('.cn1'),N=FL.length;let cur=0,lock=0;
fizz($('.hero .fizz'));
// колелото: кенът влиза отляво по дъга и излиза вдясно; --p 1 вляво, 0 на място, -1 вдясно
const at=(c,p,quiet)=>{if(quiet){c.style.transition='none';c.style.setProperty('--p',p);c.offsetWidth;c.style.transition=''}else c.style.setProperty('--p',p)};
const place=(d,old)=>cans.forEach((c,i)=>{if(i===cur){c.hidden=false;at(c,d,true);at(c,0)}else if(i===old)at(c,-d);else{c.hidden=true;at(c,1,true)}});
function go(d){if(Date.now()<lock)return;lock=Date.now()+620;const old=cur;cur=(cur+d+N)%N;const f=FL[cur];place(d,old);
  for(const [k,v] of [['--c',f.c],['--hi',f.hi],['--ink',f.ink]]){hero.style.setProperty(k,v);$('.open').style.setProperty(k,v);$('.end').style.setProperty(k,v)}
  $$('.say').forEach((e,i)=>e.classList.toggle('on',i===cur));$$('.fruits>div').forEach((e,i)=>e.classList.toggle('on',i===cur));$('.stamp').dataset.add=f.id+'-6';$('meta[name=theme-color]').content=f.c;shut();$('.l0').src=`assets/img/lid-${f.id}-0.webp`;$('.l1').src=`assets/img/lid-${f.id}-1.webp`}
$$('[data-go]').forEach(b=>b.addEventListener('click',()=>go(+b.dataset.go)));
hero.addEventListener('keydown',e=>{if(e.key==='ArrowRight')go(1);if(e.key==='ArrowLeft')go(-1)});
let sx=null,sy;hero.addEventListener('pointerdown',e=>{sx=e.clientX;sy=e.clientY});addEventListener('pointerup',e=>{if(sx===null)return;const d=e.clientX-sx;if(Math.abs(d)>50&&Math.abs(d)>Math.abs(e.clientY-sy))go(d<0?1:-1);sx=null});
// отварянето
const op=$('.open'),lid=$('.lid'),fz=fizz($('.open .fizz'),{n:10});
function shut(){op.classList.remove('is');lid.setAttribute('aria-pressed','false');lid.setAttribute('aria-label','Отвори кена')}
lid.addEventListener('click',()=>{if(op.classList.contains('is'))return shut();op.classList.add('is');lid.setAttribute('aria-pressed','true');lid.setAttribute('aria-label','Затвори кена');psst();const a=op.getBoundingClientRect(),b=lid.getBoundingClientRect();fz.burst(b.left-a.left+b.width*.5,b.top-a.top+b.height*.42)});
cans.forEach((c,i)=>{c.hidden=!!i;at(c,i?1:0,true)});
// кашонът
const box=[],slots=$$('.crate button'),btn=$('[data-mix]');
function crate(){slots.forEach((s,i)=>{const f=FL[box[i]],src=f?`assets/img/top-${f.id}.webp`:'';if((s.dataset.v||'')!==src){s.dataset.v=src;s.innerHTML=f?`<img src="${src}" alt="" width="640" height="640">`:''}s.disabled=!f;s.setAttribute('aria-label',f?`Извади ${f.n}`:'Празно място')});
  const m=FL.map((_,i)=>box.filter(x=>x===i).length),left=BOX-box.length;$$('.pick button').forEach((b,i)=>{$('b',b).textContent=m[i];b.setAttribute('aria-disabled',!left)});btn.setAttribute('aria-disabled',!!left);btn.dataset.add=left?'':'mix-'+m.join('.');btn.textContent=left?`Още ${left} ${left===1?'кен':'кена'}`:'Добави микса за 12,00 €'}
$('.pick').addEventListener('click',e=>{const b=e.target.closest('button');if(b&&box.length<BOX){box.push(+b.dataset.f);crate()}});
$('.crate').addEventListener('click',e=>{const b=e.target.closest('button');if(b&&!b.disabled){box.splice(+b.dataset.s,1);crate()}});
$('.fill').addEventListener('click',()=>{while(box.length<BOX){const m=FL.map((_,i)=>box.filter(x=>x===i).length);box.push(m.indexOf(Math.min(...m)))}crate()});
crate();
