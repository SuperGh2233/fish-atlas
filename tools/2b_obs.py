"""默认图无授权的物种：从观察记录里批量找 CC 授权照片 → obs_photos.json"""
import json,sys,time,urllib.request,urllib.parse,pathlib
W=pathlib.Path(sys.argv[1]); need=[]
for l in open(W/"raw_species.jsonl"):
    r=json.loads(l)
    if r["observations_count"] and not (r.get("default_photo") or {}).get("license_code"): need.append((r["observations_count"],r["id"]))
need=[i for _,i in sorted(need)]; got={}
F="(taxon:(id:!t,ancestor_ids:!t),photos:(id:!t,url:!t,license_code:!t,attribution:!t,original_dimensions:(width:!t,height:!t)))"
def q(ids):
    p=dict(taxon_id=",".join(map(str,ids)),photo_license="cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa,cc-by-nd,cc-by-nc-nd,cc0",photos="true",per_page=200,order_by="votes",fields=F)
    for k in range(6):
        t=time.time()
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request("https://api.inaturalist.org/v2/observations?"+urllib.parse.urlencode(p),headers={"User-Agent":"fish-atlas/1.0"}),timeout=60))
            time.sleep(max(0,1-(time.time()-t))); return j
        except Exception as e: print("retry",e,flush=True); time.sleep(5*(k+1))
    return None
def batch(ids,depth=0):
    j=q(ids)
    if not j: return
    S=set(ids)
    for o in j["results"]:
        a=S&{o["taxon"]["id"],*o["taxon"].get("ancestor_ids",[])}
        for i in a:
            for p in o["photos"]:
                d=p.get("original_dimensions") or {}
                if p.get("license_code") and i not in got and max(d.get("width") or 0,d.get("height") or 0)>=800: got[i]=p
    left=[i for i in ids if i not in got]
    if j["total_results"]>200 and left and len(left)<len(ids) and depth<4: batch(left,depth+1)
    elif j["total_results"]>200 and len(left)>1 and depth<4:
        h=len(left)//2; batch(left[:h],depth+1); batch(left[h:],depth+1)
for s in range(0,len(need),40):
    batch(need[s:s+40]); print(s,len(need),len(got),flush=True)
json.dump(got,open(W/"obs_photos.json","w")); print("DONE",len(got))
