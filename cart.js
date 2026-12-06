/* Panier CUTE BEAUTY : partagé entre les pages, paiement sur la boutique Shopify cutebeauty.fr */
(function(){
const SHOP='https://cutebeauty.fr';
const KEY='cb_cart_v1';
let cart=[];
try{cart=JSON.parse(localStorage.getItem(KEY)||'[]')||[]}catch(e){cart=[]}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(cart))}catch(e){}};
const eur=n=>(n/100).toFixed(2).replace('.',',')+' €';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

const css=`
.cbd-ov{position:fixed;inset:0;z-index:90;background:#1a0508;opacity:0;pointer-events:none;transition:opacity .35s}
.cbd-ov.on{opacity:.55;pointer-events:auto}
.cbd{position:fixed;top:0;right:0;bottom:0;z-index:91;width:min(420px,100vw);background:#fbf7f4;color:#2a1517;display:flex;flex-direction:column;transform:translateX(105%);transition:transform .45s cubic-bezier(.2,.8,.2,1);box-shadow:-20px 0 60px -20px #0006;font:16px/1.5 "DM Sans",system-ui,sans-serif}
.cbd.on{transform:none}
.cbd-h{display:flex;align-items:center;justify-content:space-between;padding:20px 22px;border-bottom:1px solid #ead9d2}
.cbd-h b{font:600 24px "Playfair Display",Georgia,serif}
.cbd-x{width:44px;height:44px;border-radius:50%;border:1px solid #ead9d2;background:#fff;font-size:22px;cursor:pointer;color:#2a1517}
.cbd-free{padding:12px 22px;background:#f3e6e0;font-size:14px}
.cbd-free i{display:block;height:6px;border-radius:9px;background:#ead9d2;margin-top:8px;overflow:hidden}.cbd-free i b{display:block;height:100%;background:#7a0f1c;transition:width .5s}
.cbd-l{flex:1;overflow:auto;padding:8px 22px}
.cbd-e{text-align:center;color:#76605d;padding:60px 10px}
.cbd-e a{display:inline-flex;margin-top:16px;min-height:48px;align-items:center;padding:0 22px;border-radius:999px;background:#7a0f1c;color:#fff;text-decoration:none;font-weight:700}
.cbd-it{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid #ead9d2}
.cbd-it img{width:64px;height:80px;object-fit:contain;background:#f6f0ea;border-radius:12px}
.cbd-it .n{font-weight:700;font-size:15px;line-height:1.3}.cbd-it .v{font-size:13px;color:#76605d}
.cbd-q{display:inline-flex;align-items:center;border:1px solid #ead9d2;border-radius:999px;margin-top:8px;background:#fff}
.cbd-q button{width:34px;height:34px;border:0;background:none;font-size:18px;cursor:pointer;color:#2a1517}.cbd-q span{min-width:22px;text-align:center;font-weight:700}
.cbd-it .p{text-align:right;font-weight:700;white-space:nowrap}.cbd-it .rm{display:block;margin-top:6px;border:0;background:none;color:#76605d;font-size:13px;text-decoration:underline;cursor:pointer;padding:0}
.cbd-f{padding:18px 22px calc(18px + env(safe-area-inset-bottom));border-top:1px solid #ead9d2;background:#fff}
.cbd-t{display:flex;justify-content:space-between;font-size:18px;margin-bottom:4px}.cbd-t b{font-size:22px}
.cbd-s{font-size:13px;color:#76605d;margin:0 0 14px}
.cbd-go{display:flex;width:100%;min-height:56px;align-items:center;justify-content:center;gap:10px;border:0;border-radius:14px;background:#7a0f1c;color:#fff;font:700 17px "DM Sans",sans-serif;text-decoration:none;cursor:pointer}
.cbd-go:hover{filter:brightness(1.1)}
.cbd-pay{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:12px}.cbd-pay span{border:1px solid #ead9d2;border-radius:6px;padding:2px 7px;font-size:11px;font-weight:700;color:#76605d}
.cbd-toast{position:fixed;left:50%;bottom:24px;z-index:95;translate:-50% 220%;background:#2a1517;color:#fff;border-radius:999px;padding:12px 20px;font:600 15px "DM Sans",sans-serif;display:flex;gap:10px;align-items:center;transition:translate .4s cubic-bezier(.3,1.3,.4,1);box-shadow:0 10px 30px -10px #0008;white-space:nowrap}
.cbd-toast:not(.on){visibility:hidden;transition:translate .4s,visibility 0s .4s}.cbd-toast.on{translate:-50% 0}
.cb-cart{position:relative;display:inline-flex;align-items:center;gap:8px;height:46px;padding:0 16px 0 13px;border-radius:999px;font:700 15px 'DM Sans',sans-serif;border:0;background:#fff;color:#2a1517;cursor:pointer;flex:none;box-shadow:0 4px 14px -6px #0005}
.cb-cart svg{width:22px;height:22px;flex:none}@media(max-width:420px){.cb-cart .cb-l{display:none}.cb-cart{padding:0 12px}}
.cb-cart .cb-n{position:absolute;top:-4px;right:-4px;min-width:20px;height:20px;border-radius:10px;background:#7a0f1c;color:#fff;font:700 11px/20px "DM Sans",sans-serif;text-align:center;padding:0 5px;transition:transform .3s cubic-bezier(.3,1.5,.4,1)}
.cb-cart .cb-n:not(.on){background:#2a1517}.cb-cart.bump{animation:cbBump .5s}
@keyframes cbBump{30%{transform:scale(1.18)}60%{transform:scale(.95)}}
@media (prefers-reduced-motion:reduce){.cbd,.cbd-ov,.cbd-toast{transition:none}}
`;
document.querySelectorAll('.cb-cart').forEach(b=>{if(!b.querySelector('.cb-l')){const l=document.createElement('span');l.className='cb-l';l.textContent='Panier';b.querySelector('svg').after(l)}});
const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);

