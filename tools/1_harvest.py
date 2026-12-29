"""抓取 iNaturalist 全部现生鱼类物种（及目、科），输出 raw_species.jsonl / raw_groups.json"""
import json,sys,time,urllib.request,urllib.parse,threading,pathlib
OUT=pathlib.Path(sys.argv[1]); API="https://api.inaturalist.org/v1/taxa?"
CLASSES="47178,196614,49231,49099,85497"
lock=threading.Lock(); last=[0.0]
def get(**p):
    for k in range(6):
        with lock:                      # 全局限速：约 60 次/分钟
            w=last[0]+1.0-time.time()
            if w>0: time.sleep(w)
            last[0]=time.time()
        try:
            r=urllib.request.Request(API+urllib.parse.urlencode(p),headers={"User-Agent":"fish-atlas/1.0"})
            return json.load(urllib.request.urlopen(r,timeout=60))
        except Exception as e:
            print("retry",e,flush=True); time.sleep(5*(k+1))
    raise SystemExit("API failed")
base=dict(taxon_id=CLASSES,per_page=200,order_by="id",order="asc",locale="zh-CN",is_active="true")
rows={}; errs=[]
def walk(lo,hi):
    try:
        cur=lo
        while True:
            q=dict(base,rank="species",id_above=cur)
            if hi: q["id_below"]=hi
            res=get(**q)["results"]
            for r in res: rows[r["id"]]=r
            print(len(rows),flush=True)
            if len(res)<200: return
            cur=res[-1]["id"]
    except BaseException as e: errs.append(e)
cuts=[0,95000,180000,500000,None]
ts=[threading.Thread(target=walk,args=(a,(b+1 if b else None))) for a,b in zip(cuts,cuts[1:])]
[t.start() for t in ts]
groups={}
for rk in("class,subclass,order","family"):
    cur=0
    while True:
        res=get(**dict(base,rank=rk,id_above=cur))["results"]
        for r in res: groups[r["id"]]={k:r.get(k) for k in("id","rank","name","preferred_common_name","english_common_name")}
        if len(res)<200: break
        cur=res[-1]["id"]
[t.join() for t in ts]
if errs: raise SystemExit(errs)
with open(OUT/"raw_species.jsonl","w") as f:
    for r in rows.values(): f.write(json.dumps(r,ensure_ascii=False)+"\n")
json.dump(groups,open(OUT/"raw_groups.json","w"),ensure_ascii=False)
print("DONE",len(rows),len(groups))
