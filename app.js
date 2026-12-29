"use strict";
const $=id=>document.getElementById(id), D=window.FISH;
const F={id:0,la:1,zh:2,en:3,fam:4,src:5,ref:6,w:7,h:8,by:9,lic:10,v:11,hue:12,avg:13,obs:14,ext:15};
// 名称、数据里的色桶、页面色相、彩度
const HUES=[["红",0,25,.09],["橙",1,52,.08],["黄",2,92,.065],["绿",3,145,.06],["青",4,195,.06],["蓝",5,250,.09],["紫",6,305,.09],["粉",7,350,.09],["墨",8,260,.008],["银",9,230,.02]];
const CHIPS=[["小丑鱼与雀鲷","Pomacentridae"],["蝴蝶鱼","Chaetodontidae"],["神仙鱼","Pomacanthidae"],["隆头鱼与鹦嘴鱼","Labridae"],["海马与海龙","Syngnathidae"],["狮子鱼与鲉","Scorpaenidae"],["青蛙鱼","Callionymidae"],["刺尾鱼","Acanthuridae"],["炮弹鱼","Balistidae"],["箱鲀","Ostraciidae"],["河鲀","Tetraodontidae"],["慈鲷","Cichlidae"],["斗鱼","Osphronemidae"],["躄鱼","Antennariidae"],["海鳝","Muraenidae"],["真鲨","Carcharhinidae"],["鲤科","Cyprinidae"]];
// 俗名 → 学名、科或目（正则）
const ALIAS={"小丑鱼":"amphiprion |premnas ","尼莫":"amphiprion |premnas ","clownfish":"amphiprion |premnas ","多莉":"paracanthurus ","蓝吊":"paracanthurus ","狮子鱼":"pterois |dendrochirus ","神仙鱼":"pomacanthidae|pterophyllum ","鹦鹉鱼":"scarus |chlorurus |sparisoma |cetoscarus ","鲨鱼":"carcharhiniformes|lamniformes|orectolobiformes|squaliformes|heterodontiformes|hexanchiformes|squatiniformes|pristiophoriformes","shark":"carcharhiniformes|lamniformes|orectolobiformes|squaliformes|heterodontiformes|hexanchiformes|squatiniformes|pristiophoriformes","大白鲨":"carcharodon ","虎鲨":"galeocerdo |heterodontus ","锤头鲨":"sphyrnidae","魔鬼鱼":"mobula ","蝠鲼":"mobula ","金枪鱼":"thunnus ","吞拿鱼":"thunnus ","三文鱼":"salmo |oncorhynchus ","鲑鱼":"salmo |oncorhynchus ","鳕鱼":"gadidae","带鱼":"trichiurus ","黄花鱼":"larimichthys ","黄鱼":"larimichthys ","沙丁鱼":"sardin","石斑鱼":"epinephelidae|epinephelus ","多宝鱼":"scophthalmus ","比目鱼":"pleuronectidae|paralichthyidae|bothidae|soleidae|cynoglossidae|scophthalmidae|achiridae|cyclopsettidae|rhombosoleidae|samaridae|psettodidae|poecilopsettidae|citharidae","鲈鱼":"lateolabrax |micropterus ","金鱼":"carassius auratus","锦鲤":"cyprinus ","鲤鱼":"cyprinus ","鲫鱼":"carassius ","草鱼":"ctenopharyngodon ","鲶鱼":"siluriformes","鲇鱼":"siluriformes","黑鱼":"channa ","泥鳅":"misgurnus |paramisgurnus ","黄鳝":"monopterus ","鳗鱼":"anguilla ","罗非鱼":"oreochromis ","食人鱼":"pygocentrus |serrasalmus ","孔雀鱼":"poecilia reticulata","灯鱼":"paracheirodon ","霓虹灯鱼":"paracheirodon ","龙鱼":"scleropages |osteoglossum ","斗鱼":"betta ","翻车鱼":"mola |masturus ","河豚":"tetraodontidae","河豚鱼":"tetraodontidae","飞鱼":"exocoetidae","鲟鱼":"acipenseridae","旗鱼":"istiophoridae|xiphias ","青蛙鱼":"synchiropus ","炮弹鱼":"balistidae","清道夫":"loricariidae"};
const ICON='<svg viewBox="0 0 64 32" aria-hidden="true"><path d="M2 5c7 2 11 5 14 8C22 6 30 3 39 3c11 0 19 6 23 13-4 7-12 13-23 13-9 0-17-3-23-10-3 3-7 6-14 8 3-7 3-15 0-22Z"/></svg>';
const store={get(){try{return new Set(JSON.parse(localStorage.getItem("fav")||"[]"))}catch{return new Set}},set(s){try{localStorage.setItem("fav",JSON.stringify([...s]))}catch{}}};
const nf=n=>n.toLocaleString("zh-CN");
let favs=store.get(), hue=null, fam=null, list=[], shown=0, cur=-1, req=0;

