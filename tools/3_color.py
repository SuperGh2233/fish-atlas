"""下载 75px 小图，分离主体与背景，计算鲜艳度(0-99)、主色桶、占位色 → color.jsonl（可续跑）"""
import http.client,urllib.parse,json,sys,io,pathlib,urllib.request,time,threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
W=pathlib.Path(sys.argv[1])
tl=threading.local()
def fetch(url):
    u=urllib.parse.urlsplit(url); pool=tl.__dict__.setdefault("c",{})
    c=pool.get(u.netloc) or http.client.HTTPSConnection(u.netloc,timeout=25); pool[u.netloc]=c
    try:
        c.request("GET",u.path+("?"+u.query if u.query else ""),headers={"User-Agent":"fish-atlas/1.0"}); r=c.getresponse(); b=r.read()
        if r.status in(301,302): return fetch(urllib.parse.urljoin(url,r.headers['Location']))
        if r.status!=200: raise IOError(r.status,r.headers.get('Retry-After'))
        return b
    except Exception: c.close(); pool.pop(u.netloc,None); raise
def lab(a):
    a=a/255.; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    x=a@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]).T/np.array([.9505,1,1.089])
    f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def analyse(im):
    rgb=np.asarray(im.convert("RGB").resize((64,64)),float); L=lab(rgb); C=np.hypot(L[...,1],L[...,2])
    yy,xx=np.mgrid[-1:1:64j,-1:1:64j]; w=np.exp(-(xx**2/.5+yy**2/.35))
    edge=np.concatenate([L[:5].reshape(-1,3),L[-5:].reshape(-1,3),L[:,:5].reshape(-1,3),L[:,-5:].reshape(-1,3)])
    # 边缘的 3 个代表色当背景；与背景差异大的中心像素当主体
    q=edge[np.argsort(edge[:,0])]; bg=np.array([np.median(s,0) for s in np.array_split(q,3)])
    d=np.min(np.linalg.norm(L[:,:,None]-bg,axis=3),2); m=w*np.clip((d-8)/22,0,1)
    if m.sum()<60: m=w*.5+m
    m/=m.sum()
    o=np.argsort(C.ravel()); cw=np.cumsum(m.ravel()[o]); c75=C.ravel()[o][np.searchsorted(cw,.75)]; mean=(m*C).sum()
    v=.6*c75+.4*mean+.15*C.mean()
    h=np.degrees(np.arctan2(L[...,2],L[...,1]))%360; cc=m*np.clip(C-22,0,None)
    # Lab 色相：红 橙 黄 绿 青 蓝 紫 粉
    lim=[(18,48),(48,76),(76,108),(108,165),(165,232),(232,292),(292,328),(328,378)]
    s=[cc[((h-a)%360)<(b-a)].sum() for a,b in lim]
    k=int(np.argmax(s)) if sum(s)>2.2 else 8
    if k==8: l=(m*L[...,0]).sum(); k=8 if l<45 else 9     # 8 深色 9 银白
    avg=rgb.reshape(-1,3).mean(0).astype(int)
    return round(min(99,v*1.15)),k,"%02x%02x%02x"%tuple(avg)
if __name__=="__main__":
    out=W/"color.jsonl"; done=set()
    if out.exists(): done={json.loads(l)[0] for l in open(out)}
    jobs=[]
    for l in open(W/"raw_species.jsonl"):
        r=json.loads(l); p=r.get("default_photo") or {}
        if p.get("license_code"): jobs.append((r["id"],p["square_url"]))
    if (W/"commons.json").exists(): jobs+=[(int(i),"https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(c["file"])+"?width=250") for i,c in json.load(open(W/"commons.json")).items()]
    if (W/"obs_photos.json").exists(): jobs+=[(int(i),p["url"]) for i,p in json.load(open(W/"obs_photos.json")).items()]
    jobs=[j for j in jobs if j[0] not in done]; print("jobs",len(jobs),flush=True)
    f=open(out,"a"); lk=threading.Lock(); n=[0,0]; cs=threading.Semaphore(3)
    def go(j):
        wiki="wikimedia" in j[1]
        for k in range(4):
            try:
                if wiki: cs.acquire()
                try: b=fetch(j[1])
                finally:
                    if wiki: cs.release()
                r=analyse(Image.open(io.BytesIO(b)))
                with lk: f.write(json.dumps([j[0],*r])+"\n"); f.flush(); n[0]+=1
                break
            except Exception as e:
                if k==3: print(repr(e)[:90],flush=True)
                time.sleep(1+3*k)
        else:
            with lk: n[1]+=1; print("fail",j,repr(e) if 0 else "",flush=True)
        if n[0]%1000==0: print(n,flush=True)
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 64) as ex: list(ex.map(go,jobs))
    f.close(); print("DONE",n)
