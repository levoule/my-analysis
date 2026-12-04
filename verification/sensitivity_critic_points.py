import csv, sys, numpy as np
from scipy import stats
root=sys.argv[1]
rows=list(csv.DictReader(open(f"{root}/data/raw/sentiment_monthly.csv")))
f=lambda k: np.array([float(r[k]) for r in rows]); dates=[r["dateofsurvey"][:7] for r in rows]
topno=f("sentiment_topthird")-f("sentiment_nostock")
X1=np.column_stack([np.ones(302)]+[f(k) for k in ["indprod","consdur","consnon","consserv","recession"]])
gap=topno-X1@np.linalg.lstsq(X1,topno,rcond=None)[0]
y,gL,sL,td,ld=f("rmrf")[12:],gap[:-12],f("sent_o")[:-12],dates[12:],dates[:-12]
def nw(X,y,corr=True,t=True,L=12):
    n,k=X.shape;XXi=np.linalg.inv(X.T@X);b=XXi@X.T@y;e=y-X@b;u=X*e[:,None];S=u.T@u
    for j in range(1,L+1):G=u[j:].T@u[:-j];S+=(1-j/(L+1))*(G+G.T)
    V=XXi@S@XXi*(n/(n-k) if corr else 1);se=np.sqrt(np.diag(V));z=b/se
    p=2*(stats.t.sf(abs(z),n-k) if t else stats.norm.sf(abs(z)));return b[1],se[1],p[1],n
X=np.column_stack([np.ones(len(y)),gL])
for c in (True,False):
  for t in (True,False): print("Model1 use_correction=%s use_t=%s: b %.6f se %.6f p %.4f N %d"%((c,t)+nw(X,y,c,t)))
m=np.array([d!="2003-05" for d in ld]); print("Model1 drop obs with gap_L12 from 2003-05 (rmrf %s): b %.6f se %.6f p %.4f N %d"%((np.array(td)[~m][0],)+nw(X[m],y[m])))
X2=np.column_stack([np.ones(len(y)),gL,sL]); print("Model2 baseline: b %.6f se %.6f p %.4f N %d"%nw(X2,y))
m2=np.array([d!="2017-10" for d in ld]); print("Model2 drop obs with sent_o_L12 from 2017-10 (rmrf %s): b %.6f se %.6f p %.4f N %d"%((np.array(td)[~m2][0],)+nw(X2[m2],y[m2])))
