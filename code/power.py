"""Power of the single-number X^2 test (GLS 2002 scaling) against one biased number.
Usage: python3 -I power.py"""
import numpy as np, math
from scipy import stats
K=7
def sim(rng,T,N,w):
    g=np.log(w)[None,:]-np.log(-np.log(rng.random((T,N))))  # Gumbel-top-k = weighted sampling w/o replacement
    idx=np.argsort(-g,axis=1)[:,:K]; X=np.zeros((T,N)); np.put_along_axis(X,idx,1,axis=1); return X
rng=np.random.default_rng(1)
for T,N in ((133,50),(72,52),(205,51)):
    for lift in (1.25,1.5,2.0,3.0):
        w=np.ones(N); w[0]=lift; hits=0; R=2000
        for _ in range(R):
            c=sim(rng,T,N,w).sum(0); e=T*K/N; x2=((c-e)**2/e).sum()
            hits+= stats.chi2.sf((N-1)*x2/(N-K),N-1)<0.05
        print(f"T={T} N={N} weight={lift}: power={hits/R:.3f}")
