"""给没有 CC 授权 iNaturalist 图的物种补维基共享图片（含作者与授权）→ commons.json"""
import time,json,sys,csv,urllib.request,urllib.parse,pathlib,re,html
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(sys.argv[1])
sp=[json.loads(l) for l in open(W/"raw_species.jsonl")]
need={r["name"]:r["id"] for r in sp if not((r.get("default_photo") or {}).get("license_code"))}
byid={str(v) for v in need.values()}
pick={}
for r in csv.DictReader(open(W/"wd.csv")):
    i=need.get(r["name"]) or (int(r["inat"]) if r["inat"] in byid else None)
    f=urllib.parse.unquote(r["img"].split("FilePath/")[1]).replace("_"," ")
    if i and re.search(r"\.(jpe?g|png|webp|tiff?)$",f,re.I): pick.setdefault(i,f)
print("need",len(need),"found",len(pick),flush=True)
def strip(s): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s or ""))).strip()
def job(fs):
    d=urllib.parse.urlencode(dict(action="query",format="json",prop="imageinfo",iiprop="url|size|extmetadata",iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl",titles="|".join("File:"+f for f in fs))).encode()
    for k in range(8):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php",d,{"User-Agent":"fish-atlas/1.0"}),timeout=60)); break
        except Exception as e: print("retry",repr(e),getattr(e,"headers",{}).get("Retry-After"),flush=True); time.sleep(int(getattr(e,"headers",{}).get("Retry-After") or 5*(k+1))+1)
    else: return {}
    norm={n["to"]:n["from"] for n in j["query"].get("normalized",[])}
    o={}; print("batch ok",flush=True)
    for p in j["query"]["pages"].values():
        if "imageinfo" not in p: continue
        ii=p["imageinfo"][0]; m=ii.get("extmetadata",{}); t=norm.get(p["title"],p["title"])[5:]
        o[t]=dict(w=ii["width"],h=ii["height"],by=strip(m.get("Artist",{}).get("value"))[:60],lic=m.get("LicenseShortName",{}).get("value",""))
    return o
fs=sorted(set(pick.values())); info={}
with ThreadPoolExecutor(1) as ex:
    for o in ex.map(job,[fs[i:i+50] for i in range(0,len(fs),50)]): info.update(o)
res={i:dict(info[f],file=f) for i,f in pick.items() if f in info }
json.dump(res,open(W/"commons.json","w"),ensure_ascii=False); print("DONE",len(res))