const S3="https://inaturalist-open-data.s3.amazonaws.com/photos/";
function url(f,size){            // size: small 240 / medium 500 / large 1024 / original 2048
  const r=f[F.ref];
  if(f[F.src]===2) return "https://commons.wikimedia.org/wiki/Special:FilePath/"+encodeURIComponent(r)+(size==="original"?"":"?width="+({small:250,medium:500,mid:960,large:1280})[size]);
  const [id,ext]=r.split("."); return (f[F.src]===3?"https://static.inaturalist.org/photos/":S3)+id+"/"+size+"."+ext;
}
const title=f=>f[F.zh]||f[F.en]||f[F.la];
const famOf=f=>D.fams[f[F.fam]];

function cell(f,i){
  const b=document.createElement("button"); b.className="cell"; b.dataset.i=i;
  const r=f[F.w]&&f[F.h]?Math.min(2.1,Math.max(.72,f[F.w]/f[F.h])):1.4;
  b.style.setProperty("--r",r.toFixed(3));
  if(f[F.src]){
    if(f[F.avg]) b.style.background="#"+f[F.avg];
    const m=new Image; m.alt=""; m.loading="lazy"; m.decoding="async";
    const px=(innerWidth<=760?190:270)*Math.max(r,1)*devicePixelRatio;
    m.onload=()=>m.classList.add("on");
    m.onerror=()=>{ if(!m.dataset.t){m.dataset.t=1;m.src=url(f,"small")} else {m.remove();b.insertAdjacentHTML("afterbegin",ICON)} };
    m.src=url(f,px>620?(f[F.src]===2?"mid":"large"):"medium"); b.append(m);
  } else b.innerHTML=ICON;
  const s=document.createElement("span"); s.textContent=title(f);
  if(title(f)!==f[F.la]){const it=document.createElement("i"); it.textContent=f[F.la]; s.append(it)}
  b.append(s); return b;
}
function more(){
  if(shown>=list.length) return;
  const fr=document.createDocumentFragment(), to=Math.min(list.length,shown+48);
  for(;shown<to;shown++) fr.append(cell(list[shown],shown));
  $("grid").append(fr);
}
function apply(){
  const words=$("q").value.trim().toLowerCase().split(/\s+/).filter(Boolean).map(w=>[w,ALIAS[w]&&new RegExp("\\b("+ALIAS[w]+")")]), ord=$("order").value, hd=$("hd").checked, onlyFav=$("fav").checked, bare=$("bare").checked;
  list=D.rows.filter(f=>{
    if(!f[F.src]&&!bare&&!onlyFav) return false;
    if(hue!==null&&f[F.hue]!==hue) return false;
    const g=famOf(f);
    if(fam&&g[0]!==fam) return false;
    if(ord!==""&&g[2]!==+ord) return false;
    if(hd&&Math.max(f[F.w],f[F.h])<1600) return false;
    if(onlyFav&&!favs.has(f[F.id])) return false;
    if(words.length){ const o=D.orders[g[2]], t=(f[F.zh]+" "+f[F.en]+" "+f[F.la]+" "+g[0]+" "+g[1]+" "+o[0]+" "+o[1]).toLowerCase(); return words.every(([w,re])=>t.includes(w)||re&&re.test(t)); }
    return true;
  });
  const by=$("sort").value;
  if(by==="common") list.sort((a,b)=>b[F.obs]-a[F.obs]);
  if(by==="name") list.sort((a,b)=>a[F.la]<b[F.la]?-1:1);
  if(by==="random") for(let i=list.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[list[i],list[j]]=[list[j],list[i]]}
  $("count").textContent=list.length?nf(list.length)+" 种鱼":onlyFav&&!favs.size?"还没有收藏。打开任意一种鱼，点“收藏”就会出现在这里。":"没有找到。换个名字，或放宽颜色和类群；也可以勾选“包含无图物种”。";
  $("grid").replaceChildren(); shown=0; more();
}
function setHue(k){
  hue=hue===k?null:k; const h=HUES.find(x=>x[1]===hue), s=document.documentElement.style;
  s.setProperty("--h",h?h[2]:205); s.setProperty("--c",h?h[3]:.055);
  for(const b of $("spectrum").children) b.setAttribute("aria-pressed",+b.dataset.k===hue);
  apply(); top_();
}
function top_(){ const y=$("bar").offsetTop; if(scrollY>y) scrollTo(0,y) }