const wrap=document.createElement('div');
wrap.innerHTML=`<div class="cbd-ov" id="cbdOv"></div>
<aside class="cbd" id="cbd" role="dialog" aria-modal="true" aria-labelledby="cbdT" aria-hidden="true">
 <div class="cbd-h"><b id="cbdT">Mon panier</b><button class="cbd-x" type="button" id="cbdX" aria-label="Fermer le panier">×</button></div>
 <div class="cbd-l" id="cbdL"></div>
 <div class="cbd-f" id="cbdF">
  <div class="cbd-t"><span>Sous-total</span><b id="cbdS">0,00 €</b></div>
  <p class="cbd-s">Livraison et éventuelles remises calculées à l'étape suivante, sur la boutique sécurisée cutebeauty.fr.</p>
  <a class="cbd-go" id="cbdGo" href="${SHOP}/cart">Commander <span aria-hidden="true">→</span></a>
  <div class="cbd-pay" aria-label="Moyens de paiement"><span>CB</span><span>VISA</span><span>Mastercard</span><span>PayPal</span><span>Apple Pay</span><span>Klarna</span></div>
 </div>
</aside>
<div class="cbd-toast" id="cbdTo" role="status" aria-live="polite"></div>`;
document.body.appendChild(wrap);
const $=id=>document.getElementById(id);
const dr=$('cbd'),ov=$('cbdOv');
let lastFocus=null;
function open(){lastFocus=document.activeElement;dr.classList.add('on');ov.classList.add('on');dr.setAttribute('aria-hidden','false');setTimeout(()=>$('cbdX').focus(),50)}
function close(){dr.classList.remove('on');ov.classList.remove('on');dr.setAttribute('aria-hidden','true');if(lastFocus&&lastFocus.focus)lastFocus.focus()}
$('cbdX').onclick=close;ov.onclick=close;addEventListener('keydown',e=>{if(e.key==='Escape'&&dr.classList.contains('on'))close()});

function render(){
 const n=cart.reduce((a,i)=>a+i.q,0),tot=cart.reduce((a,i)=>a+i.q*i.p,0);
 document.querySelectorAll('.cb-n').forEach(b=>{b.textContent=n;b.classList.toggle('on',n>0)});
 document.querySelectorAll('.cb-cart').forEach(b=>b.setAttribute('aria-label',`Ouvrir le panier, ${n} article${n>1?'s':''}`));
 $('cbdF').style.display=n?'':'none';
 $('cbdL').innerHTML=n?cart.map((i,k)=>`<div class="cbd-it"><img src="${esc(i.img)}" alt=""><div><div class="n">${esc(i.n)}</div><div class="v">${esc(i.v||'')}</div><div class="cbd-q"><button type="button" data-k="${k}" data-d="-1" aria-label="Retirer un">−</button><span>${i.q}</span><button type="button" data-k="${k}" data-d="1" aria-label="Ajouter un">+</button></div></div><div class="p">${eur(i.p*i.q)}<button class="rm" type="button" data-rm="${k}">Supprimer</button></div></div>`).join('')
  :`<div class="cbd-e"><p>Votre panier est vide.</p><a href="produit.html">Choisir mon gloss</a></div>`;
 $('cbdS').textContent=eur(tot);
 $('cbdGo').href=n?SHOP+'/cart/'+cart.map(i=>i.id+':'+i.q).join(','):SHOP+'/cart';
}
$('cbdL').addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.rm!=null){cart.splice(+b.dataset.rm,1)}
 else{const it=cart[+b.dataset.k];it.q=Math.max(0,Math.min(20,it.q+ +b.dataset.d));if(!it.q)cart.splice(+b.dataset.k,1)}
 save();render();
});
let tt;
function add(it){
 const f=cart.find(c=>c.id===it.id);if(f)f.q=Math.min(20,f.q+(it.q||1));else cart.push({id:it.id,n:it.n,v:it.v,p:it.p,img:it.img,q:it.q||1});
 save();render();
 const to=$('cbdTo');to.innerHTML=`<span aria-hidden="true">✓</span> ${esc(it.n)} ajouté au panier`;to.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>to.classList.remove('on'),2200);
 document.querySelectorAll('.cb-cart').forEach(c=>{c.classList.remove('bump');void c.offsetWidth;c.classList.add('bump')});
 setTimeout(open,350);
}
document.addEventListener('click',e=>{
 const o=e.target.closest('[data-cart-open]');if(o){e.preventDefault();open();return}
 const a=e.target.closest('[data-add]');if(a){e.preventDefault();add({id:a.dataset.add,n:a.dataset.name,v:a.dataset.variant,p:+a.dataset.price,img:a.dataset.img})}
});
window.CBCart={add,open,close};
render();
})();
