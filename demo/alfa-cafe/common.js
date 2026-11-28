/* Alfa Cafe — shared: illustrations, menu, translations, live order sync */
(function(){
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
const ls=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};
/* ---------- ILLUSTRATIONS ---------- */
let U=0;
const BG={hot:['#5a3820','#1c110a'],cold:['#2f4a3a','#0f1a14'],nar:['#3d2a4a','#140c18'],sweet:['#5a3a24','#1a0f08'],gold:['#6b4a22','#1c1209']};
function wrap(bg,inner){const u=++U,[a,b]=BG[bg];
 return `<svg viewBox="0 0 200 200" preserveAspectRatio="xMidYMid slice"><defs><radialGradient id="g${u}" cx="50%" cy="35%" r="75%"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient>
 <linearGradient id="t${u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2414"/><stop offset="1" stop-color="#1f130a"/></linearGradient></defs>
 <rect width="200" height="200" fill="url(#g${u})"/><path d="M0 150 Q100 138 200 150 V200 H0Z" fill="url(#t${u})"/><path d="M0 150 Q100 138 200 150" stroke="#c9a05a" stroke-opacity=".25" fill="none"/>
 <circle cx="40" cy="40" r="30" fill="#fff" opacity=".04"/><circle cx="165" cy="60" r="18" fill="#e8c98a" opacity=".06"/>${inner(u)}</svg>`}
const steam=(x,y)=>`<g class="steam" stroke="#fff" stroke-opacity=".7" stroke-width="2.4" fill="none" stroke-linecap="round"><path d="M${x-10} ${y}c-6-8 6-12 0-20"/><path d="M${x} ${y-2}c-6-8 6-12 0-20"/><path d="M${x+10} ${y}c-6-8 6-12 0-20"/></g>`;
const shadow=(rx=52)=>`<ellipse cx="100" cy="168" rx="${rx}" ry="9" fill="#000" opacity=".45"/>`;

const ART={
istikan:(liq='#9b2d0f',lemon)=>wrap('hot',u=>`${shadow(46)}<defs><clipPath id="c${u}"><path d="M78 74C70 104 90 114 86 136C84 150 90 160 100 160C110 160 116 150 114 136C110 114 130 104 122 74Z"/></clipPath>
 <linearGradient id="l${u}" x1="0" x2="1"><stop offset="0" stop-color="${liq}" stop-opacity=".95"/><stop offset=".5" stop-color="#e0672a"/><stop offset="1" stop-color="${liq}"/></linearGradient></defs>
 <ellipse cx="100" cy="162" rx="44" ry="10" fill="#e9e1d4"/><ellipse cx="100" cy="160" rx="36" ry="7" fill="#c9bfb0"/><path d="M60 160c0 8 80 8 80 0" stroke="#c9a05a" stroke-width="2" fill="none"/>
 <rect x="60" y="90" width="80" height="80" fill="url(#l${u})" clip-path="url(#c${u})"/>
 <path d="M78 74C70 104 90 114 86 136C84 150 90 160 100 160C110 160 116 150 114 136C110 114 130 104 122 74Z" fill="#fff" fill-opacity=".1" stroke="#fff" stroke-opacity=".55" stroke-width="1.5"/>
 <ellipse cx="100" cy="74" rx="22" ry="4" fill="none" stroke="#e8c98a" stroke-width="2.4"/><path d="M84 84c-4 18 6 26 4 46" stroke="#fff" stroke-opacity=".6" stroke-width="3" fill="none" stroke-linecap="round"/>
 <path d="M126 160l30-50" stroke="#d9c9a9" stroke-width="3" stroke-linecap="round"/>${lemon?'<circle cx="128" cy="78" r="12" fill="#e8d34a" stroke="#f6eaa0" stroke-width="2"/><path d="M128 66v24M116 78h24" stroke="#f6eaa0"/>':''}${steam(100,60)}`),
turkish:()=>wrap('hot',u=>`${shadow(54)}<ellipse cx="100" cy="158" rx="54" ry="13" fill="#f2ece2"/><ellipse cx="100" cy="155" rx="40" ry="8" fill="#d7cdbd"/><path d="M50 158c4 10 96 10 100 0" stroke="#c9a05a" stroke-width="2.5" fill="none"/>
 <path d="M70 100h60l-6 46c-2 8-46 8-48 0z" fill="#f7f2ea"/><path d="M71 112h58M73 128h54" stroke="#c9a05a" stroke-width="2.2"/><path d="M130 108c16 0 16 22-4 22" stroke="#f7f2ea" stroke-width="6" fill="none"/>
 <ellipse cx="100" cy="100" rx="30" ry="6" fill="#3a1f0e"/><ellipse cx="96" cy="99" rx="14" ry="2.5" fill="#7a4a24"/>
 <rect x="138" y="130" width="22" height="16" rx="3" fill="#7a3b1f" transform="rotate(-8 149 138)"/><rect x="141" y="126" width="16" height="6" rx="2" fill="#f2d7a8" transform="rotate(-8 149 129)"/>${steam(100,88)}`),
mug:(foam='#e8d2ae',art=true,body='#f3ede3')=>wrap('hot',u=>`${shadow(58)}<ellipse cx="100" cy="160" rx="58" ry="12" fill="#ece5d9"/><path d="M52 160c4 9 92 9 96 0" stroke="#c9a05a" stroke-width="2" fill="none"/>
 <path d="M140 104c24-2 24 34-2 32" stroke="${body}" stroke-width="8" fill="none"/>
 <path d="M56 96h88v22c0 26-20 40-44 40s-44-14-44-40z" fill="${body}"/><path d="M62 108c2 30 18 42 26 44" stroke="#fff" stroke-opacity=".7" stroke-width="4" fill="none" stroke-linecap="round"/>
 <ellipse cx="100" cy="96" rx="44" ry="11" fill="#6b3b1c"/><ellipse cx="100" cy="96" rx="40" ry="9" fill="${foam}"/>
 ${art?'<path d="M100 104c-14-8-12-16-4-16 3 0 4 3 4 5 0-2 1-5 4-5 8 0 10 8-4 16z" fill="#8a5129"/><path d="M84 96c6-3 10 3 16-1s10 2 16-1" stroke="#a8693a" stroke-width="1.5" fill="none"/>':''}${steam(100,80)}`),
tall:(c1,c2,g='')=>wrap('cold',u=>`${shadow(40)}<defs><linearGradient id="j${u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient>
 <clipPath id="k${u}"><path d="M68 52h64l-8 110c-1 5-47 5-48 0z"/></clipPath></defs>
 <rect x="60" y="66" width="80" height="100" fill="url(#j${u})" clip-path="url(#k${u})"/>
 ${g.includes('ice')?'<g fill="#fff" fill-opacity=".35" stroke="#fff" stroke-opacity=".6"><rect x="80" y="72" width="18" height="18" rx="4" transform="rotate(12 89 81)"/><rect x="102" y="80" width="17" height="17" rx="4" transform="rotate(-14 110 88)"/><rect x="88" y="98" width="16" height="16" rx="4" transform="rotate(20 96 106)"/></g>':''}
 ${g.includes('bub')?'<g fill="#fff" fill-opacity=".5"><circle cx="86" cy="130" r="2"/><circle cx="110" cy="118" r="1.6"/><circle cx="98" cy="146" r="2.4"/><circle cx="114" cy="140" r="1.4"/></g>':''}
 ${g.includes('mint')?'<g fill="#3e9b52"><path d="M86 110q8-12 16 0q-8 8-16 0z"/><path d="M100 132q10-10 16 2q-10 6-16-2z"/></g>':''}
 <path d="M68 52h64l-8 110c-1 5-47 5-48 0z" fill="#fff" fill-opacity=".08" stroke="#fff" stroke-opacity=".6" stroke-width="1.5"/><path d="M76 60l6 96" stroke="#fff" stroke-opacity=".5" stroke-width="4" stroke-linecap="round"/>
 ${g.includes('cream')?'<path d="M66 54c0-22 68-22 68 0z" fill="#fbf3e6"/><path d="M76 44c8-6 40-6 48 0" stroke="#e9dccb" stroke-width="3" fill="none"/><circle cx="100" cy="28" r="7" fill="#c0262b"/><path d="M100 22c2-8 8-10 10-10" stroke="#3e7a3a" stroke-width="2" fill="none"/>':''}
 <path d="M114 20l-10 120" stroke="${g.includes('cream')?'#c9a05a':'#e8c98a'}" stroke-width="5" stroke-linecap="round"/>
 ${g.includes('orange')?'<circle cx="134" cy="56" r="17" fill="#f39a1e" stroke="#ffd27a" stroke-width="3"/><path d="M134 40v32M118 56h32M123 45l22 22M145 45l-22 22" stroke="#ffd27a" stroke-width="1.2"/>':''}
 ${g.includes('lemon')?'<circle cx="134" cy="56" r="15" fill="#d9df4a" stroke="#f3f6a8" stroke-width="3"/><path d="M134 42v28M120 56h28" stroke="#f3f6a8" stroke-width="1.2"/>':''}`),
hookah:(acc='#7b3fa0',acc2='#c78ae8')=>wrap('nar',u=>`${shadow(46)}<defs><radialGradient id="v${u}" cx="40%" cy="35%"><stop offset="0" stop-color="${acc2}"/><stop offset="1" stop-color="${acc}"/></radialGradient></defs>
 <g class="steam" stroke="#fff" stroke-opacity=".5" stroke-width="5" fill="none" stroke-linecap="round"><path d="M100 30c-10-8 8-14-2-24"/><path d="M108 32c-10-8 8-14-2-24"/><path d="M92 32c-10-8 8-14-2-24"/></g>
 <path d="M88 34h24l-4 12h-16z" fill="#b5651d"/><circle cx="96" cy="33" r="3" fill="#ff7a2a"/><circle cx="104" cy="34" r="3" fill="#ffb02a"/>
 <ellipse cx="100" cy="50" rx="22" ry="5" fill="#d6b06a"/><rect x="96" y="50" width="8" height="58" fill="#d6b06a"/><circle cx="100" cy="72" r="6" fill="#e8c98a"/><circle cx="100" cy="92" r="5" fill="#e8c98a"/>
 <path d="M104 100c30 0 44 20 30 46c-6 10 4 18 18 12" stroke="#2a1a12" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="146" y="152" width="18" height="6" rx="3" fill="#d6b06a" transform="rotate(-20 155 155)"/>
 <path d="M84 110h32c14 10 18 24 14 36c-4 12-16 20-30 20s-26-8-30-20c-4-12 0-26 14-36z" fill="url(#v${u})"/><path d="M78 128c2-8 8-14 14-16" stroke="#fff" stroke-opacity=".6" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="100" cy="110" rx="16" ry="3" fill="#e8c98a"/>`),
kunafa:()=>wrap('sweet',u=>`${shadow(64)}<ellipse cx="100" cy="150" rx="70" ry="18" fill="#ece5d9"/><ellipse cx="100" cy="146" rx="58" ry="13" fill="#d9cfbf"/>
 <defs><radialGradient id="o${u}" cx="45%" cy="40%"><stop offset="0" stop-color="#ffb347"/><stop offset="1" stop-color="#c85a12"/></radialGradient></defs>
 <path d="M48 130c0 14 104 14 104 0v-12H48z" fill="#e6dccb"/><ellipse cx="100" cy="118" rx="52" ry="14" fill="url(#o${u})"/>
 <g stroke="#ffd08a" stroke-opacity=".6" stroke-width="1.2" fill="none"><path d="M60 116q20 6 40-2t40 2"/><path d="M66 122q20 4 34-2t36 2"/><path d="M70 112q16 4 30-2t30 2"/></g>
 <g fill="#5aa34a"><circle cx="90" cy="114" r="3"/><circle cx="104" cy="120" r="2.6"/><circle cx="114" cy="112" r="2.4"/><circle cx="98" cy="108" r="2"/></g><ellipse cx="86" cy="112" rx="14" ry="3" fill="#fff" opacity=".25"/>`),
cheese:()=>wrap('sweet',u=>`${shadow(60)}<ellipse cx="100" cy="152" rx="66" ry="16" fill="#ece5d9"/>
 <path d="M50 130l50-40 56 30v18l-56 22-50-12z" fill="#fff4dc"/><path d="M50 130l50 18 56-28v18l-56 22-50-12z" fill="#f4e3bf"/><path d="M50 142l50 12 56-18v8l-56 20-50-12z" fill="#b27a3f"/>
 <path d="M50 130l50-40 56 30-56 28z" fill="#7a1430"/><g fill="#3d0a1a"><circle cx="96" cy="110" r="6"/><circle cx="112" cy="118" r="5"/><circle cx="86" cy="124" r="4.5"/></g><g fill="#c0262b"><circle cx="104" cy="104" r="4"/><circle cx="122" cy="124" r="4"/></g><path d="M72 120l26-20" stroke="#fff" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>`),
brownie:()=>wrap('sweet',u=>`${shadow(60)}<rect x="40" y="140" width="120" height="18" rx="9" fill="#ece5d9"/>
 <path d="M58 120l42-14 42 14v22l-42 12-42-12z" fill="#3a1d0c"/><path d="M58 120l42 12 42-12-42-14z" fill="#5a2e14"/><g fill="#2a1408"><circle cx="80" cy="118" r="2"/><circle cx="118" cy="120" r="2.4"/></g>
 <ellipse cx="102" cy="104" rx="22" ry="18" fill="#fbf1de"/><path d="M82 108c6 6 34 6 40 0" stroke="#efe0c4" stroke-width="3" fill="none"/><path d="M90 94c4-6 14-6 18 0" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>
 <path d="M88 100c4 10 10 4 14 14s10 0 14 6" stroke="#5a2e14" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M126 92l10-24" stroke="#d9c9a9" stroke-width="3"/><circle cx="137" cy="66" r="4" fill="#d9c9a9"/>`)
};


/* ---------- MENU (tr / ar) ---------- */
const MENU=[
 {id:'hot',tr:'Sıcak',ar:'حارة',opts:true,items:[
  ['tea','Irak Çayı','شاي عراقي','Kakuleli, kömür ateşinde demlenmiş','استكان مهيّل على الفحم',1000,()=>ART.istikan(),1],
  ['tea2','Basra Limonlu Çay','شاي حامض','Kurutulmuş Basra limonu ile','نومي بصرة مغلي',1500,()=>ART.istikan('#7a3d0a',1)],
  ['turk','Türk Kahvesi','قهوة تركية','Taze kavrulmuş, lokum ile','محمّصة طازجة مع راحة',3000,()=>ART.turkish(),1],
  ['capp','Cappuccino','كابتشينو','Yoğun köpük, latte art','رغوة كثيفة ورسمة قلب',4000,()=>ART.mug()],
  ['latte','Latte','لاتيه','Espresso ve buharda süt','إسبريسو مع حليب مبخّر',4500,()=>ART.mug('#f1e0c2')],
  ['nes','Nescafé','نسكافيه','Sütlü','بالحليب',3000,()=>ART.mug('#a8693a',false)]]},
 {id:'cold',tr:'Soğuk',ar:'باردة',items:[
  ['mojito','Mojito','موهيتو','Limon, nane ve soda','ليمون، نعناع وصودا',5000,()=>ART.tall('#d8f0a0','#6fae4a','ice mint bub lemon'),1],
  ['oj','Portakal Suyu','عصير برتقال','Taze sıkılmış','برتقال طازج معصور',4000,()=>ART.tall('#ffc04a','#e8730f','orange')],
  ['lemon','Naneli Limonata','ليمون نعناع','Buzlu ve ferah','مثلّج ومنعش',3500,()=>ART.tall('#e9f2a0','#9cc84a','ice mint lemon')],
  ['shake','Milkshake','ميلك شيك','Çikolatalı, kremalı','شوكولاتة مع كريمة',5000,()=>ART.tall('#8a5129','#4a2410','cream')],
  ['ice','Buzlu Kahve','آيس كوفي','Karamel ve süt','كراميل وحليب',5000,()=>ART.tall('#c89a6a','#6b3b1c','ice')]]},
 {id:'nar',tr:'Nargile',ar:'نركيلة',items:[
  ['n1','Çift Elma','تفاحتين','Klasik aroma','النكهة الكلاسيكية',8000,()=>ART.hookah('#8a1f1f','#e06a5a'),1],
  ['n2','Üzüm Nane','عنب نعناع','Serin üzüm ve nane','عنب بارد مع نعناع',8000,()=>ART.hookah('#5b2d8a','#b48ae8')],
  ['n3','Karpuz Nane','بطيخ نعناع','Yazlık ve ferah','صيفي ومنعش',8000,()=>ART.hookah('#1f7a4a','#7ae0a0')],
  ['n4','Tarçınlı Sakız','علكة قرفة','Yumuşak ve özel','ناعمة ومميزة',8000,()=>ART.hookah('#1f4a8a','#7aa8e8')],
  ['n5','VIP Nargile','نركيلة VIP','Doğal meyve lülesi','رأس فواكه طبيعي',15000,()=>ART.hookah('#a8741f','#f0d08a')]]},
 {id:'sweet',tr:'Tatlılar',ar:'حلويات',items:[
  ['kun','Künefe','كنافة','Peynirli ve fıstıklı','بالجبن والفستق',5000,()=>ART.kunafa(),1],
  ['cheese','Cheesecake','تشيز كيك','Orman meyveli sos','بصوص التوت',6000,()=>ART.cheese()],
  ['brown','Brownie','براونيز','Sıcak, dondurmalı','دافي مع آيس كريم',6000,()=>ART.brownie()]]}
].map(c=>({...c,items:c.items.map(([id,tr,ar,dtr,dar,p,art,top])=>({id,tr,ar,dtr,dar,p,art,top,cat:c.id}))}));
const ITEMS=Object.fromEntries(MENU.flatMap(c=>c.items).map(i=>[i.id,i]));
const SUGAR={tr:['Sade','Orta','Şekerli'],ar:['سادة','وسط','حلو']};

/* ---------- LANGUAGE ---------- */
let LANG=ls('alfa-lang')==='ar'?'ar':'tr';
const fmt=n=>(+n).toLocaleString('en-US')+(LANG==='ar'?' د.ع':' IQD');
function setLang(l,dict,render){LANG=l;ls('alfa-lang',l);document.documentElement.lang=l;document.documentElement.dir=l==='ar'?'rtl':'ltr';
  $$('[data-t]').forEach(e=>e.textContent=dict[l][e.dataset.t]);$$('[data-tp]').forEach(e=>e.placeholder=dict[l][e.dataset.tp]);
  $$('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.lang===l));render&&render()}

/* ---------- LIVE SYNC ----------
   Cross-device: ntfy.sh pub/sub (demo only; swap for your own server/PHP+MySQL in production).
   Same device: BroadcastChannel + localStorage. Every event is idempotent. */
const TOPIC='alfacafe-nx7q2m9k4v';
const RANK={new:0,prep:1,way:2,done:3};
const orders=new Map();const subs=[];let bc=null;try{bc=new BroadcastChannel('alfa3')}catch(e){}
const DAY=12*3600e3;
function apply(ev,src){
  if(!ev||typeof ev!=='object')return;
  if(ev.type==='order'&&ev.o&&ev.o.id&&!orders.has(ev.o.id)){if(Date.now()-ev.o.t>DAY)return;orders.set(ev.o.id,{...ev.o,status:ev.o.status||'new'})}
  else if(ev.type==='status'&&orders.has(ev.id)){const o=orders.get(ev.id);if(RANK[ev.status]>RANK[o.status])o.status=ev.status;else return}
  else return;
  subs.forEach(f=>f(ev,src));
}
function localLog(){try{return JSON.parse(localStorage.getItem('alfa-log3')||'[]')}catch(e){return[]}}
function publish(ev){
  ev.at=Date.now();apply(ev,'me');
  const log=localLog().filter(e=>Date.now()-e.at<DAY);log.push(ev);ls('alfa-log3',JSON.stringify(log.slice(-400)));
  bc&&bc.postMessage(ev);
  fetch('https://ntfy.sh/'+TOPIC,{method:'POST',body:JSON.stringify(ev)}).catch(()=>{});
}
function connect(){
  localLog().forEach(e=>apply(e,'init'));
  bc&&(bc.onmessage=m=>apply(m.data,'live'));
  addEventListener('storage',e=>{if(e.key==='alfa-log3')localLog().forEach(x=>apply(x,'live'))});
  let es,retry=1000,opened=0;
  const open=()=>{try{es=new EventSource('https://ntfy.sh/'+TOPIC+'/sse?since=12h');
    es.onopen=()=>{retry=1000;opened=Date.now()};
    es.onmessage=m=>{try{const d=JSON.parse(m.data);if(d.event&&d.event!=='message')return;apply(JSON.parse(d.message),Date.now()-opened<2500?'init':'live')}catch(e){}};
    es.onerror=()=>{es.close();setTimeout(open,retry=Math.min(retry*2,30000))}}catch(e){}};
  open();
}
const on=f=>subs.push(f);
const newId=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);

window.ALFA={$,$$,esc,buzz,ls,MENU,ITEMS,SUGAR,ART,fmt,setLang,get lang(){return LANG},orders,publish,connect,on,newId,RANK};
})();
