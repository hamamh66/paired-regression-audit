"""Class-specific regressions after a classifier update. H. Hamam, MIT."""
import csv, itertools as it, json, math, functools, os
from pathlib import Path
import numpy as np

def bounds(n,a,b,total=None):
    """a and b count old/new correct by true class; total counts losses."""
    if not (len(n)==len(a)==len(b)>0): raise ValueError("inconsistent lengths")
    if any(not isinstance(x,(int,np.integer)) for x in [*n,*a,*b]): raise ValueError("integer counts required")
    if any(not(0<=x<=m and 0<=y<=m and m>0) for m,x,y in zip(n,a,b)): raise ValueError("impossible counts")
    l=[max(0,int(x-y)) for x,y in zip(a,b)]
    u=[int(min(x,m-y)) for x,y,m in zip(a,b,n)]
    w=[y-x for x,y in zip(l,u)]
    if total is None: return l,u
    if not isinstance(total,(int,np.integer)) or not sum(l)<=total<=sum(u): raise ValueError("infeasible total")
    s=int(total)-sum(l); W=sum(w)
    return [x+max(0,s-W+v) for x,v in zip(l,w)],[x+min(s,v) for x,v in zip(l,w)]

def risk(n,w,h,keep):
    W=sum(w[i] for i in keep)
    return max((min(w[i],W-w[i],h)/n[i] for i in keep),default=0.)

def plan(n,w,h,k):
    """Minimise worst remaining rate width. Candidate thresholds via pivot search."""
    N=len(n)
    if not 0<=k<N: raise ValueError("budget must be in [0,C)")
    r=N-k
    def feasible(t):
        # At a fixed threshold at most one retained class may be exceptional.
        from fractions import Fraction
        eligible=[i for i in range(N) if Fraction(min(w[i],h),n[i])<=t]
        eligible.sort(key=lambda i:(w[i],i))
        if len(eligible)>=r:return eligible[:r]
        if len(eligible)<r-1:return None
        return next((eligible+[j] for j in range(N) if j not in eligible and
                     Fraction(sum(w[i] for i in eligible),n[j])<=t),None)
    # Test all possible breakpoints in exact rational arithmetic.
    from fractions import Fraction
    ts={Fraction(0)}
    for j in range(N):
        ts.add(Fraction(min(w[j],h),n[j]))
        # At the smallest feasible threshold an exceptional class may be
        # feasible before the next ordinary class enters.
    ordinary=sorted(range(N),key=lambda i:(Fraction(min(w[i],h),n[i]),i))
    for j in ordinary[r-1:]:
        ts.add(Fraction(sum(w[i] for i in ordinary[:r-1]),n[j]))
    for t in sorted(ts):
        keep=feasible(t)
        if keep is not None:return sorted(set(range(N))-set(keep))

def actual(n,w,s,q,observed):
    keep=[i for i in range(len(n)) if i not in q]
    rem=s-sum(observed[i] for i in q)
    return risk(n,w,min(rem,sum(w[i] for i in keep)-rem),keep)

def stopping(n,w,s,x,tol):
    """Replan after each answer, with the smallest index breaking query ties."""
    ids=list(range(len(n))); log=[]
    while ids:
        ns=[n[i] for i in ids]; ws=[w[i] for i in ids]; h=min(s,sum(ws)-s)
        for k in range(len(ids)):
            q=plan(ns,ws,h,k)
            if risk(ns,ws,h,[i for i in range(len(ids)) if i not in q])<=tol: break
        if not k:break
        j=ids.pop(min(q));log.append(j);s-=x[j]
    return log

def check():
    # Exhaustive contingency enumeration including both boundary totals.
    pairs=0
    for m in range(1,7):
        for p in range(1,7):
            for a,b,c,d in it.product(range(m+1),range(m+1),range(p+1),range(p+1)):
                feasible={}
                for x in range(a+1):
                    for y in range(c+1):
                        if min(b-a+x,m-b-x,d-c+y,p-d-y)>=0:
                            feasible.setdefault(x+y,[]).append((x,y))
                for T,rows in feasible.items():
                    assert bounds([m,p],[a,c],[b,d],T)==([min(x) for x in zip(*rows)],[max(x) for x in zip(*rows)])
                    pairs+=1
    @functools.lru_cache(None)
    def game(n,w,s,k):
        if k==0:return risk(n,w,min(s,sum(w)-s),range(len(n)))
        return min(max(game(n[:i]+n[i+1:],w[:i]+w[i+1:],s-x,k-1)
                       for x in range(max(0,s-sum(w)+v),min(v,s)+1)) for i,v in enumerate(w))
    games=0
    for w in it.product(range(4),repeat=4):
        for n in [(6,6,6,6),(6,9,14,25)]:
            for s in range(sum(w)+1):
                h=min(s,sum(w)-s)
                for k in range(4):
                    q=plan(n,w,h,k)
                    val=risk(n,w,h,[i for i in range(4) if i not in q])
                    assert val==game(n,w,s,k)==min(risk(n,w,h,K) for K in it.combinations(range(4),4-k))
                    games+=1
    return pairs,games

def data():
    if os.getenv('AUDIT_DATA'): root=Path(os.environ['AUDIT_DATA'])
    else:
        import sklearn
        root=Path(sklearn.__file__).parent/'datasets'/'data'
    for name,f in [('Iris','iris.csv'),('Wine','wine_data.csv'),('WDBC','breast_cancer.csv'),('Digits','digits.csv.gz')]:
        arr=np.loadtxt(root/f,delimiter=',',skiprows=int(name!='Digits'))
        yield name,arr[:,:-1],arr[:,-1].astype(int)

