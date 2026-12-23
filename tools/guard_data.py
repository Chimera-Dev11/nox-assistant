import json,random,re,collections,tldextract
from urllib.parse import urlsplit
random.seed(7); X=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=False)
def norm(u):
    u=u.strip().rstrip(".,;:*`\\"); u=u if "://" in u else "http://"+u
    try: p=urlsplit(u); h=p.hostname
    except ValueError: return
    if not h or "." not in h or len(u)>400 or not re.fullmatch(r"[a-z0-9.\-_]+",h): return
    path=p.path+("?"+p.query if p.query else "")
    return h.removeprefix("www.")+("" if path in("","/") else path)
reg=lambda u:(lambda e:e.domain+"."+e.suffix if e.suffix else e.domain)(X(u.split("/")[0]))
def load(lines,cap,n):
    seen,c,out=set(),collections.Counter(),[]; lines=list(lines); random.shuffle(lines)
    for l in lines:
        u=norm(l)
        if not u or u in seen: continue
        r=reg(u)
        if c[r]>=cap: continue
        seen.add(u); c[r]+=1; out.append((u,r))
        if len(out)>=n: break
    return out
R=lambda f:open(f,errors="ignore").read().split("\n")
md=[l for l in R("good_md.txt") if l.count("github.com")==0 or random.random()<.05]
bangs=[b["u"].replace("{{{s}}}",random.choice(["cat","best+pizza","minecraft","weather","math","shoes"])) for f in("bangs","kagi_bangs") for b in json.load(open(f"bangs/data/{f}.json")) if b.get("u","").startswith("http")]
host=lambda l:urlsplit(l).netloc if "://" in l else l
top,rnd=R("public-domain-lists/opendns-top-domains.txt"),R("public-domain-lists/opendns-random-domains.txt")
def safehost(l):
    try: return host(l)
    except ValueError: return ""
good=load(md,4,45000)+load(bangs,3,14000)+load(top+rnd+[safehost(l) for l in md+bangs],3,60000)
bad=load(R("plinks.txt"),5,45000)+load(R("pdoms.txt"),5,60000)
badhosts={u.split("/")[0] for u,_ in bad}; badset={norm(l) for l in R("pdoms.txt")}
g0=len(good); good=[(u,r) for u,r in dict.fromkeys(good) if u.split("/")[0] not in badset and u.split("/")[0] not in badhosts]
bad=list(dict.fromkeys(bad)); print("good",g0,len(good),"bad",len(bad)); f=lambda L:sum("/" in u for u,_ in L)/len(L); print("with a path",f(good),f(bad))
import zlib
where=lambda r:("test" if (h:=zlib.crc32(r.encode())%10)==0 else "check" if h==1 else "train")
json.dump([[u,y,where(r)] for L,y in((good,0),(bad,1)) for u,r in L],open("w/all.json","w"))
for L in(good,bad): print([u for u,_ in random.sample(L,14)])
