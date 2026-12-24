/* Téléphones : le jeu est toujours affiché en paysage, même si l'écran reste en portrait. */
window.Phone=(()=>{
  const E=document.documentElement,coarse=matchMedia('(pointer:coarse)'),MQ=new WeakMap();
  const P={on:false,rot:false,W:0,H:0};
  // Les règles « max-width » doivent suivre la largeur réelle du jeu, pas celle de l'écran tourné
  function media(){for(const s of document.styleSheets){let R;try{R=s.cssRules;}catch(e){continue;}
    for(const r of R){if(!r.media)continue;if(!MQ.has(r))MQ.set(r,r.media.mediaText);const t=MQ.get(r),m=/^\(max-width:\s*(\d+)px\)$/.exec(t);if(!m)continue;
      const v=P.rot?(P.W<=+m[1]?'all':'not all'):t;if(r.media.mediaText!==v)r.media.mediaText=v;}}}
  function fit(){const w=innerWidth,h=innerHeight,typing=!!document.getElementById('pseudo');
    P.on=coarse.matches&&Math.min(screen.width||w,screen.height||h)<=600;
    P.rot=coarse.matches&&h>w&&!typing;P.W=P.rot?h:w;P.H=P.rot?w:h;
    E.classList.toggle('phone',P.on);E.classList.toggle('rot',P.rot);E.classList.toggle('typing',typing);
    E.style.setProperty('--W',P.W+'px');E.style.setProperty('--H',P.H+'px');if(P.rot)scrollTo(0,0);media();}
  // position du doigt dans un élément, de 0 à 1, en tenant compte de la rotation
  P.at=(e,el)=>{const r=el.getBoundingClientRect();return P.rot?[(e.clientY-r.top)/r.height,(r.right-e.clientX)/r.width]:[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height];};
  const css=`
:root{--sal:env(safe-area-inset-left,0px);--sar:env(safe-area-inset-right,0px);--sat:env(safe-area-inset-top,0px);--sab:env(safe-area-inset-bottom,0px)}
:root.rot{--sal:env(safe-area-inset-top,0px);--sar:env(safe-area-inset-bottom,0px);--sat:env(safe-area-inset-right,0px);--sab:env(safe-area-inset-left,0px)}
.rot body{position:fixed;top:0;left:0;margin:0;width:var(--W);height:var(--H);transform-origin:0 0;transform:translateX(var(--H)) rotate(90deg)}
.rot .screen,.rot #shop{padding-left:max(16px,var(--sal));padding-right:max(16px,var(--sar))}
.phone{-webkit-text-size-adjust:100%;text-size-adjust:100%;-webkit-tap-highlight-color:transparent;overscroll-behavior:none}
.phone body{overscroll-behavior:none}
.phone button,.phone select{touch-action:manipulation}
.phone select{font-size:16px!important}
.phone #stage,.phone #scr-match,.phone #scr-replay{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.phone #stage canvas{filter:none}
.phone .screen,.phone #shop{padding:calc(var(--sat) + 12px) max(14px,var(--sar)) calc(var(--sab) + 20px) max(14px,var(--sal));overscroll-behavior:contain;-webkit-overflow-scrolling:touch}
.phone .wrap{gap:16px}
.phone .hero{padding-top:0;gap:8px}
.phone .hero h1{font-size:3rem;flex-direction:row;flex-wrap:wrap;gap:0 .25em}
.phone .lede{font-size:.95rem;line-height:1.4}
.phone .hub-head h1{font-size:2rem}
.phone .btn.big{padding:13px 20px;font-size:1.05rem}
.phone .saves{grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
.phone .card{padding:14px}
/* match */
.phone #scoreboard{top:calc(var(--sat) + 6px);gap:3px}
.phone .sb-main{font-size:1rem}.phone .sb-main .team{padding:3px 9px}.phone .sb-main .team i{margin:-3px 0}.phone .sb-main .score{padding:3px 9px;min-width:54px}
.phone .sb-sub{font-size:.7rem;letter-spacing:.05em;gap:5px}.phone .sb-sub span{padding:2px 7px;white-space:nowrap}
.phone #hud-tools{top:calc(var(--sat) + 6px);right:max(10px,var(--sar))}.phone #hud-tools .btn{padding:9px 12px}
.phone #shot-info{top:calc(var(--sat) + 6px);left:max(10px,var(--sal));max-width:calc(var(--W)*.31);padding:6px 10px}
.phone #shot-info .eyebrow{font-size:.7rem;letter-spacing:.06em}.phone #si-detail{font-size:1.15rem}.phone #si-sub,.phone #si-stats{font-size:.74rem;line-height:1.25}
.phone #feed{left:max(10px,var(--sal));bottom:calc(var(--sab) + 8px);max-width:calc(var(--W)*.45)}.phone #feed li{font-size:.78rem;padding:3px 8px}
.phone #banner{width:calc(var(--W)*.9)}.phone #banner .b-main{font-size:calc(var(--H)*.17)}.phone #banner .b-sub{font-size:.9rem;margin-top:6px}
.phone #controls{left:max(10px,var(--sal));right:max(10px,var(--sar));bottom:calc(var(--sab) + 8px);width:auto;transform:none;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:auto auto auto;gap:6px 12px;align-items:end}
.phone #scr-match:has(#banner:not([hidden])) #shot-info{display:none}
.phone #controls[hidden]{display:none}
.phone .meters{display:contents}
.phone .spinbox{background:none;border:0;grid-column:1;grid-row:1/4;justify-self:start;padding:6px 8px;gap:4px;width:104px;flex-direction:column;align-items:center;text-align:center}
.phone .meter:not(.spinbox){grid-column:2;grid-row:2;justify-self:end;width:min(230px,calc(var(--W)*.31));padding:5px 10px 8px}
.phone .meter:not(.spinbox) .bar{height:16px;border-radius:8px}
.phone #spinpad{width:clamp(54px,calc(var(--H)*.18),72px);height:clamp(54px,calc(var(--H)*.18),72px);filter:drop-shadow(0 2px 5px rgba(0,0,0,.6))}
.phone .spintxt .lbl{display:none}.phone .spintxt b{font-size:.82rem;line-height:1.1;text-shadow:0 1px 4px #000}.phone .spintxt small{font-size:.68rem;line-height:1.15;color:var(--chalk);text-shadow:0 1px 4px #000}.phone .spintxt small:not(.warn){display:none}
.phone .help.desk{display:none}
.phone .swap{position:fixed;top:calc(var(--sat) + 48px);right:max(10px,var(--sar));font-size:.74rem;padding:9px 10px}
.phone .touch{grid-column:2;grid-row:3;justify-self:end;width:min(230px,calc(var(--W)*.31))}
.phone .touch #t-shoot{display:block;padding:clamp(14px,calc(var(--H)*.055),22px) 4px;font-size:1rem;-webkit-touch-callout:none}
/* fin de match, ralentis, boutique, pseudo */
.phone #ft{padding:8px max(12px,var(--sar)) 8px max(12px,var(--sal))}
.phone .ft-card{max-height:calc(var(--H) - 16px);padding:14px 18px;gap:9px;width:min(600px,100%)}
.phone .ft-score .n{font-size:2.3rem}.phone .ft-score b{font-size:1.2rem}.phone #ft-verdict{font-size:1.5rem}
.phone .ft-card .btn.big{position:sticky;bottom:0;flex:none}
.phone .rp-top{top:calc(var(--sat) + 6px)}
.phone .rp-bar{bottom:calc(var(--sab) + 6px);width:calc(var(--W) - 24px - var(--sal) - var(--sar));padding:7px 10px;gap:6px}
.phone #rp-txt{font-size:1.05rem}.phone #rp-opp{display:none}.phone .rp-acts{flex-wrap:nowrap}.phone .rp-acts .btn{padding:9px 6px;font-size:.78rem;letter-spacing:.03em}
.phone #shop{background:#060f19}.phone #shop .shop-head{position:sticky;top:calc(0px - var(--sat) - 12px);z-index:2;background:#060f19;padding:8px 0}.phone .shop-head h2{font-size:1.9rem}
.phone #shop .shop-tabs{flex-wrap:nowrap;overflow-x:auto;padding-bottom:10px}.phone .shop-tabs button{flex:none}
.phone #pseudo{overflow:auto;padding:10px max(16px,var(--sar)) 10px max(16px,var(--sal))}
.phone #pseudo form{padding:16px;gap:10px;margin:auto}.phone #pseudo h2{font-size:1.7rem}`;
  const s=document.createElement('style');s.textContent=css;document.head.appendChild(s);
  addEventListener('resize',fit);addEventListener('orientationchange',()=>setTimeout(()=>dispatchEvent(new Event('resize')),250));
  if(window.visualViewport)visualViewport.addEventListener('resize',()=>{if(innerHeight!==(P.rot?P.W:P.H)||innerWidth!==(P.rot?P.H:P.W))dispatchEvent(new Event('resize'));});
  // clavier ouvert pour le pseudo : on remet l'écran droit, puis on revient en paysage
  new MutationObserver(()=>{if(!!document.getElementById('pseudo')!==E.classList.contains('typing'))dispatchEvent(new Event('resize'));}).observe(document.body,{childList:true});
  // appui long : ni menu, ni loupe
  document.addEventListener('contextmenu',e=>{if(P.on&&e.target.closest&&e.target.closest('#stage,#scr-match'))e.preventDefault();});
  document.addEventListener('gesturestart',e=>{if(P.on)e.preventDefault();});
  if(coarse.matches){const b=document.getElementById('btn-swap');if(b)b.textContent='⇄ Changer de tireur';}
  fit();return P;
})();
