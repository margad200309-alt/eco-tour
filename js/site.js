/* ECU Tour — shared behaviour: language, header, menu, page renderers */
{
const D=window.ECU, DICT=window.DICT||{};
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const CFG=window.ECU_CFG||{whatsapp:"",email:""};
const _qp=new URLSearchParams(location.search).get("lang");
if(_qp==="en"||_qp==="mn")store.set("ecu-lang",_qp);
const _st=store.get("ecu-lang");
let lang=_st==="en"||_st==="mn"?_st:((navigator.languages&&navigator.languages[0]||navigator.language||"mn").toLowerCase().startsWith("mn")?"mn":"en");
const page=document.body.dataset.page;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const L=(k)=>{const e=DICT[k];return e?e[lang==="en"?1:0]:k};
const T=t=>Object.assign({},t,t[lang]);
const CAT=c=>D.cats[lang][c];
const usd=n=>"US$"+n.toLocaleString("en-US");
const ARR='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10h14M12 5l5 5-5 5"/></svg>';
const CHEV='<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 3l4 4-4 4"/></svg>';
const WD={mn:["Ням","Даваа","Мягмар","Лхагва","Пүрэв","Баасан","Бямба"],en:["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]};
const MON={mn:m=>`${m}-р сар`,en:m=>["January","February","March","April","May","June","July","August","September","October","November","December"][m-1]};
const MONS={en:["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]};
const dParts=s=>{const [y,m,d]=s.split("-").map(Number);return {y,m,d,w:new Date(y,m-1,d).getDay()}};
const fmtDate=s=>{const p=dParts(s);return lang==="en"?`${WD.en[p.w]} ${p.d} ${MONS.en[p.m-1]} ${p.y}`:`${p.y} оны ${p.m}-р сарын ${p.d}, ${WD.mn[p.w]}`};
const tourUrl=id=>`tour-${id}.html`;

/* ---------- static text ---------- */
const applyStatic=()=>{
  document.documentElement.lang=lang;
  const b=document.body;document.title=lang==="en"?b.dataset.titleEn:b.dataset.titleMn;
  document.querySelectorAll("[data-t]").forEach(el=>{const v=L(el.dataset.t);if(el.dataset.html!==undefined)el.innerHTML=v;else el.textContent=v});
  for(const a of ["placeholder","alt","aria-label"]){document.querySelectorAll(`[data-t-${a}]`).forEach(el=>el.setAttribute(a,L(el.getAttribute(`data-t-${a}`))))}
  document.querySelectorAll("[data-lang]").forEach(x=>x.setAttribute("aria-pressed",x.dataset.lang===lang));
  document.querySelectorAll("[data-tn]").forEach(x=>{const t=D.tours.find(y=>y.id===x.dataset.tn);if(t)x.textContent=t[lang].name});
};

/* ---------- header & menu ---------- */
const hdr=document.querySelector(".hdr");
const onScroll=()=>hdr.classList.toggle("sc",scrollY>24);
const mbar=document.querySelector(".mbar");
const onScroll2=()=>{if(mbar)mbar.classList.toggle("on",scrollY>window.innerHeight*.6&&!document.body.classList.contains("menu-open"))};
addEventListener("scroll",()=>{onScroll();onScroll2()},{passive:true});onScroll();onScroll2();
const burger=document.querySelector(".burger"),sheet=document.querySelector(".sheet");
const setMenu=o=>{document.body.classList.toggle("menu-open",o);burger.setAttribute("aria-expanded",o);sheet.setAttribute("aria-hidden",!o);sheet.inert=!o;if(o)sheet.querySelector(".snav a").focus();else burger.focus()};
sheet.inert=true;
burger.addEventListener("click",()=>setMenu(!document.body.classList.contains("menu-open")));
const scrim=document.querySelector(".scrim"),sx=document.querySelector(".sx");
if(scrim)scrim.addEventListener("click",()=>setMenu(false));
if(sx)sx.addEventListener("click",()=>setMenu(false));
addEventListener("keydown",e=>{if(e.key==="Escape"&&document.body.classList.contains("menu-open"))setMenu(false)});
document.querySelectorAll(`.snav a,.hdr .hcta`).forEach(a=>{if(a.dataset.p===page)a.setAttribute("aria-current","page")});

/* ---------- renderers ---------- */
const R={};
const PIN='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>';
const ROUTE='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="6" r="2.2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/></svg>';
const card=(t,cls="")=>`<a class="tcard ${cls}" href="${tourUrl(t.id)}"><div class="frame"><picture><source type="image/webp" srcset="img/${t.img}-800.webp 800w, img/${t.img}.webp 1200w" sizes="(max-width:700px) 90vw, 40vw"><img src="img/${t.img}-800.jpg" srcset="img/${t.img}-800.jpg 800w, img/${t.img}.jpg 1200w" sizes="(max-width:700px) 90vw, 40vw" alt="${esc(t.name)}" loading="lazy" decoding="async" width="1200" height="900"></picture></div><div class="tbd"><h3>${esc(t.name)}</h3><ul class="meta"><li><i>${PIN}</i>${esc(CAT(t.cat))}</li><li><i>${ROUTE}</i>${t.days} ${L("u.days")}</li></ul><p>${esc(t.sum)}</p><div class="foot"><span class="price"><small>${L("u.from")}</small>${usd(t.price)}</span><span class="more">${L("u.itin")}${ARR}</span></div></div></a>`;

R.home=()=>{const el=document.getElementById("featured");if(!el)return;el.innerHTML=["gobi","khuvsgul","eagle"].map((id,i)=>card(T(D.tours.find(t=>t.id===id)),"f"+i)).join("")};

R.tours=()=>{
  const tabs=document.getElementById("tabs"),grid=document.getElementById("grid");
  const cats=["All",...new Set(D.tours.map(t=>t.cat))];
  const cur=()=>{const h=decodeURIComponent(location.hash.slice(1));return cats.includes(h)?h:"All"};
  const draw=()=>{const c=cur();tabs.innerHTML=cats.map(k=>`<a href="#${k}" class="tab" ${k===c?'aria-current="true"':""}>${esc(CAT(k))}<sup>${k==="All"?D.tours.length:D.tours.filter(t=>t.cat===k).length}</sup></a>`).join("");
    const list=D.tours.filter(t=>c==="All"||t.cat===c).map(T);grid.innerHTML=list.map(t=>card(t)).join("")||`<p class="lead">${L("u.empty")}</p>`};
  addEventListener("hashchange",draw);R._redraw=draw;draw();
};

R.tour=()=>{
  const id=document.body.dataset.tour,t=T(D.tours.find(x=>x.id===id));
  const set=(i,h)=>{const el=document.getElementById(i);if(el)el.innerHTML=h};
  const hi=document.querySelector(".thero img");if(hi)hi.alt=t.name;
  set("t-name",esc(t.name));set("t-sum",esc(t.sum));
  set("t-meta",`<span>${esc(CAT(t.cat))}</span><span>${t.days} ${L("u.days")}</span>`);
  const TODO=`<span class="todo">${L("todo")}</span>`;
  set("t-facts",[[L("u.duration"),`${t.days} ${L("u.days")}`],[L("u.fromP"),usd(t.price)],[L("u.groupS"),L("u.groupV")],[L("u.diff"),TODO],[L("u.season"),esc(t.season)],[L("u.region"),esc(t.region)]].map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join(""));
  set("b-price",`<small>${L("u.fromP")}</small>${usd(t.price)}`);
  const nd=D.deps.find(d=>d.id===id);
  set("b-facts",[[L("u.duration"),`${t.days} ${L("u.days")}`],[L("u.groupS"),L("u.groupV")],[L("u.nextd"),nd?fmtDate(nd.date):L("u.ondemand")]].map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join(""));
  set("t-trans",esc(t.transport));
  const a2=document.getElementById("t-ask2");if(a2)a2.href=`plan.html#${id}`;
  const mb=document.querySelector(".mbar");if(mb){mb.querySelector(".btn").href=`plan.html#${id}`;let mp=mb.querySelector(".mprice");if(!mp){mp=document.createElement("div");mp.className="mprice";mb.prepend(mp)}mp.innerHTML=`<small>${L("u.from")}</small>${usd(t.price)}`}
  set("t-route",t.route.map(r=>`<li>${esc(r)}</li>`).join(""));
  set("t-days",t.it.map((d,i)=>`<li class="rv"><span class="dn">${L("u.day")} ${i+1}</span><div><h3>${esc(d[0])}</h3><p>${esc(d[1])}</p></div></li>`).join(""));
  set("t-stay",esc(t.stay));set("t-group",L("u.group"));
  const deps=D.deps.map((d,i)=>({...d,i})).filter(d=>d.id===id);
  set("t-deps",deps.length?deps.map(d=>`<li><span>${fmtDate(d.date)}</span><span class="${d.seats<=3?"few":""}">${d.seats<=3?L("u.few").replace("{n}",d.seats):L("u.open").replace("{n}",d.seats)}</span><a class="more" href="plan.html#dep-${d.i}">${L("u.choose")}${ARR}</a></li>`).join(""):`<li><span>${L("u.nodep")}</span><a class="more" href="plan.html#${id}">${L("u.private")}${ARR}</a></li>`);
  const ix=D.tours.findIndex(x=>x.id===id),nx=T(D.tours[(ix+1)%D.tours.length]);
  set("t-next",`<a href="${tourUrl(nx.id)}" class="next"><span class="small">${L("u.next")}</span><span class="display">${esc(nx.name)}</span>${ARR}</a>`);
  document.getElementById("t-ask").href=`plan.html#${id}`;
  document.body.dataset.titleMn=`${D.tours[ix].mn.name} — ECU Tour`;document.body.dataset.titleEn=`${D.tours[ix].en.name} — ECU Tour`;document.title=lang==="en"?document.body.dataset.titleEn:document.body.dataset.titleMn;
};

R.departures=()=>{
  const el=document.getElementById("deps");const by={};
  D.deps.forEach((d,i)=>{const p=dParts(d.date);(by[p.m]=by[p.m]||[]).push({...d,i,p})});
  el.innerHTML=Object.keys(by).sort((a,b)=>a-b).map(m=>`<section class="month rv"><h2>${MON[lang](+m)}<span>2027</span></h2><ol>${by[m].map(d=>{const t=T(D.tours.find(x=>x.id===d.id));return `<li><div class="day"><b>${d.p.d}</b><span>${WD[lang][d.p.w]}</span></div><div class="nm"><a href="${tourUrl(t.id)}">${esc(t.name)}</a><span class="small">${esc(CAT(t.cat))} · ${t.days} ${L("u.days")}</span></div><div class="pr">${usd(t.price)}<span class="small">${L("u.pp")}</span></div><div class="st ${d.seats<=3?"few":""}">${d.seats<=3?L("u.few").replace("{n}",d.seats):L("u.open").replace("{n}",d.seats)}</div><a class="btn ghost sm" href="plan.html#dep-${d.i}">${L("u.choose")}</a></li>`}).join("")}</ol></section>`).join("");
};

R.plan=()=>{
  const f=document.getElementById("req"),sel=document.getElementById("p-tour"),dep=document.getElementById("p-dep");
  if(f.dataset.endpoint){const n=document.getElementById("p-note");if(n)n.hidden=true}
  const fill=()=>{const v=sel.value,dv=dep.value;
    sel.innerHTML=`<option value="">${L("u.undecided")}</option>`+D.tours.map(T).map(t=>`<option value="${t.id}">${esc(t.name)}</option>`).join("")+`<option value="custom">${L("u.custom")}</option>`;sel.value=v;
    dep.innerHTML=`<option value="">${L("u.anydate")}</option>`+D.deps.map((d,i)=>{const t=T(D.tours.find(x=>x.id===d.id));return `<option value="${i}">${fmtDate(d.date)} — ${esc(t.name)}</option>`}).join("");dep.value=dv};
  fill();R._refill=fill;
  const fromHash=()=>{const h=decodeURIComponent(location.hash.slice(1));if(!h)return;if(h.startsWith("dep-")){const i=+h.slice(4);if(D.deps[i]){dep.value=String(i);sel.value=D.deps[i].id}}else if(D.tours.some(t=>t.id===h)){sel.value=h}};
  fromHash();addEventListener("hashchange",fromHash);
  dep.addEventListener("change",()=>{const d=D.deps[+dep.value];if(d)sel.value=d.id});
  const fld=(id,msg)=>{const el=document.getElementById(id),e=document.getElementById(id+"-e");el.setAttribute("aria-invalid",msg?"true":"false");if(e)e.textContent=msg||"";return !msg};
  const out=document.getElementById("send"),st=document.getElementById("p-status"),go=document.getElementById("p-go");
  const status=(cls,msg)=>{st.hidden=!msg;st.className="status "+(cls||"");st.textContent=msg||""};
  f.addEventListener("input",e=>{if(e.target.getAttribute("aria-invalid")==="true")fld(e.target.id,"")});
  const today=new Date();today.setHours(0,0,0,0);
  const pd=document.getElementById("p-date");if(pd){const z=n=>String(n).padStart(2,"0");pd.min=`${today.getFullYear()}-${z(today.getMonth()+1)}-${z(today.getDate())}`}
  f.addEventListener("submit",async e=>{e.preventDefault();
    const v=id=>document.getElementById(id).value.trim();
    const dv=v("p-date"),dOk=!dv||new Date(dv+"T00:00")>=today;
    const checks=[["p-name",v("p-name")?"":L("e.name")],["p-mail",/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v("p-mail"))?"":L("e.mail")],["p-phone",!v("p-phone")||(/^\+?[\d\s()-]{7,}$/.test(v("p-phone"))&&v("p-phone").replace(/\D/g,"").length>=7)?"":L("e.phone")],["p-date",dOk?"":L("e.date")]];
    const bad=checks.filter(([id,m])=>!fld(id,m));
    if(bad.length){out.hidden=true;status("","");document.getElementById(bad[0][0]).focus();return}
    const ints=[...f.querySelectorAll('input[name=int]:checked')].map(x=>x.nextElementSibling.textContent);
    const tourName=sel.value&&sel.value!=="custom"?T(D.tours.find(x=>x.id===sel.value)).name:(sel.value==="custom"?L("u.custom"):"—");
    const depTxt=dep.value!==""?fmtDate(D.deps[+dep.value].date):"";
    const monthTxt=document.getElementById("p-month").selectedOptions[0].textContent;
    const payload={name:v("p-name"),email:v("p-mail"),phone:v("p-phone"),tour:sel.value||"",tour_name:tourName,departure:depTxt,start_date:dv,month:monthTxt,travellers:document.getElementById("p-pp").value,interests:ints,message:v("p-msg"),lang,source:location.pathname};
    const lines=[`${L("f.name")}: ${payload.name}`,`${L("f.mail")}: ${payload.email}`,payload.phone?`${L("f.phone")}: ${payload.phone}`:"",`${L("f.tour")}: ${tourName}`,depTxt?`${L("p.dep")}: ${depTxt}`:"",dv?`${L("f.date")}: ${dv}`:`${L("f.when")}: ${monthTxt}`,`${L("f.pp")}: ${payload.travellers}`,ints.length?`${L("f.int")}: ${ints.join(", ")}`:"",payload.message?`${L("f.msg")}: ${payload.message}`:""].filter(Boolean);
    const body=lines.join("\n");
    document.getElementById("s-sum").textContent=body;
    document.getElementById("s-mail").href=`mailto:${CFG.email}?subject=${encodeURIComponent(L("s.subject")+" — "+payload.name)}&body=${encodeURIComponent(body)}`;
    document.getElementById("s-wa").href=`https://wa.me/${CFG.whatsapp}?text=${encodeURIComponent(body)}`;
    const ep=f.dataset.endpoint;
    if(document.getElementById("p-web").value){return}  // honeypot filled: a bot, send nothing
    if(ep){go.disabled=true;status("",L("p.sending"));
      const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),15000);
      try{const r=await fetch(ep,{method:"POST",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(payload),signal:ac.signal});
        clearTimeout(tm);
        if(!r.ok)throw new Error(r.status);status("ok",L("p.sent"));out.hidden=true;f.reset();fill();}
      catch(err){status("bad",L("p.fail"));out.hidden=false;}
      finally{go.disabled=false}
      return}
    out.hidden=false;out.focus();out.scrollIntoView({behavior:"smooth",block:"center"});
  });
  const cp=document.getElementById("s-copy");
  if(cp)cp.addEventListener("click",async()=>{const txt=document.getElementById("s-sum").textContent;
    try{await navigator.clipboard.writeText(txt);cp.textContent=L("p.copied")}
    catch(e){const rg=document.createRange();rg.selectNodeContents(document.getElementById("s-sum"));const sl=getSelection();sl.removeAllRanges();sl.addRange(rg)}});
  document.getElementById("s-edit").addEventListener("click",()=>{out.hidden=true;document.getElementById("p-name").focus()});
};

R.guide=()=>{
  const links=[...document.querySelectorAll(".toc a")];if(!links.length||!("IntersectionObserver" in window))return;
  const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){links.forEach(a=>a.removeAttribute("aria-current"));const a=links.find(a=>a.hash==="#"+e.target.id);a&&a.setAttribute("aria-current","true")}})},{rootMargin:"-30% 0px -60% 0px"});
  document.querySelectorAll(".gsec").forEach(s=>io.observe(s));
};

