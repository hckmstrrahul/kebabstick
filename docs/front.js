// Knobs, speed markers and light casings (concept shapes, mm). Dial centre is x=0, z=36. Pot travel about 300 degrees.
import * as THREE from 'three';import{toCreasedNormals}from'./vendor/BufferGeometryUtils.js';import{rr,ext,fr}from'./bases.js?v=1797456509';
const P=1.5,circ=(r,x=0,y=0)=>{const s=new THREE.Shape();s.absarc(x,y,r,0,2*Math.PI);return s};
const polar=f=>{const s=new THREE.Shape();for(let i=0;i<240;i++){const a=i/240*2*Math.PI,r=f(a);s[i?'lineTo':'moveTo'](r*Math.cos(a),r*Math.sin(a))}s.closePath();return s};
export const plate=()=>fr(rr(-21,21,4.2,54.6,8),0,P,.4);
// knobs: axis +z = out of the case, pointer towards +y
function twist(){const n=200,rows=30,H=12,v=[],ix=[];for(let j=0;j<=rows;j++){const t=j/rows,e=t*t*(3-2*t),c=t>.88?1-.55*((t-.88)/.12)**2*.25:1;for(let i=0;i<n;i++){const a=i/n*2*Math.PI,r=(12.7+1.3*Math.cos(12*(a+.5*e)))*c;v.push(r*Math.cos(a),r*Math.sin(a),t*H)}}for(let j=0;j<rows;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n;ix.push(a,b,b+n,a,b+n,a+n)}const k=v.length/3;v.push(0,0,H);for(let i=0;i<n;i++)ix.push(rows*n+i,rows*n+(i+1)%n,k);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix);return toCreasedNormals(g,.6)}
const half=(s)=>{const h=new THREE.Shape();h.absarc(0,0,14,s>0?-Math.PI/2:Math.PI/2,s>0?Math.PI/2:Math.PI*1.5);h.closePath();return h};
export const KNOBS=[
{id:'metal',r:16,name:'Your metal knob',note:'The 32 mm aluminium knob you own. Leaves only a thin ring for speed marks.'},
{id:'disc',r:14,name:'Pointer disc',note:'Smooth and simple, with a coloured pointer line.',make:()=>({body:[ext(circ(14),0,12,1.6)],mark:[ext(rr(-1,1,4.5,12,.95),11.7,12.5,.2)]})},
{id:'ribbed',r:14,name:'Ribbed (chosen)',note:'Rounded ribs give the best grip. Now 24 mm wide, as in the print file.',make:()=>({body:[ext(polar(a=>10.8+1.2*Math.abs(Math.cos(8*a))),0,10.5,1)],mark:[ext(circ(1.45,0,7.3),10.2,10.9,.2)]})},
{id:'twist',r:14,name:'Twist',note:'Ribs swirl as they come forward. Matches the wave base.',make:()=>({body:[twist(),ext(circ(10.6),10,12.1,.4)],mark:[ext(rr(-1,1,3.5,10.5,.95),11.7,12.5,.2)]})},
{id:'bar',r:14,name:'Bar handle',note:'A raised grip, like an old oven dial. Easy to read from across the room.',make:()=>({body:[ext(circ(14),0,8.5,1.2),ext(rr(-4,4,-13.4,13.4,3.9),8,15,1.2)],mark:[ext(rr(-1,1,3,11.6,.95),14.7,15.5,.2)]})},
{id:'flower',r:14,name:'Flower',note:'Seven soft lobes, like the flower beads on the candle.',make:()=>({body:[ext(polar(a=>12.3+1.7*Math.cos(7*(a-Math.PI/2))),0,12,2)],mark:[ext(circ(1.6,0,8.2),11.7,12.6,.3)]})},
{id:'volume',r:14,name:'Volume disc',note:'Half red, half green, like the discs on the candle. Prints in three parts.',make:()=>({body:[ext(circ(8),0,13,1.2)],red:[ext(half(-1),2,9.5,.8)],green:[ext(half(1),2,9.5,.8)],mark:[ext(rr(-.9,.9,1.5,6.5,.85),12.7,13.5,.2)]})},
{id:'candle',r:14,name:'Candlestick',note:'A raised price candle with its wick is the pointer.',make:()=>({body:[ext(circ(14),0,10.5,1.6)],mark:[ext(rr(-3,3,-3.5,6.5,.8),10.2,13,.4),ext(rr(-.8,.8,-7.5,11.8,.7),10.2,12,.2)]})}];
const D=Math.PI/180,at=(t,r)=>[r*Math.sin(t),36+r*Math.cos(t)];
const tick=(deg,r0,r1,w)=>{const t=deg*D,s=new THREE.Shape(),[cx,cy]=[Math.cos(t)*w/2,-Math.sin(t)*w/2],a=at(t,r0),b=at(t,r1);s.moveTo(a[0]-cx,a[1]-cy);s.lineTo(b[0]-cx,b[1]-cy);s.lineTo(b[0]+cx,b[1]+cy);s.lineTo(a[0]+cx,a[1]+cy);s.closePath();return s};
const up=s=>fr(s,P-.2,P+.35),R1=18.5,seq=(n,f)=>Array.from({length:n},(_,i)=>f(-150+300*i/(n-1),i/(n-1),i));
export const MARKS=[
{id:'ticks',name:'Clock ticks',note:'Eleven even marks, 0 to 10, with longer ones at stop, middle and full.',make:r=>seq(11,(d,t,i)=>({g:up(tick(d,i%5?R1-(R1-r)*.55:r,R1,i%5?.8:1.3))}))},
{id:'bars',name:'Growing bars',note:'Marks get longer and thicker towards full speed, like rising volume.',make:r=>seq(13,(d,t)=>({g:up(tick(d,r,r+(R1-r)*(.22+.78*t),.8+.9*t))}))},
{id:'wedge',name:'Wedge',note:'One curve that swells from thin to thick, like a volume symbol.',make:r=>{const s=new THREE.Shape(),n=60;for(let i=0;i<=n;i++){const p=at((-150+300*i/n)*D,r+.35+(R1-r-.35)*i/n);s[i?'lineTo':'moveTo'](...p)}for(let i=n;i>=0;i--)s.lineTo(...at((-150+300*i/n)*D,r));s.closePath();return[{g:up(s)}]}},
{id:'dots',name:'Growing dots',note:'Nine dots from small to large. The softest look.',make:r=>seq(9,(d,t)=>{const q=(R1-r)/2,[x,y]=at(d*D,r+q);return{g:up(circ(.45+(Math.min(q,1.5)-.45)*t,x,y))}})},
{id:'heat',name:'Green to red',note:'Coloured marks: green for slow, gold for medium, red for fast.',make:r=>seq(13,(d,t)=>({g:up(tick(d,r,R1,1.3)),c:t<.36?'mint':t<.7?'gold':'scarlet'}))}];
const LX=[-6.9,-2.3,2.3,6.9],near=x=>LX.reduce((b,v,i)=>Math.abs(v-x)<Math.abs(LX[b]-x)?i:b,0);
export const LEDS=[
{id:'pill',name:'Pill',note:'One soft rounded bar. The four lights blend together.',make:()=>[{g:fr(rr(-14,14,7.3,16.2,4.4),0,2.9,.9),i:-1}]},
{id:'framed',name:'Framed window',note:'A clear bar inside a raised rim, like a little display.',make:()=>{const s=rr(-15.5,15.5,5.6,17.6,3.5);s.holes.push(rr(-13.2,13.2,7.6,15.6,2));return[{g:fr(rr(-13.2,13.2,7.6,15.6,2),0,1.9,.2),i:-1},{g:fr(s,1,3.2,.6),rim:1}]}},
{id:'dots',name:'Four dots',note:'One round lens per light. The chase is easiest to see here.',make:()=>LX.map((x,i)=>({g:fr(circ(1.95,x,12),0,3.1,1.2),i}))},
{id:'bars',name:'Rising bars',note:'Four bars, each taller than the last, like volume bars or signal strength.',make:()=>LX.map((x,i)=>({g:fr(rr(x-1.75,x+1.75,7.4,10.4+i*1.9,.8),0,2.9,.5),i}))},
{id:'tubes',name:'Ribbed lens',note:'Eight upright ribs that soften and spread the light.',make:()=>Array.from({length:8},(_,k)=>{const x=-12.25+k*3.5;return{g:fr(rr(x-1.7,x+1.7,7.3,16.2,1.65),0,3.2,1.3),i:near(x)}})}];
