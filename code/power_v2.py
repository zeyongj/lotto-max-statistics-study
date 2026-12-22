"""Power of the single-number test on the full v2 history. Usage: python3 -I power_v2.py"""
import numpy as np
from scipy import stats
def sim(rng,T,N,w):
    g=np.log(w)[None,:]-np.log(-np.log(rng.random((T,N)))); idx=np.argsort(-g,axis=1)[:,:7]
    X=np.zeros((T,N)); np.put_along_axis(X,idx,1,axis=1); return X
rng=np.random.default_rng(2)
for T,N in ((722,50),):
    for lift in (1.1,1.2,1.3,1.5):
        w=np.ones(N); w[0]=lift; hits=0; R=2000
        for _ in range(R):
            c=sim(rng,T,N,w).sum(0); e=T*7/N; x2=((c-e)**2/e).sum(); hits+=stats.chi2.sf((N-1)*x2/(N-7),N-1)<0.05
        print(f"T={T} N={N} weight={lift}: power={hits/R:.3f}")
