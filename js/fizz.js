// Мехурчета върху canvas: тихо издигане + взрив при отваряне. Спират, когато не се виждат.
import {calm} from './shop.js';
export function fizz(cv,{n=34,color='255,255,255'}={}){const x=cv.getContext('2d');let W,H,D,B=[],on=false,raf=0,last=0;
  const size=()=>{D=Math.min(2,devicePixelRatio||1);W=cv.clientWidth;H=cv.clientHeight;cv.width=W*D;cv.height=H*D};
  const mk=(y=H+20)=>({x:Math.random()*W,y,r:2+Math.random()**3*20,v:34+Math.random()*80,p:Math.random()*7,vx:0,a:1});
  const draw=t=>{const d=Math.min(.05,(t-last)/1000||0);last=t;x.setTransform(D,0,0,D,0,0);x.clearRect(0,0,W,H);
    B=B.filter(b=>{b.y-=b.v*d;b.x+=(Math.sin(t/700+b.p)*12+b.vx)*d;b.vx*=1-1.6*d;if(b.burst)b.v+=(70+b.r*5-b.v)*1.4*d;if(b.y<-30||b.x<-40||b.x>W+40){if(b.burst)return false;Object.assign(b,mk())}
      x.beginPath();x.arc(b.x,b.y,b.r,0,7);x.fillStyle=`rgba(${color},.20)`;x.fill();x.lineWidth=1.4;x.strokeStyle=`rgba(${color},.65)`;x.stroke();x.beginPath();x.arc(b.x-b.r*.35,b.y-b.r*.35,b.r*.2,0,7);x.fillStyle=`rgba(${color},.95)`;x.fill();return true});
    raf=on?requestAnimationFrame(draw):0};
  size();addEventListener('resize',size);for(let i=0;i<n;i++)B.push(mk(Math.random()*H));
  if(calm){draw(0);return{burst(){}}}
  new IntersectionObserver(([e])=>{on=e.isIntersecting;if(on&&!raf){last=performance.now();raf=requestAnimationFrame(draw)}}).observe(cv);
  return{burst(px,py,k=150){for(let i=0;i<k;i++){const a=-Math.PI/2+(Math.random()-.5)*1.7,s=200+Math.random()*760;B.push({x:px,y:py,r:2+Math.random()**2*24,v:-Math.sin(a)*s,vx:Math.cos(a)*s,p:Math.random()*7,burst:true})}}}}
// Звукът: щракване и съскане, направени на място, без файл
let ac;export function psst(){try{ac??=new(window.AudioContext||window.webkitAudioContext)();ac.resume();const t=ac.currentTime,L=ac.sampleRate*2.6,b=ac.createBuffer(1,L,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<L;i++){const s=i/ac.sampleRate,pop=Math.random()<.004*Math.exp(-s)?(Math.random()-.5)*2.5:0;d[i]=(Math.random()*2-1)*(s<.02?s/.02:Math.exp(-(s-.02)*3.4)*.9+.05*Math.exp(-s))+pop}
  const n=ac.createBufferSource(),h=ac.createBiquadFilter(),g=ac.createGain();n.buffer=b;h.type='highpass';h.frequency.setValueAtTime(2600,t);h.frequency.linearRampToValueAtTime(5200,t+1.4);g.gain.value=.22;n.connect(h).connect(g).connect(ac.destination);n.start(t+.03);
  const o=ac.createOscillator(),q=ac.createGain();o.type='triangle';o.frequency.setValueAtTime(1500,t);o.frequency.exponentialRampToValueAtTime(180,t+.05);q.gain.setValueAtTime(.35,t);q.gain.exponentialRampToValueAtTime(.001,t+.07);o.connect(q).connect(ac.destination);o.start(t);o.stop(t+.08)}catch{}}