/* 详情 */
function show(i){
  if(i<0||i>=list.length) return; cur=i; openFish(list[i]);
}
function picture(big,orig,credit){
  const m=$("d-img"), my=++req; m.hidden=false; m.src=big; $("d-orig").href=orig; $("d-orig").hidden=false; $("d-credit").textContent=credit;
  const hi=new Image; hi.onload=()=>{ if(my===req) m.src=orig }; hi.src=orig;     // 先出大图，再换成原图
}
async function openFish(f){
  const g=famOf(f), o=D.orders[g[2]], has=f[F.src]>0;
  $("d-name").textContent=title(f); $("d-latin").textContent=f[F.la]; $("d-en").textContent=f[F.en]&&f[F.en]!==title(f)?f[F.en]:"";
  const facts=[["目",(o[1]+" "+o[0]).trim()],["科",(g[1]+" "+g[0]).trim()],["观察记录",nf(f[F.obs])+" 次"]];
  if(has&&f[F.w]) facts.push(["照片尺寸",f[F.w]+" × "+f[F.h]]);
  if(f[F.ext]) facts.push(["状态","已灭绝"]);
  $("d-facts").replaceChildren(...facts.filter(x=>x[1]).flatMap(([a,b])=>{const t=document.createElement("dt"),d=document.createElement("dd");t.textContent=a;d.textContent=b;return[t,d]}));
  $("d-text").textContent=""; $("d-thumbs").replaceChildren(); $("d-credit").textContent=""; $("d-img").alt=title(f);
  $("d-none").hidden=has; $("d-img").hidden=!has; $("d-orig").hidden=!has; req++; $("d-img").removeAttribute("src");
  $("d-link").href="https://www.inaturalist.org/taxa/"+f[F.id];
  $("prev").hidden=cur<=0; $("next").hidden=cur<0||cur>=list.length-1; favLabel(f);
  const credit=f[F.src]===2?`摄影或绘图：${f[F.by]||"见原页面"}，${f[F.lic]}，维基共享资源`:`摄影：${f[F.by]||"见原页面"}，${f[F.lic]}，iNaturalist`;
  if(has) picture(url(f,"large"),url(f,"original"),credit);
  if(!$("dlg").open){ $("dlg").showModal(); document.documentElement.style.overflow="hidden" }
  $("dlg").dataset.id=f[F.id]; $("dlg").querySelector("aside").scrollTop=0;
  history.replaceState(null,"","#"+f[F.id]);
  try{                                             // 联网补充：简介与更多照片
    const j=await (await fetch(`https://api.inaturalist.org/v1/taxa/${f[F.id]}?locale=zh-CN`)).json();
    if(+$("dlg").dataset.id!==f[F.id]||!$("dlg").open) return;
    const t=j.results[0]; $("d-text").textContent=new DOMParser().parseFromString(t.wikipedia_summary||"","text/html").body.textContent;
    const ph=(t.taxon_photos||[]).map(x=>x.photo).filter(p=>p.license_code&&p.square_url&&/\/square\./.test(p.square_url)).slice(0,12);
    if(ph.length>1||(!has&&ph.length)) $("d-thumbs").replaceChildren(...ph.map(p=>{
      const b=document.createElement("button"), m=new Image; m.src=p.square_url; m.alt="另一张照片"; b.append(m);
      b.setAttribute("aria-pressed",f[F.ref].split(".")[0]===String(p.id));
      b.onclick=()=>{ $("d-none").hidden=true; for(const x of $("d-thumbs").children) x.setAttribute("aria-pressed",x===b);
        const u=s=>p.square_url.replace("/square.","/"+s+"."); picture(u("large"),u("original"),`${p.attribution}，iNaturalist`) };
      return b;
    }));
  }catch{}
}
function favLabel(f){ $("d-fav").textContent=favs.has(f[F.id])?"取消收藏":"收藏" }
function shut(){ $("dlg").close() }

