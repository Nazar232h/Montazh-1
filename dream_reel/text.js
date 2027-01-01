// Текст как в референсе: узкая антиква, курсив для чувства, плотный гротеск для главного, рукописный для мыслей.
const FT={s:z=>`400 extra-condensed ${z}px NSD`,i:z=>`italic 400 extra-condensed ${z}px NSD`,b:z=>`750 ${z}px IT`,bi:z=>`italic 750 ${z}px IT`,h:z=>`600 ${z}px CV`},LS={s:-.02,i:-.02,b:-.055,bi:-.055,h:0};
const setF=(st,z)=>{X.font=FT[st](z);X.letterSpacing=(LS[st]*z).toFixed(2)+'px'};
// cap(время, начало, конец, центр Y, строки[[время,слово,стиль,размер]], опции)
function cap(u,a,b,y,rows,o={}){if(u<a-.02||u>b)return;const al=sm(b,b-.12,u),max=o.max||960,ink=o.ink||'#faf8f0';X.save();X.textBaseline='alphabetic';
 const R=rows.map(r=>{let w=0,h=0;const it=r.map((q,i)=>{const st=q[2]||'s',z=q[3]||120;setF(st,z);const m=X.measureText(q[1]).width,g=i?z*.24:0;w+=g+m;h=Math.max(h,z);return{t:q[0],s:q[1],st,z,x:w-m,m,c:q[4]}});const k=Math.min(1,max/w);return{it,w:w*k,h:h*k,k}});
 const gap=o.gap||1.02;let T=R.reduce((s,r)=>s+r.h*gap,0),cy=y-T/2;
 for(const r of R){cy+=r.h*gap;const x0=(o.x||540)-r.w/2;for(const q of r.it){const e=(u-q.t+.04)/.2;if(e<=0)continue;const k=eo(e);X.save();X.globalAlpha=al*Math.min(1,e*1.6);X.translate(x0+(q.x+q.m/2)*r.k,cy-r.h*.27+(1-k)*20);const ss=r.k*(1+(1-k)*.07);X.scale(ss,ss);
  if(k<.98)X.filter=`blur(${((1-k)*9).toFixed(1)}px)`;setF(q.st,q.z);X.textAlign='left';if(!o.flat){X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=26}X.fillStyle=q.c||ink;X.fillText(q.s,-q.m/2,q.z*.27);X.restore()}}
 X.restore()}
const tiny=(s,x,y,a=.6,al='left',ink='#faf8f0',z=26)=>{X.save();X.globalAlpha*=a;X.font=`500 ${z}px IT`;X.letterSpacing='-0.5px';X.textAlign=al;X.fillStyle=ink;X.fillText(s,x,y);X.restore()};
