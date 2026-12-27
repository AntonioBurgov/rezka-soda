// Всичко за марката на едно място: ползват го и страниците (build.mjs), и магазинът. Цените са в стотинки евро.
export const BRAND={name:'Резка',code:'РЗ',credit:'Примерен проект на Elunex',url:'https://antonioburgov.github.io/rezka-soda/',key:'rezka-cart'};
export const MAX=20,FREE=3000,SHIP=450,CAN=110;
export const FL=[
 {id:'yabalka',n:'Ябълка',fruit:'apple',l:'Зелена и кисела',t:'От ония ябълки, дето ти свиват бузите.',in:'Газирана вода, сок от зелена ябълка 8%, лимонов сок.',c:'#4a8213',hi:'#b4dc6a',ink:'#1d3d0c',label:{sub:'зелена и кисела',a:'#63a51d',b:'#a6d143',ink:'#1f4a10'}},
 {id:'yagoda',n:'Ягода',fruit:'strawberry',l:'Юнска, от лехата',t:'Мирише на градина след дъжд.',in:'Газирана вода, сок от ягода 8%, лимонов сок.',c:'#cf2f38',hi:'#ff9a94',ink:'#560b12',label:{sub:'юнска, от лехата',a:'#d22a34',b:'#f4737a',ink:'#7a0d18'}},
 {id:'borovinka',n:'Боровинка',fruit:'berries',l:'Горска, с опашка',t:'Тъмна на цвят, лека на вкус.',in:'Газирана вода, сок от боровинка 8%, лимонов сок.',c:'#4657b0',hi:'#a3b1ff',ink:'#151d4d',label:{sub:'горска, с опашка',a:'#4253ab',b:'#8794dd',ink:'#1b2560'}}];
FL.forEach(f=>f.img=`assets/img/can-${f.id}.webp`);
export const PACK={6:660,12:1200},BOX=12;
export const fl=id=>FL.find(f=>f.id===id);
// вкус-6, вкус-12 или mix-a.b.c (по колко от всеки вкус, общо BOX)
export const parse=id=>{const [k,v,...r]=String(id).split('-');if(r.length||!v)return null;if(k==='mix'){const m=v.split('.').map(Number);return m.length===FL.length&&/^\d+(\.\d+)*$/.test(v)&&m.reduce((a,x)=>a+x,0)===BOX?{mix:m,n:BOX}:null}return fl(k)&&Object.hasOwn(PACK,v)?{f:fl(k),n:+v}:null};
export const price=id=>PACK[parse(id).n];
export const eur=c=>(c/100).toFixed(2).replace('.',',')+' €';
export const title=id=>{const p=parse(id);return p.f?p.f.n:'Микс'};
export const describe=id=>{const p=parse(id);return p.f?`${p.n} кена по 330 мл`:p.mix.map((q,i)=>q?`${q} × ${FL[i].n}`:'').filter(Boolean).join(', ')};
export const canImg=(f,o='')=>`<img src="${f.img}" alt="" width="930" height="1500" draggable="false" ${o}>`;
export const thumb=id=>{const p=parse(id);return `<span class="th" style="--c:${p.f?p.f.c:'var(--mix)'}">${(p.f?[p.f]:FL.filter((f,i)=>p.mix[i])).map(f=>canImg(f)).join('')}</span>`};
