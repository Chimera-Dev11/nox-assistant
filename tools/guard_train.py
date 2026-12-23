import json,re,numpy as np,sys
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
D=json.load(open("w/all.json")); 
def fnv(s):
    h=2166136261
    for c in s.encode(): h=((h^c)*16777619)&0xffffffff
    return h^(h>>15)
def bits(u,B):
    host,_,path=u.partition("/"); path=path[:80]; out=set()
    for tag,s,ns in(("h","^"+host+"$",(2,3,4,5)),("p","/"+path if path else "",(3,4,5))):
        for n in ns:
            for i in range(len(s)-n+1): out.add(fnv(tag+s[i:i+n])%B)
    L=host.split("."); d=sum(c.isdigit() for c in host)
    for w in("dots%d"%min(len(L),6),"dash%d"%min(host.count("-"),5),"digit%d"%min(d,8),"len%d"%min(len(host)//5,10),"plen%d"%min(len(path)//12,7),"tld."+L[-1],
             *(["ip"] if re.fullmatch(r"[\d.]+",host) else []),*(["puny"] if "xn--" in host else []),*("w."+w for w in re.split(r"[.\-]",host)[:-1]),*("q."+w for w in re.split(r"[^a-z0-9]+",path.lower()) if w)): out.add(fnv(w)%B)
    return sorted(out)
B=int(sys.argv[1]); C=float(sys.argv[2])
def mat(P):
    ip,ix,dt=[0],[],[]
    for u,_,_ in P:
        b=bits(u,B); ix+=b; dt+=[1/len(b)**.5]*len(b); ip.append(len(ix))
    return csr_matrix((np.array(dt,np.float32),ix,ip),shape=(len(P),B))
S={k:[d for d in D if d[2]==k] for k in("train","check","test")}; M={k:mat(v) for k,v in S.items()}; Y={k:np.array([d[1] for d in v]) for k,v in S.items()}
m=LogisticRegression(C=C,solver="liblinear").fit(M["train"],Y["train"])
w,b=m.coef_[0],m.intercept_[0]; sc=127/np.percentile(abs(w),99.97); q=np.clip(np.round(w*sc),-127,127)
z={k:M[k]@q/sc+b for k in M}; print(B,C,"auc",{k:round(roc_auc_score(Y[k],z[k]),4) for k in z})
c,y=z["check"],Y["check"]; no=np.quantile(c[y==0],.985); yes=np.quantile(c[y==1],.06)
t,y=z["test"],Y["test"]
for n,g in(("real",0),("scam",1)): v=t[y==g]; print(n,len(v),"yes %.1f maybe %.1f no %.1f"%((v<=yes).mean()*100,((v>yes)&(v<no)).mean()*100,(v>=no).mean()*100))
np.savez(f"w/m{B}.npz",q=q.astype(np.int8),sc=sc,b=b,yes=yes,no=no)
