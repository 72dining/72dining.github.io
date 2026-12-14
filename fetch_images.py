import json, os, re, subprocess, urllib.parse
cfg=json.load(open("images.json")); UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"
def get(url,out): return subprocess.run(["curl","-fsSL","--max-time","60","--proto","=https","-A",UA,"-o",out,url]).returncode==0
def save(url,dest):
    if not get(url,"/tmp/dl"): print("FAILED",url); return False
    os.makedirs(os.path.dirname(dest),exist_ok=True)
    kind=subprocess.run(["file","-b","--mime-type","/tmp/dl"],capture_output=True,text=True).stdout.strip()
    if kind not in ("image/jpeg","image/png","image/webp"): print("NOT AN IMAGE",url,kind); return False
    return subprocess.run(["convert","/tmp/dl[0]","-auto-orient","-resize","1400x1400>","-strip","-quality","78",dest]).returncode==0
for rid,urls in cfg["images"].items():
    n=0
    for u in urls:
        if save(u,f"img/{rid}/{n+1}.jpg"): n+=1
    print(rid,n)
for rid,pages in cfg.get("scan",{}).items():
    found=[]
    for p in pages:
        if get(p,"/tmp/page"):
            html=open("/tmp/page",errors="ignore").read()
            for u in re.findall(r'https://(?:www\.)?codarestaurant\.com\.au/wp-content/uploads/[^"\' )]+?\.(?:jpe?g|webp)',html):
                u=re.sub(r'-\d+x\d+(?=\.\w+$)','',u)
                if u not in found: found.append(u)
    for i,u in enumerate(found[:10]): save(u,f"candidates/{rid}/{i+1}.jpg")
    print(rid,"candidates",found[:10])
for rid,urls in cfg.get("candidates",{}).items():
    for i,u in enumerate(urls): save(u,f"candidates/{rid}/{i}.jpg")
