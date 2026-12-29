import * as THREE from 'three';
import opentype from 'opentype.js';
export {THREE};
THREE.ColorManagement.enabled=false;
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const col=c=>new THREE.Color(c);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const outE=x=>1-Math.pow(1-clamp(x),4);
export const outX=x=>x<=0?0:1-Math.exp(-7*x);
export const back=x=>x<=0?0:1-Math.exp(-11*x)*Math.cos(17*x);
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const PI=Math.PI;
// ---------- материалы
const NOISE=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}`;
export function toon(light,dark,o={}){
  const m=new THREE.ShaderMaterial({side:o.side??THREE.DoubleSide,transparent:!!o.alpha,depthWrite:!o.alpha,
    uniforms:{c1:{value:col(light)},c2:{value:col(dark)},fog:{value:col(o.fog||'#000')},fn:{value:o.fn??1e5},ff:{value:o.ff??2e5},L:{value:(o.L||V(.4,.8,.45)).clone().normalize()},
      rim:{value:col(o.rim||'#000')},th:{value:o.th??.35},al:{value:o.alpha??1},flash:{value:0}},
    vertexShader:`varying vec3 vW,vN;varying vec3 vC;void main(){vec4 p=vec4(position,1.);vec3 n=normal;
      #ifdef USE_INSTANCING
      p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
      #endif
      vC=vec3(1.);
      #ifdef USE_INSTANCING_COLOR
      vC=instanceColor;
      #endif
      vec4 w=modelMatrix*p;vW=w.xyz;vN=mat3(modelMatrix)*n;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:`${NOISE}varying vec3 vW,vN,vC;uniform vec3 c1,c2,fog,L,rim;uniform float fn,ff,th,al,flash;void main(){
      ${o.flat?'vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));':'vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;'}
      vec3 v=normalize(cameraPosition-vW);if(dot(n,v)<0.)n=-n;
      float d=dot(n,L)*.5+.5;
      float k=smoothstep(th,th+.05,d)*.65+smoothstep(th+.3,th+.35,d)*.35;
      vec3 c=mix(c2,c1,k)*vC;
      c+=rim*pow(1.-max(dot(n,v),0.),3.)*smoothstep(-.3,.6,n.y+.3);
      ${o.win?`vec3 an=abs(normalize(vN));vec2 q=(an.x>an.z?vW.zy:vW.xy)/vec2(1.1,1.5);vec2 id=floor(q);vec2 f=fract(q);
        float on=step(.52,h21(id+floor(vC.xy*57.)));float w=step(.18,f.x)*step(f.x,.82)*step(.2,f.y)*step(f.y,.75)*(1.-step(.5,an.y));
        vec3 wc=mix(vec3(1.,.78,.35),vec3(.35,.95,1.),step(.72,h21(id+7.)));wc=mix(wc,vec3(1.,.3,.62),step(.9,h21(id+3.)));
        c=mix(c,wc*(.55+.6*h21(id+1.)),w*on);`:''}
      c=mix(c,fog,smoothstep(fn,ff,distance(vW,cameraPosition)));
      gl_FragColor=vec4(mix(c,vec3(1.),flash),al);}`});
  return m;
}
export const flat=(c,o={})=>new THREE.MeshBasicMaterial({color:col(c),side:THREE.DoubleSide,transparent:o.alpha!=null||!!o.add,opacity:o.alpha??1,blending:o.add?THREE.AdditiveBlending:THREE.NormalBlending,depthWrite:!(o.add||o.alpha!=null),depthTest:o.depthTest??true});
// ---------- небо
export const skyMat=new THREE.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{
  top:{value:col('#000')},mid:{value:col('#000')},hor:{value:col('#000')},gnd:{value:col('#000')},sun:{value:V(0,.1,-1)},sunC:{value:col('#fff')},rayC:{value:col('#fff')},
  sunR:{value:0},rays:{value:0},spin:{value:0},stars:{value:0},aur:{value:0},time:{value:0},iv:{value:new THREE.Matrix4()},ip:{value:new THREE.Matrix4()}},
  vertexShader:`varying vec3 d;uniform mat4 iv,ip;void main(){vec4 q=ip*vec4(position.xy,1.,1.);d=mat3(iv)*(q.xyz/q.w);gl_Position=vec4(position.xy,1.,1.);}`,
  fragmentShader:`${NOISE}varying vec3 d;uniform vec3 top,mid,hor,gnd,sun,sunC,rayC;uniform float sunR,rays,spin,stars,aur,time;void main(){vec3 r=normalize(d);
    float y=r.y;vec3 c=mix(hor,mid,smoothstep(0.,.28,y));c=mix(c,top,smoothstep(.22,.75,y));c=mix(c,gnd,smoothstep(0.,-.12,y));
    vec3 s=normalize(sun);vec3 u=normalize(cross(vec3(0.,1.,.001),s)),w=cross(s,u);vec2 p=vec2(dot(r,u),dot(r,w));float l=length(p);float a=atan(p.y,p.x);float f=step(0.,dot(r,s));
    if(rays>0.){float k=smoothstep(-.06,.06,sin((a+spin)*16.));c=mix(c,rayC,k*rays*f*(1.-smoothstep(.15,1.1,l)));}
    if(stars>0.){vec2 g=vec2(atan(r.x,-r.z),asin(r.y))*34.;vec2 id=floor(g);vec2 o=fract(g)-.5-(vec2(h21(id),h21(id+9.))-.5)*.7;float m=h21(id+3.);
      c+=stars*step(.55,m)*smoothstep(.09*m,.0,length(o))*(.6+.4*sin(time*6.+m*60.));}
    if(aur>0.){float b=r.x*3.+sin(r.x*7.+time)*.25;float q=smoothstep(.12,.25,y+.07*sin(b*4.+time*2.))*smoothstep(.85,.3,y);c+=aur*q*(.5+.5*sin(b*22.+sin(b*5.)*3.))*mix(vec3(.05,.9,.65),vec3(.5,.2,.9),smoothstep(.25,.7,y));}
    c=mix(c,sunC,(1.-smoothstep(sunR-.004,sunR+.004,l))*f*step(.0001,sunR));
    c+=sunC*.22*f*exp(-max(l-sunR,0.)*8.)*step(.0001,sunR)*step(sunR,l);
    gl_FragColor=vec4(c,1.);}`});