def predict(X,y,seed):
    rng=np.random.default_rng(seed)
    J=np.arange(y.max()+1); folds=np.zeros_like(y)
    for j in J:
        ix=rng.permutation(np.flatnonzero(y==j)); folds[ix]=np.arange(len(ix))%5
    pred={key:np.zeros_like(y) for key in ['centroid','1nn','5nn','ridge','gnb']}
    for f in range(5):
        tr=folds!=f;te=~tr
        mean=X[tr].mean(0); sd=X[tr].std(0);sd[sd==0]=1
        A=(X[tr]-mean)/sd; B=(X[te]-mean)/sd; z=y[tr]
        G=[A[z==j] for j in J]
        mu=np.array([g.mean(0) for g in G]); v=np.array([g.var(0) for g in G])+1e-3
        delta=(B[:,None,:]-mu)**2
        pred['centroid'][te]=delta.sum(2).argmin(1)
        pred['gnb'][te]=((delta/v+np.log(v)).sum(2)-2*np.log(np.bincount(z))).argmin(1)
        coef=np.linalg.solve(A.T@A+np.eye(A.shape[1]),A.T@np.eye(len(J))[z])
        pred['ridge'][te]=(B@coef+np.bincount(z)/len(z)).argmax(1)
        D=np.round((B*B).sum(1)[:,None]+(A*A).sum(1)-2*B@A.T,10)
        ids=z[np.argsort(D,axis=1,kind='stable')[:,:5]]
        pred['1nn'][te]=ids[:,0]
        pred['5nn'][te]=np.eye(len(J))[ids].sum(1).argmax(1)
    return pred

def run():
    rows=[]; details=[]; curves=[]; stops=[]
    for dataset,X,y in data():
        n=np.bincount(y).tolist();J=list(range(len(n)))
        for seed in range(20):
            preds=predict(X,y,seed)
            for old,new in it.combinations(preds,2):
                a=preds[old]==y;b=preds[new]==y
                if a.sum()<b.sum():pass
                elif a.sum()>b.sum():a,b,old,new=b,a,new,old
                else:continue
                A,B,R=[np.bincount(y[t],minlength=len(J)).tolist() for t in (a,b,a&~b)]
                T=sum(R);l,u=bounds(n,A,B);L,U=bounds(n,A,B,T)
                w=[u[i]-l[i] for i in J]; x=[R[i]-l[i] for i in J];s=sum(x);h=min(s,sum(w)-s)
                assert all(L[i]<=R[i]<=U[i] for i in J)
                key=dict(dataset=dataset,seed=seed,old=old,new=new)
                for i in J:
                    details.append(dict(**key,label=i,n=n[i],a=A[i],b=B[i],loss=R[i],lower=l[i],upper=u[i],conditional_low=L[i],conditional_high=U[i]))
                rows.append(dict(**key,gain=sum(B)-sum(A),loss=T,hidden=int(any(R[i]>0 and B[i]>=A[i] for i in J)),
                    marginal=max(w[i]/n[i] for i in J),total=risk(n,w,h,J),identified=int(L==U)))
                for tol in [0,.01,.02,.05]:
                    for k in J:
                        q=plan(n,w,h,k)
                        if risk(n,w,h,[i for i in J if i not in q])<=tol: break
                    path=stopping(n,w,s,x,tol)
                    assert len(path)<=k and actual(n,w,s,path,x)<=tol+1e-12
                    stops.append(dict(**key,tol=tol,guaranteed=k,used=len(path),trace=' '.join(map(str,path))))
                for k in range(len(J)):
                    q=plan(n,w,h,k);K=[i for i in J if i not in q]
                    worst=risk(n,w,h,K)
                    pools=list(it.combinations(J,len(J)-k))
                    allrisk=[risk(n,w,h,p) for p in pools]
                    assert worst==min(allrisk)
                    greedy=sorted(J,key=lambda i:(-w[i]/n[i],i))[:k]
                    curves.append(dict(**key,k=k,optimal=worst,observed=actual(n,w,s,q,x),random=sum(allrisk)/len(pools),
                        greedy=risk(n,w,h,[i for i in J if i not in greedy]),queries=' '.join(map(str,q))))
    for path,items in [('comparisons',rows),('classes',details),('budgets',curves),('stopping',stops)]:
        with open(path+'.csv','w',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(items[0]));out.writeheader();out.writerows(items)
    print('Validation counts',check())
    for ds in ['Iris','Wine','WDBC','Digits']:
        r=[v for v in rows if v['dataset']==ds]
        print(ds,len(r),sum(v['loss']>0 for v in r),sum(v['hidden'] for v in r),sum(v['identified'] for v in r),*[round(100*np.mean([v[t] for v in r]),3) for t in ['marginal','total']])
        for tol in [0,.01,.02,.05]:
            part=[v for v in stops if v['dataset']==ds and v['tol']==tol]
            print('stop',tol,sum(v['guaranteed'] for v in part),sum(v['used'] for v in part),sum(v['used']<v['guaranteed'] for v in part))
        for k in range(10):
            z=[v for v in curves if v['dataset']==ds and v['k']==k]
            if z:print(k,*[round(100*np.mean([v[t] for v in z]),3) for t in ['optimal','observed','random','greedy']],sum(v['optimal']<v['greedy'] for v in z))
if __name__=='__main__':
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()) as report:
        run()
    with open('summary.txt','w') as output:
        output.write(report.getvalue())
    print(report.getvalue(),end='')