function init(){
  const s=D.stats, n=s.total-s.none;
  $("lede").textContent=`${nf(s.total)} 种鱼，${nf(n)} 种有照片。点一种颜色，看看世界上有哪些鱼长成这样。`;
  $("stats").textContent=`收录 ${nf(s.total)} 个物种，涵盖 ${D.orders.length} 个目。其中 ${nf(n)} 种有可公开使用的图片，${nf(s.none)} 种暂时没有。`;
  const cnt={}, oc=Array(D.orders.length).fill(0);
  for(const f of D.rows){ if(f[F.src]) cnt[f[F.hue]]=(cnt[f[F.hue]]||0)+1; oc[famOf(f)[2]]++ }
  $("spectrum").append(...HUES.map(([name,k])=>{
    const b=document.createElement("button"); b.dataset.k=k; b.setAttribute("aria-pressed","false");
    const m=new Image; m.src=`images/hue-${k}.jpg`; m.alt=""; m.onerror=()=>m.remove();
    const t=document.createElement("span"); t.textContent=name; const c=document.createElement("small"); c.textContent=nf(cnt[k]||0)+" 种"; t.append(c);
    b.append(m,t); b.onclick=()=>setHue(k); return b;
  }));
  D.orders.map((o,i)=>[i,o]).sort((a,b)=>oc[b[0]]-oc[a[0]]).forEach(([i,o])=>$("order").add(new Option(`${o[1]||o[0]}（${nf(oc[i])}）`,i)));
  const known=new Set(D.fams.map(g=>g[0]));
  $("chips").append(...CHIPS.filter(c=>known.has(c[1])).map(([t,k])=>{
    const b=document.createElement("button"); b.textContent=t; b.setAttribute("aria-pressed","false");
    b.onclick=()=>{ fam=fam===k?null:k; $("order").value=""; for(const x of $("chips").children) x.setAttribute("aria-pressed",x===b&&!!fam); apply(); top_() };
    return b;
  }));
  let tm; $("q").oninput=()=>{ clearTimeout(tm); tm=setTimeout(()=>{apply();top_()},160) };
  $("order").onchange=()=>{ fam=null; for(const x of $("chips").children) x.setAttribute("aria-pressed","false"); apply(); top_() };
  for(const i of["sort","hd","fav","bare"]) $(i).onchange=()=>{ apply(); top_() };
  $("grid").onclick=e=>{ const c=e.target.closest(".cell"); if(c) show(+c.dataset.i) };
  $("prev").onclick=()=>show(cur-1); $("next").onclick=()=>show(cur+1); $("close").onclick=shut;
  $("d-fav").onclick=()=>{ const id=+$("dlg").dataset.id; favs.has(id)?favs.delete(id):favs.add(id); store.set(favs); favLabel([id]) };
  $("dlg").onkeydown=e=>{ if(e.key==="ArrowLeft") show(cur-1); if(e.key==="ArrowRight") show(cur+1) };
  $("dlg").onclose=()=>{ req++; delete $("dlg").dataset.id; document.documentElement.style.overflow=""; history.replaceState(null,"",location.pathname+location.search); if($("fav").checked) apply() };
  new IntersectionObserver(e=>{ if(e[0].isIntersecting) grow() },{rootMargin:"1400px"}).observe($("more"));
  function grow(){ more(); if(shown<list.length) requestAnimationFrame(()=>{ if($("more").getBoundingClientRect().top<innerHeight+1400) grow() }) }
  apply();
  const id=+location.hash.slice(1); if(id){ const f=D.rows.find(x=>x[F.id]===id); if(f){ cur=list.indexOf(f); openFish(f) } }
}
if(D) init(); else $("lede").textContent="名录没有载入：请确认 data.js 和 index.html 放在同一个文件夹里。";