export function setSky(o){const u=skyMat.uniforms;for(const k of['top','mid','hor','gnd','sunC','rayC'])if(o[k])u[k].value.set(o[k]);u.gnd.value.set(o.gnd||o.hor);
  u.sun.value.copy(o.sun||V(0,.1,-1));for(const k of['sunR','rays','spin','stars','aur'])u[k].value=o[k]||0;}
// ---------- шрифт
const F={};
export async function loadFonts(){for(const k of['s','u'])F[k]=await Promise.all(['cyrillic','cyrillic-ext','latin'].map(async a=>opentype.parse(await(await fetch(`out/${k}_${a}.ttf`)).arrayBuffer())));}
const gc={};
function glyph(ch,k){const id=k+ch;if(gc[id])return gc[id];let g,f;for(f of F[k]){g=f.charToGlyph(ch);if(g&&g.index!==0)break;}
  if(!g||g.index===0)console.error('нет глифа',ch,k);
  const p=g.getPath(0,0,1),sp=new THREE.ShapePath();for(const c of p.commands){if(c.type=='M')sp.moveTo(c.x,-c.y);else if(c.type=='L')sp.lineTo(c.x,-c.y);else if(c.type=='Q')sp.quadraticCurveTo(c.x1,-c.y1,c.x,-c.y);else if(c.type=='C')sp.bezierCurveTo(c.x1,-c.y1,c.x2,-c.y2,c.x,-c.y);}
  // сортировка контуров: дырки внутри внешних
  const subs=sp.subPaths.map(s=>({s,pts:s.getPoints(6)})).filter(o=>o.pts.length>2).map(o=>({...o,a:THREE.ShapeUtils.area(o.pts)}));
  const big=subs.reduce((a,b)=>Math.abs(b.a)>Math.abs(a.a)?b:a,{a:0});const outs=subs.filter(o=>o.a*big.a>0),holes=subs.filter(o=>o.a*big.a<0);
  const inside=(p,poly)=>{let r=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)r=!r;}return r;};
  const shapes=outs.map(o=>{const s=new THREE.Shape(o.pts);for(const h of holes)if(inside(h.pts[0],o.pts))s.holes.push(new THREE.Path(h.pts));return s;});
  return gc[id]={adv:g.advanceWidth/f.unitsPerEm,shapes};}
