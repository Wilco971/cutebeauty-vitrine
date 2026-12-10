/* Finitions premium CUTE BEAUTY : intro, grain, curseur, barre de progression */
(function(){
const d=document,rm=matchMedia('(prefers-reduced-motion:reduce)').matches,fine=matchMedia('(pointer:fine)').matches;
const css=`
.pm-intro{position:fixed;inset:0;z-index:200;background:#1a0508;display:grid;place-items:center;transition:clip-path 1s cubic-bezier(.76,0,.24,1) .1s;clip-path:inset(0 0 0 0)}
.pm-intro.out{clip-path:inset(0 0 100% 0)}
.pm-intro .lg{font:300 clamp(34px,7vw,84px)/1 Montserrat,"DM Sans",sans-serif;color:#fbf3ee;letter-spacing:.02em;overflow:hidden;display:flex;align-items:flex-end;gap:.15em}
.pm-intro .lg b{font-weight:700;margin-right:.18em}.pm-intro .lg span{color:#e2c07a}
.pm-intro .lg>*{display:inline-block;transform:translateY(110%);animation:pmUp .9s cubic-bezier(.2,.8,.2,1) forwards}.pm-intro .lg>*:nth-child(2){animation-delay:.12s}
.pm-intro .ln{position:absolute;left:50%;bottom:22%;width:min(220px,40vw);height:1px;background:#f6ece433;translate:-50% 0;overflow:hidden}
.pm-intro .ln i{display:block;height:100%;background:#e2c07a;transform-origin:left;transform:scaleX(0);animation:pmLn 1.1s .2s ease forwards}
.pm-intro .tg{position:absolute;bottom:calc(22% + 18px);left:50%;translate:-50% 0;font:500 11px "IBM Plex Mono",monospace;letter-spacing:.3em;color:#f6ece499;white-space:nowrap}
@keyframes pmUp{to{transform:none}}@keyframes pmLn{to{transform:scaleX(1)}}
.pm-grain{position:fixed;inset:-50%;z-index:150;pointer-events:none;opacity:.05;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");animation:pmGr 1s steps(4) infinite}
@keyframes pmGr{25%{transform:translate(-3%,2%)}50%{transform:translate(2%,-3%)}75%{transform:translate(-2%,-1%)}}
.pm-bar{position:fixed;left:0;top:0;height:2px;width:100%;z-index:160;background:linear-gradient(90deg,#e2c07a,#7a0f1c);transform-origin:left;transform:scaleX(0);pointer-events:none}
.pm-cur{position:fixed;left:0;top:0;z-index:170;pointer-events:none;width:38px;height:38px;margin:-19px 0 0 -19px;border-radius:50%;border:1.5px solid #e2c07a;mix-blend-mode:difference;transition:width .25s,height .25s,margin .25s,background .25s,opacity .3s;opacity:0}
.pm-cur.on{opacity:1}.pm-cur.big{width:70px;height:70px;margin:-35px 0 0 -35px;background:#e2c07a33}
.pm-dot{position:fixed;left:0;top:0;z-index:171;width:6px;height:6px;margin:-3px 0 0 -3px;border-radius:50%;background:#e2c07a;pointer-events:none;opacity:0}.pm-dot.on{opacity:1}
@media (prefers-reduced-motion:reduce){.pm-grain{animation:none}}
`;
const st=d.createElement('style');st.textContent=css;d.head.appendChild(st);
const bar=d.createElement('div');bar.className='pm-bar';d.body.appendChild(bar);
const gr=d.createElement('div');gr.className='pm-grain';gr.setAttribute('aria-hidden','true');d.body.appendChild(gr);
const prog=()=>{const h=d.documentElement.scrollHeight-innerHeight;bar.style.transform=`scaleX(${h>0?Math.min(1,scrollY/h):0})`};addEventListener('scroll',prog,{passive:true});prog();
/* intro, une fois par session */
let seen=false;try{seen=sessionStorage.getItem('cb_intro')==='1';sessionStorage.setItem('cb_intro','1')}catch(e){}
if(!seen&&!rm&&d.body.dataset.intro!=='off'){
 const it=d.createElement('div');it.className='pm-intro';it.setAttribute('aria-hidden','true');
 it.innerHTML='<div class="lg"><b>CUTE</b> <span>BEAUTY</span></div><span class="tg">LA COLLECTION LÈVRES</span><div class="ln"><i></i></div>';
 d.body.appendChild(it);setTimeout(()=>it.classList.add('out'),1500);setTimeout(()=>it.remove(),2700);
}
/* curseur sur ordinateur */
if(fine&&!rm){
 const c=d.createElement('div');c.className='pm-cur';const o=d.createElement('div');o.className='pm-dot';d.body.append(c,o);
 let x=-100,y=-100,cx=x,cy=y;
 addEventListener('pointermove',e=>{x=e.clientX;y=e.clientY;c.classList.add('on');o.classList.add('on');o.style.transform=`translate(${x}px,${y}px)`;
  c.classList.toggle('big',!!e.target.closest('a,button,[role=img],.atl-stage,label'))},{passive:true});
 d.addEventListener('pointerleave',()=>{c.classList.remove('on');o.classList.remove('on')});
 (function loop(){cx+=(x-cx)*.18;cy+=(y-cy)*.18;c.style.transform=`translate(${cx}px,${cy}px)`;requestAnimationFrame(loop)})();
}
/* boutons magnétiques */
if(fine&&!rm)d.querySelectorAll('.btn,.ft2-cta').forEach(b=>{
 b.addEventListener('pointermove',e=>{const r=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.18}px,${(e.clientY-r.top-r.height/2)*.28}px)`});
 b.addEventListener('pointerleave',()=>{b.style.transform=''});
});
})();
