import numpy as np
import pandas as pd

rng = np.random.default_rng(73)
load = pd.read_csv("load.csv").mw.to_numpy() - 100
t = np.arange(len(load))
X=np.array([np.roll(load,j) for j in range(1,9)]).T
train=(t>=8)&(t<910)
test=t>=910
ar=X@np.linalg.lstsq(X[train],load[train],rcond=None)[0]
par=np.zeros(len(t))
weights=[]
for phase in range(7):
    rows=train&(t%7==phase)
    def fit(bits):
        cols=np.flatnonzero(bits)
        design=X[rows][:,cols]
        beta=np.zeros(8)
        beta[cols]=np.linalg.lstsq(design,load[rows],rcond=None)[0]
        mse=np.mean((load[rows]-X[rows]@beta)**2)
        return rows.sum()*np.log(mse)+len(cols)*np.log(rows.sum()),beta
    population=rng.integers(2,size=(24,8))
    for generation in range(20):
        elite=np.array(sorted(population,key=lambda bits:fit(bits)[0])[:6])
        parents=elite[rng.integers(6,size=(2,18,1)),np.arange(8)]
        children=np.where(rng.random((18,8))<.5,*parents)
        population=np.vstack([elite,children^(rng.random((18,8))<.08)])
    beta=fit(elite[0])[1]
    weights.append(beta)
    par[t%7==phase]=X[t%7==phase]@beta
np.savetxt('weights.csv',weights,delimiter=',')
for name,pred in [('AR(8)',ar),('PAR',par)]:
    print(name,'MAE (MW):',round(np.abs(load[test]-pred[test]).mean(),3))
pd.DataFrame(dict(day=t[test],actual=100+load[test],ar=100+ar[test],par=100+par[test])).to_csv('test.csv',index=False)
