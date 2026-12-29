"""合并所有来源 → site/data.js"""
import json,sys,csv,re,pathlib,math
W,OUT=map(pathlib.Path,sys.argv[1:3])
t2s={}
for l in open(W/"ts.txt",encoding="utf8"):
    p=l.rstrip("\n").split("\t")
    if len(p)==2 and len(p[0])==1:
        s=p[1].split(" ")[0]
        if len(s)==1 and ord(s)<0x10000: t2s[p[0]]=s
S=lambda s:"".join(t2s.get(c,c) for c in s)
cjk=lambda s:bool(s and re.search("[\u4e00-\u9fff]",s))
zh={}
for r in csv.DictReader(open(W/"zh.csv",encoding="utf8")):
    n=r["zh"]
    if cjk(n) and (r["name"] not in zh or n==S(n)): zh[r["name"]]=S(n)
G=json.load(open(W/"raw_groups.json"))
opt=lambda f:json.load(open(W/f)) if (W/f).exists() else {}
com,obs=opt("commons.json"),opt("obs_photos.json")
col={}
for l in open(W/"color.jsonl"): i,v,k,a=json.loads(l); col[i]=(v,k,a)
orders,fams={},{}; rows=[]; st=dict(inat=0,obs=0,wiki=0,none=0,zh=0,hd=0)
def gname(g): z=S(g["preferred_common_name"] or ""); return z if cjk(z) else ""
for l in open(W/"raw_species.jsonl"):
    r=json.loads(l); i=r["id"]; o=f=c=None
    for a in r["ancestor_ids"]:
        g=G.get(str(a))
        if g:
            if g["rank"]=="order": o=g
            elif g["rank"]=="family": f=g
            else: c=g
    o=o or c or dict(id=0,name="Incertae sedis",preferred_common_name="分类未定"); f=f or dict(id=0,name="",preferred_common_name="")
    oi=orders.setdefault(o["id"],[len(orders),o["name"],gname(o)])[0]
    fi=fams.setdefault((f["id"],oi),[len(fams),f["name"],gname(f),oi])[0]
    pn=S(r.get("preferred_common_name") or ""); z=pn if cjk(pn) else zh.get(r["name"],"")
    en=r.get("english_common_name") or ""
    p=r.get("default_photo") or {}; src=0; ref=by=lic=""; w=h=0
    if not p.get("license_code") and str(i) in obs: p=obs[str(i)]; kind="obs"
    else: kind="inat"
    if p.get("license_code"):
        u=p.get("square_url") or p["url"]; d=p.get("original_dimensions") or {}
        src=1; ref=f'{p["id"]}.{u.rsplit(".",1)[1].split("?")[0]}'; w,h=d.get("width") or 0,d.get("height") or 0
        by=p.get("attribution_name") or re.sub(r"^\(c\) |, (some|no) rights.*$","",p.get("attribution") or ""); lic=p["license_code"].upper().replace("CC-","CC ",1); st[kind]+=1
        if "static.inaturalist" in u: src=3
    elif str(i) in com:
        k=com[str(i)]; src=2; ref=k["file"]; w,h,by,lic=k["w"],k["h"],k["by"],k["lic"]; st["wiki"]+=1
    else: st["none"]+=1
    v,k,a=col.get(i,(0,-1,"")) if src else (0,-1,"")
    st["zh"]+=bool(z); st["hd"]+=max(w,h)>=1600
    n=r["observations_count"]; score=round(v+5*math.log10(n+1)+(6 if max(w,h)>=1600 else 0)-(0 if max(w,h)>=1000 else 15)-(12 if src==2 else 0),1) if src else -99
    rows.append([i,r["name"],z,en,fi,src,ref,w,h,by[:50],lic,v,k,a,n,score,int(bool(r["extinct"]))])
rows.sort(key=lambda x:(-x[15],x[1]))
for x in rows: x.pop(15)
D=dict(orders=[v[1:] for v in orders.values()],fams=[v[1:] for v in fams.values()],stats=dict(st,total=len(rows)),rows=rows)
s=json.dumps(D,ensure_ascii=False,separators=(",",":")).replace("\u2028","").replace("\u2029","")
open(OUT/"data.js","w",encoding="utf8").write("window.FISH="+s+";\n")
print(D["stats"],len(orders),len(fams),len(s)//1024,"KB")