/* destinations: 3D coverflow (without JS it stays a swipeable row) */
R.home_strip=()=>{const s=document.getElementById("strip");if(!s)return;const cs=[...s.querySelectorAll(".cv")];if(!cs.length)return;
  let cur=Math.floor(cs.length/2);s.classList.add("on");
  const draw=()=>cs.forEach((c,i)=>{const d=i-cur,ad=Math.abs(d);
    c.style.transform=`translateX(${d*58}%) translateZ(${-ad*120}px) rotateY(${d*-14}deg) scale(${1-ad*.08})`;
    c.style.zIndex=20-ad;c.style.filter=ad?`blur(${Math.min(ad,2)*1.6}px) brightness(.85)`:"none";c.style.opacity=ad>2?0:1;
    c.tabIndex=ad?-1:0;c.setAttribute("aria-hidden",ad?"true":"false");c.style.pointerEvents=ad>2?"none":"auto"});
  const go=n=>{cur=Math.max(0,Math.min(cs.length-1,n));draw()};
  cs.forEach((c,i)=>c.addEventListener("click",e=>{if(i!==cur){e.preventDefault();go(i)}}));
  document.getElementById("s-prev").addEventListener("click",()=>go(cur-1));
  document.getElementById("s-next").addEventListener("click",()=>go(cur+1));
  s.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")go(cur-1);if(e.key==="ArrowRight")go(cur+1)});
  let x0=null;s.addEventListener("pointerdown",e=>{x0=e.clientX});
  s.addEventListener("pointerup",e=>{if(x0===null)return;const dx=e.clientX-x0;x0=null;if(Math.abs(dx)>40)go(cur+(dx<0?1:-1))});
  s.addEventListener("dragstart",e=>e.preventDefault());
  draw();};