// слово: буквы — отдельные меши, ширина нормирована к 1
export function word(str,o={}){const k=o.font||'s',root=new THREE.Group(),inner=new THREE.Group();root.add(inner);
  const cap=.7,dep=o.depth??.16;const mats=[flat(o.col||'#fff'),flat(o.side||'#222')];
  let x=0;const L=[];for(const ch of str){if(ch==' '){x+=.2;continue;}const g=glyph(ch,k);
    const geo=new THREE.ExtrudeGeometry(g.shapes,{depth:dep,bevelEnabled:false});geo.translate(-g.adv/2,-cap/2,-dep);
    const m=new THREE.Mesh(geo,mats);m.position.x=x+g.adv/2;m.userData.x=m.position.x;L.push(m);inner.add(m);x+=g.adv+(o.track||0);}
  x-=(o.track||0);inner.position.x=-x/2;return{root,inner,L,w:x,h:cap,mats,str};}
// ---------- беркут
function feather(len,w){const s=new THREE.Shape();s.moveTo(-w*.32,0);s.quadraticCurveTo(-w*.6,len*.6,-w*.38,len*.9);s.quadraticCurveTo(0,len*1.06,w*.38,len*.86);s.quadraticCurveTo(w*.5,len*.5,w*.32,0);const g=new THREE.ShapeGeometry(s,5);g.rotateX(PI/2);return g;}
export function eagle(p={}){const o={rim:p.rim||'#6a4a30',L:p.L};
  const dk=toon(p.dk||'#5a3422',p.dk2||'#24121a',o),md=toon(p.md||'#8a5229',p.md2||'#3a1c1e',o),gd=toon(p.gd||'#f0a93c',p.gd2||'#a5571f',o),yl=toon('#ffd23f','#e08a1a',o),bl=flat('#120a10'),tip=toon('#2c1a1c','#120a12',o),wh=toon('#f6e3c0','#b98d63',o);
  const root=new THREE.Group(),body=new THREE.Group();root.add(body);
  const M=(g,m,x=0,y=0,z=0,q)=>{const a=new THREE.Mesh(g,m);a.position.set(x,y,z);(q||body).add(a);return a;};
  const sp=new THREE.SphereGeometry(1,18,12);
  M(sp,md).scale.set(.2,.19,.62);M(sp,dk,0,-.03,.12).scale.set(.18,.17,.6);
  const hd=new THREE.Group();hd.position.set(0,.04,-.62);body.add(hd);
  M(sp,gd,0,0,0,hd).scale.set(.135,.135,.2);M(sp,gd,0,-.01,.16,hd).scale.set(.16,.14,.22);
  const bk=M(new THREE.ConeGeometry(.06,.2,8),yl,0,-.02,-.26,hd);bk.rotation.x=-PI/2-.25;M(new THREE.ConeGeometry(.032,.11,6),bl,0,-.075,-.35,hd).rotation.x=PI+.1;
  for(const s of[-1,1]){M(sp,yl,s*.105,.03,-.09,hd).scale.setScalar(.03);M(sp,bl,s*.122,.03,-.1,hd).scale.setScalar(.017);
    }
  const tail=new THREE.Group();tail.position.set(0,.02,.5);body.add(tail);
  for(let i=-3;i<=3;i++){const f=M(feather(.62,.17),i%2?md:dk,i*.035,-.004*Math.abs(i),0,tail);f.rotation.y=i*.13;const f2=M(feather(.26,.15),wh,i*.035,.012,0,tail);f2.rotation.y=i*.13;const t=M(feather(.14,.16),tip,i*.035+Math.sin(i*.13)*.5,.006,Math.cos(i*.13)*.5,tail);t.rotation.y=i*.13;}
  const wings=[];for(const s of[1,-1]){const sh=new THREE.Group();sh.position.set(s*.13,.06,-.18);sh.scale.x=s;body.add(sh);const arm=new THREE.Group();sh.add(arm);
    M(sp,md,.42,0,-.02,arm).scale.set(.5,.055,.09);
    for(let i=0;i<11;i++){const f=M(feather(.74-.012*i,.17),i%2?dk:md,.02+i*.088,-.012,.0,arm);f.rotation.y=.02*i;}
    for(let i=0;i<10;i++){M(feather(.42,.16),i%2?md:dk,.02+i*.096,.022,-.02,arm);}
    for(let i=0;i<9;i++){M(feather(.2,.15),gd,.05+i*.102,.05,-.05,arm);}
    const hand=new THREE.Group();hand.position.set(.9,0,-.02);arm.add(hand);
    M(sp,md,.2,0,-.02,hand).scale.set(.28,.045,.07);
    for(let i=0;i<9;i++){const a=.1+i*.16,l=[.75,.84,.94,1.04,1.13,1.18,1.18,1.1,.94][i];const f=M(feather(l,.135),i%2?dk:md,.02+i*.045,-.012+i*.004,.02-i*.012,hand);f.rotation.y=a;
      const t=M(feather(l*.42,.13),tip,.02+i*.045+Math.sin(a)*l*.6,-.004+i*.004,.02-i*.012+Math.cos(a)*l*.6,hand);t.rotation.y=a;
      const c=M(feather(l*.5,.13),i%2?md:dk,.01+i*.042,.024,0-i*.012,hand);c.rotation.y=a;
      if(i<7){const c2=M(feather(.2,.12),gd,.01+i*.05,.05,-.03-i*.008,hand);c2.rotation.y=a*.8;}}
    wings.push({arm,hand,s});}
  const mats=[dk,md,gd,yl,tip,wh];
  return{root,body,mats,hd,flap(ph,amp=.6,fold=0){for(const w of wings){w.arm.rotation.z=.12+Math.sin(ph)*amp;w.hand.rotation.z=-.1+Math.sin(ph-1.1)*amp*.75;w.arm.rotation.y=fold*.75;w.hand.rotation.y=-fold*1.7;}
    body.position.y=-Math.sin(ph-.3)*amp*.16;tail.rotation.x=Math.sin(ph-1.6)*.12;}};}
