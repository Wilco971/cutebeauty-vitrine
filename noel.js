/* Décorations de Noël CUTE BEAUTY (rendus 3D Blender) */
(function(){
const d=document,rm=matchMedia('(prefers-reduced-motion:reduce)').matches,mob=innerWidth<760;
const css=`
.nx-hang{position:absolute;top:66px;z-index:4;pointer-events:none;transform-origin:50% 0;animation:nxSwing var(--sw,5s) ease-in-out var(--dl,0s) infinite alternate}
.nx-hang i{display:block;width:1.5px;margin:0 auto;background:linear-gradient(#d9b46a,#a87b2e);height:var(--len,120px)}
.nx-hang img{display:block;width:var(--sz,90px);height:auto;margin:-4px auto 0;filter:drop-shadow(0 14px 14px #3a0d1255)}
@keyframes nxSwing{from{transform:rotate(calc(var(--a,4deg) * -1))}to{transform:rotate(var(--a,4deg))}}
.nx-fl{position:absolute;pointer-events:none;z-index:3;filter:drop-shadow(0 10px 12px #3a0d1240);animation:nxFloat var(--d,7s) ease-in-out var(--dl,0s) infinite alternate}
@keyframes nxFloat{from{transform:translateY(-8px) rotate(var(--r0,-6deg))}to{transform:translateY(10px) rotate(var(--r1,6deg))}}
.nx-snow{position:fixed;inset:0;z-index:140;pointer-events:none}
.nx-garl{position:absolute;left:0;right:0;z-index:5;pointer-events:none;display:flex;justify-content:center;overflow:hidden}
.nx-garl img{width:calc(100% / var(--n,3) + 4px);margin:0 -2px;height:auto;max-width:none;filter:drop-shadow(0 12px 14px #3a0d1240);transform-origin:50% 0;animation:nxGarl 6s ease-in-out infinite alternate}
@keyframes nxGarl{from{transform:rotate(-.6deg)}to{transform:rotate(.6deg) translateY(3px)}}
.nx-pile{position:absolute;right:0;top:min(100svh,100%);width:0;height:0;z-index:5;pointer-events:none}.nx-pile img.g{position:absolute;max-width:none;height:auto;transform:rotate(var(--rot));filter:drop-shadow(0 18px 18px #3a0d1255);animation:nxPile 5s ease-in-out infinite alternate}@keyframes nxPile{to{transform:rotate(var(--rot)) translateY(-4px)}}
.nx-br{position:absolute;pointer-events:none;z-index:4;filter:drop-shadow(0 12px 14px #3a0d1240);animation:nxBr 7s ease-in-out infinite alternate}
@keyframes nxBr{from{transform:rotate(var(--r,0deg))}to{transform:rotate(calc(var(--r,0deg) + 1.5deg))}}
.nx-coin{position:absolute;z-index:4;pointer-events:none;animation:nxSway var(--sd,9s) ease-in-out infinite alternate}
.nx-coin>img{display:block;width:100%;height:auto;filter:drop-shadow(0 14px 18px #2a0a1a40)}
.nx-coin .lu{position:absolute;left:0;top:0;width:100%;height:100%;opacity:.25;mix-blend-mode:screen;filter:none;animation:nxLu 2.6s ease-in-out infinite alternate}
.nx-coin .lu.b{animation-delay:-1.3s}
@keyframes nxLu{to{opacity:1}}
@keyframes nxSway{from{transform:rotate(calc(var(--sa,.5deg) * -1))}to{transform:rotate(var(--sa,.5deg))}}
.nx-coin.nx-hg{left:-10px;top:30px;transform-origin:0 0;width:clamp(300px,40vw,620px);-webkit-mask-image:linear-gradient(#0000,#000 96px);mask-image:linear-gradient(#0000,#000 96px)}
.nx-coin.nx-hd{right:-10px;top:40px;transform-origin:100% 0;width:clamp(240px,27vw,440px);--sd:10s;--sa:-.45deg;-webkit-mask-image:linear-gradient(#0000,#000 70px);mask-image:linear-gradient(#0000,#000 70px)}
.nx-coin.nx-bd{right:-14px;bottom:-26px;transform-origin:100% 100%;width:clamp(220px,23vw,380px);z-index:-1;--sd:11s}
.nx-mont{position:absolute;right:-12px;bottom:-30px;width:clamp(260px,28vw,440px);height:auto;z-index:0;pointer-events:none;max-width:none}
@media(max-width:860px){.nx-coin.nx-hg{width:min(44vw,360px);top:40px}.nx-coin.nx-hd{width:min(31vw,270px);top:46px}.nx-coin.nx-bd{width:min(40vw,320px)}.nx-mont{width:min(48vw,380px)}}
@media(max-width:600px){.nx-coin.nx-hg{width:52vw;top:46px}.nx-coin.nx-hd,.nx-coin.nx-bd{display:none}.nx-mont{width:44vw;bottom:-22px}}
.nx-badge{display:inline-flex;align-items:center;gap:8px;background:#7a0f1c;color:#fff;border-radius:999px;padding:6px 14px 6px 8px;font:700 13px "DM Sans",sans-serif;margin-bottom:14px;box-shadow:0 8px 20px -10px #7a0f1caa}
.nx-badge img{width:22px;height:22px}
@media (prefers-reduced-motion:reduce){.nx-hang,.nx-fl,.nx-garl img,.nx-br,.nx-pile img,.nx-coin,.nx-coin .lu{animation:none}.nx-pile img.g{animation:none}.nx-coin .lu{opacity:.7}}
`;
const st=d.createElement('style');st.textContent=css;d.head.appendChild(st);
const IMG=n=>'img/noel_'+n+'.webp?v=3';
function hang(parent,list){if(!parent)return;if(getComputedStyle(parent).position==='static')parent.style.position='relative';
 list.forEach(o=>{const h=d.createElement('div');h.className='nx-hang';h.setAttribute('aria-hidden','true');h.style.cssText=`${o.side}:${o.x};--len:${o.len}px;--sz:${o.sz}px;--sw:${o.sw}s;--dl:${o.dl}s;--a:${o.a}deg`;
  h.innerHTML=`<i></i><img src="${IMG(o.img)}" alt="" loading="lazy">`;parent.appendChild(h)})}
function float(parent,list){if(!parent)return;if(getComputedStyle(parent).position==='static')parent.style.position='relative';
 list.forEach(o=>{const im=d.createElement('img');im.className='nx-fl';im.src=IMG(o.img);im.alt='';im.loading='lazy';im.setAttribute('aria-hidden','true');
  im.style.cssText=`${o.pos};width:${o.sz}px;--d:${o.d||7}s;--dl:${o.dl||0}s;--r0:${o.r0||-6}deg;--r1:${o.r1||6}deg`;parent.appendChild(im)})}
const k=mob?.62:1;
/* accueil : coins de sapin givré, ruban de satin, boules et guirlande (rendus Blender sur fond paillettes) */
const COIN=(n,v)=>'img/noel_coin_'+n+v+'.webp?v=1';
function coin(parent,n){if(!parent)return;const w=d.createElement('div');w.className='nx-coin nx-'+n;w.setAttribute('aria-hidden','true');
 w.innerHTML=`<img src="${COIN(n,'')}" alt="" decoding="async"><img class="lu a" src="${COIN(n,'_lueurs_a')}" alt="" decoding="async"><img class="lu b" src="${COIN(n,'_lueurs_b')}" alt="" decoding="async">`;parent.appendChild(w);return w}
const hero=d.getElementById('hero');coin(hero,'hg');coin(hero,'hd');
/* coffret près du bouton Acheter */
/* pile de cadeaux à droite de l'ouverture */
(()=>{const h=d.getElementById('hero');if(!h)return;if(getComputedStyle(h).position==='static')h.style.position='relative';
 const P=mob?[
  {img:'gift_wine',w:48,r:64,b:-6,z:1,rot:-6},{img:'gift',w:70,r:8,b:-8,z:2,rot:4},{img:'gift_cream',w:38,r:70,b:-8,z:3,rot:-3}
 ]:[
  {img:'gift_wine',w:92,r:178,b:-12,z:1,rot:-7},{img:'gift',w:150,r:34,b:-16,z:2,rot:3},{img:'gift_red',w:82,r:66,b:132,z:3,rot:6},
  {img:'gift_cream',w:70,r:150,b:-14,z:3,rot:-4},{img:'gift_red',w:60,r:-4,b:-10,z:3,rot:10}];
 const box=d.createElement('div');box.className='nx-pile';if(mob)box.style.top='560px';box.setAttribute('aria-hidden','true');
 box.innerHTML=P.map((g,i)=>`<img class="g" src="${IMG(g.img)}" alt="" style="right:${g.r}px;bottom:${g.b}px;width:${g.w}px;z-index:${g.z};--rot:${g.rot}deg;animation-delay:${-i*1.3}s">`).join('');
 box.insertAdjacentHTML('afterbegin',`<img class="nx-mont" src="img/noel_monticule.webp?v=1" alt="" decoding="async">`);
 const br=coin(box,'bd');if(br)box.prepend(br);
 h.appendChild(box)})();
/* houx et étoile dans les sections */
float(d.getElementById('collection3d'),[{pos:'left:3%;top:40px',sz:120*k,img:'holly',d:8},{pos:'right:4%;top:60px',sz:70*k,img:'star',d:6,dl:-2}]);
float(d.getElementById('statement'),[{pos:'left:6%;bottom:12%',sz:80*k,img:'bauble_gold',d:7},{pos:'right:7%;bottom:18%',sz:70*k,img:'flake',d:9,r0:-30,r1:30}]);
float(d.getElementById('quiz'),[{pos:mob?'right:2%;top:-10px':'right:5%;top:40px',sz:110*k,img:'gift',d:7,r0:4,r1:-6}]);
float(d.querySelector('.nl-in'),[{pos:'left:-26px;top:-30px',sz:90*k,img:'holly',d:8,r0:-14,r1:-4}]);
float(d.getElementById('ft2'),[{pos:'right:6%;top:30px',sz:76*k,img:'bauble_red',d:6},{pos:'right:13%;top:90px',sz:52*k,img:'star',d:7,dl:-1}]);
/* page produit */
float(d.querySelector('.pdp .gal'),[{pos:'left:-24px;top:-20px',sz:mob?60:90,img:'holly',d:8,r0:-20,r1:-10}]);
float(d.querySelector('.pdp .info'),[{pos:'right:0;top:-10px',sz:mob?50:70,img:'bauble_red',d:6}]);
/* guirlandes de sapin */
function garl(parent,top){if(!parent)return;if(getComputedStyle(parent).position==='static')parent.style.position='relative';const g=d.createElement('div');g.className='nx-garl';g.setAttribute('aria-hidden','true');g.style.top=top;const n=mob?2:3;g.style.setProperty('--n',n);g.innerHTML=Array.from({length:n},(_,i)=>`<img src="${IMG('garland')}" alt="" loading="lazy" style="animation-delay:${-i*1.7}s">`).join('');parent.appendChild(g);const p=parseFloat(getComputedStyle(parent).paddingTop)||0;parent.style.paddingTop=(p+(mob?50:80))+'px'}
garl(d.getElementById('collection3d'),'-4px');
garl(d.querySelector('.nl'),'-6px');
garl(d.getElementById('ft2'),'-6px');

/* branches de sapin */
function branch(parent,pos,w,r,flip){if(!parent)return;if(getComputedStyle(parent).position==='static')parent.style.position='relative';const im=d.createElement('img');im.className='nx-br';im.src=IMG('branch');im.alt='';im.loading='lazy';im.setAttribute('aria-hidden','true');im.style.cssText=`${pos};width:${w}px;--r:${r}deg;transform-origin:50% 0;${flip?'scale:-1 1;':''}`;parent.appendChild(im)}
branch(d.getElementById('quiz'),'left:0;top:0',mob?150:400,0,false);
branch(d.getElementById('atelier'),'right:0;top:0',mob?200:380,0,true);
branch(d.getElementById('baume'),'left:0;top:0',mob?200:360,0,false);
/* badge Noël dans l'ouverture */
const kick=d.querySelector('.hcopy .kick');if(kick){const b=d.createElement('div');b.className='nx-badge';b.innerHTML=`<img src="${IMG('star')}" alt="">Collection de Noël · Trio −30 %`;kick.before(b)}
/* neige légère */
if(!rm){const c=d.createElement('canvas');c.className='nx-snow';c.setAttribute('aria-hidden','true');d.body.appendChild(c);const x=c.getContext('2d');let W,H,F=[];
 const sz=()=>{const r=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;c.width=W*r;c.height=H*r;x.setTransform(r,0,0,r,0,0)};sz();addEventListener('resize',sz);
 const n=mob?36:70;for(let i=0;i<n;i++)F.push({x:Math.random()*W,y:Math.random()*H,r:.8+Math.random()*2.4,s:.25+Math.random()*.7,w:Math.random()*6.3});
 let vis=true;d.addEventListener('visibilitychange',()=>{vis=!d.hidden;if(vis)requestAnimationFrame(t)});
 function t(){if(!vis)return;x.clearRect(0,0,W,H);for(const f of F){f.y+=f.s;f.w+=.012;f.x+=Math.sin(f.w)*.35;if(f.y>H+5){f.y=-5;f.x=Math.random()*W}
  x.beginPath();x.arc(f.x,f.y,f.r,0,7);x.fillStyle=`rgba(255,250,244,${.35+f.r/6})`;x.shadowColor='rgba(120,40,40,.25)';x.shadowBlur=2;x.fill()}requestAnimationFrame(t)}
 requestAnimationFrame(t)}
})();