/* hero: fading slider with autoplay, dots and arrows */
R.hero=()=>{const h=document.getElementById("hero");if(!h)return;const ss=[...h.querySelectorAll(".slide")];if(ss.length<2)return;
  const dots=document.getElementById("h-dots");let cur=0,tm=null;
  const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
  dots.innerHTML=ss.map((_,i)=>`<button type="button" aria-label="${i+1} / ${ss.length}"></button>`).join("");
  const db=[...dots.children];
  const show=n=>{cur=(n+ss.length)%ss.length;ss.forEach((s,i)=>{const on=i===cur;s.classList.toggle("on",on);s.inert=!on;s.setAttribute("aria-hidden",!on);
      if(on)s.querySelectorAll("img[loading=lazy]").forEach(im=>im.loading="eager")});
    db.forEach((b,i)=>b.setAttribute("aria-current",i===cur))};
  const play=()=>{if(reduce)return;clearInterval(tm);tm=setInterval(()=>show(cur+1),6500)};
  const stop=()=>clearInterval(tm);
  db.forEach((b,i)=>b.addEventListener("click",()=>{show(i);play()}));
  document.getElementById("h-prev").addEventListener("click",()=>{show(cur-1);play()});
  document.getElementById("h-next").addEventListener("click",()=>{show(cur+1);play()});
  h.addEventListener("mouseenter",stop);h.addEventListener("mouseleave",play);
  h.addEventListener("focusin",stop);h.addEventListener("focusout",play);
  let x0=null;h.addEventListener("touchstart",e=>{x0=e.touches[0].clientX},{passive:true});
  h.addEventListener("touchend",e=>{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(dx)>50){show(cur+(dx<0?1:-1));play()}});
  document.addEventListener("visibilitychange",()=>document.hidden?stop():play());
  show(0);
  // preload the other slides once the page has loaded
  addEventListener("load",()=>setTimeout(()=>ss.forEach(s=>s.querySelectorAll("img[loading=lazy]").forEach(im=>im.loading="eager")),1200));
  play();};

/* ---------- language switch ---------- */
const render=()=>{applyStatic();if(R[page])R[page]();if(page==="home"&&!R._strip){R.home_strip();R.hero();R._strip=1}};
document.querySelectorAll("[data-lang]").forEach(b=>b.addEventListener("click",()=>{lang=b.dataset.lang;store.set("ecu-lang",lang);
  if(page==="plan"){applyStatic();R._refill&&R._refill()}else if(page==="tours"){applyStatic();R._redraw()}else if(page==="guide"){applyStatic()}else render()}));
render();
}