// ---------- прочее
export function inst(geo,mat,arr){const m=new THREE.InstancedMesh(geo,mat,arr.length);const o=new THREE.Object3D();o.rotation.order='YXZ';
  arr.forEach((a,i)=>{o.position.set(...a.p);o.rotation.set(...(a.r||[0,0,0]));const s=a.s??1;Array.isArray(s)?o.scale.set(...s):o.scale.setScalar(s);o.updateMatrix();m.setMatrixAt(i,o.matrix);if(a.c)m.setColorAt(i,col(a.c));});m.frustumCulled=false;return m;}
export function noise2(x,y){const h=(a,b)=>{let t=Math.sin(a*127.1+b*311.7)*43758.5453;return t-Math.floor(t)};const i=Math.floor(x),j=Math.floor(y),u=ss(0,1,x-i),v=ss(0,1,y-j);return lerp(lerp(h(i,j),h(i+1,j),u),lerp(h(i,j+1),h(i+1,j+1),u),v);}
export function ridge(mat,z,base,amp,seed,w=500){const s=new THREE.Shape();s.moveTo(-w,-80);for(let i=0;i<=160;i++){const x=-w+i*w/80;const n=noise2(x*.02+seed,seed)*.65+noise2(x*.07+seed,seed+4)*.28+noise2(x*.25,seed)*.09;s.lineTo(x,base+amp*n);}s.lineTo(w,-80);const m=new THREE.Mesh(new THREE.ShapeGeometry(s),mat);m.position.z=z;m.frustumCulled=false;return m;}
// қошқар мүйіз — двойной завиток, плоской лентой
export function horn(mat,th=.09){const g=new THREE.Group();for(const s of[-1,1]){const pts=[];pts.push(V(0,-1,0),V(0,-.4,0));for(let i=0;i<=26;i++){const a=-PI/2+i/26*PI*2.6*1,r=.46*(1-i/26*.72);pts.push(V(s*(.5+Math.cos(PI+a+PI/2)*r),.05+Math.sin(PI/2+a+PI/2+PI/2)*r,0));}
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),60,th,5),mat));}
  return g;}
export function shanyraq(mat,mat2){const g=new THREE.Group();g.add(new THREE.Mesh(new THREE.TorusGeometry(1,.085,8,64),mat));g.add(new THREE.Mesh(new THREE.TorusGeometry(1.13,.035,6,64),mat2));
  for(const ax of[0,1])for(const o of[-.17,0,.17]){const h=Math.sqrt(1-o*o),c=new THREE.QuadraticBezierCurve3(V(-h,o,0),V(0,o,.42),V(h,o,0));const m=new THREE.Mesh(new THREE.TubeGeometry(c,24,.032,6),mat);if(ax)m.rotation.z=PI/2;g.add(m);}return g;}
