import sys,numpy as np,pandas as pd
from scipy.optimize import minimize
from scipy import stats
from pathlib import Path
SD=Path(sys.argv[1]); ROOT=Path(sys.argv[2])
G=np.arange(10,101,10.)
F={'lin':lambda x:.01*x,'log':lambda x:.3*np.log(x+1),'kink':lambda x:np.where(x<20,-.01*(20-x),.0002*(x-20)**2),'quad':lambda x:.01*x-.0001*x**2}
PR={3:[.1,.5,.9],4:[.05,.35,.65,.95],5:[.05,.275,.5,.725,.95]}
def basis(x,t):  # Harrell truncated-power restricted cubic spline
    x=np.asarray(x,float);K=len(t);c=lambda v:np.maximum(v,0)**3
    cols=[x/100]
    for j in range(K-2):
        cols.append((c(x-t[j])-c(x-t[K-2])*(t[K-1]-t[j])/(t[K-1]-t[K-2])+c(x-t[K-1])*(t[K-2]-t[j])/(t[K-1]-t[K-2]))/(t[K-1]-t[0])**2/100)
    return np.column_stack(cols)
def reml(b,V,start):
    k,p=b.shape;tr=np.tril_indices(p)
    def f(th):
        L=np.zeros((p,p));L[tr]=th;P=L@L.T
        C=V+P;M=np.linalg.inv(C);A=M.sum(0);Ai=np.linalg.inv(A);mu=Ai@np.einsum('kij,kj->i',M,b);r=b-mu;Mr=np.einsum('kij,kj->ki',M,r)
        val=.5*(np.linalg.slogdet(C)[1].sum()+np.linalg.slogdet(A)[1]+(r*Mr).sum())
        g=.5*(M.sum(0)-np.einsum('kij,jl,klm->im',M,Ai,M)-Mr.T@Mr)
        return val,(2*g@L)[tr]
    L0=np.linalg.cholesky(start+1e-4*np.eye(p))
    o=minimize(f,L0[tr],jac=True,method='BFGS',options={'gtol':1e-7,'maxiter':2000})
    L=np.zeros((p,p));L[tr]=o.x
    return L@L.T,o.fun
def fit(studies,fn,nk,want_reml=True):
    alld=np.concatenate([s[0] for s in studies]);t=np.quantile(alld,PR[nk])
    X=basis(G,t);_,R=np.linalg.qr(X/np.sqrt(len(G)));T=np.linalg.inv(R);X=X@T
    b=[];V=[];Ws=[];conds=[]
    for x,y in studies:
        Z=basis(x[1:],t)@T;se=.05*(1+.1*x/100);S=se[0]**2+np.diag(se[1:]**2);Li=np.linalg.cholesky(np.linalg.inv(S)).T
        sv=np.linalg.svd(Li@Z,compute_uv=False);conds.append(sv[-1]/sv[0])
        if sv[-1]/sv[0]<1.5e-8: return None,min(conds)
        Q_,R_=np.linalg.qr(Li@Z);Ri=np.linalg.inv(R_);b.append(Ri@Q_.T@(Li@y[1:]));V.append(Ri@Ri.T);Ws.append(R_.T@R_)
    b=np.array(b);V=np.array(V);k,p=b.shape;truth=fn(G)-fn(np.zeros(1))
    out={}
    def add(name,mu,C,crit=1.959963984540054):
        e=X@mu-truth;h=crit*np.sqrt(np.einsum('ij,jk,ik->i',X,C,X))
        out[name]=(np.mean(np.abs(e)<=h),np.mean(2*h),e.mean(),np.mean(e**2),(np.abs(e)<=h))
    W=np.array(Ws);A=W.sum(0);Ai=np.linalg.inv(A);mf=Ai@np.einsum('kij,kj->i',W,b);add('two_fixed',mf,Ai)
    r=b-mf;Qm=np.einsum('kij,kj,kl->il',W,r,r);B=A-np.einsum('kij,jl,klm->im',W,Ai,W)
    P=np.linalg.solve(B,Qm-(k-1)*np.eye(p));P=(P+P.T)/2;ev,U=np.linalg.eigh(P);P=(U*np.maximum(ev,0))@U.T
    M=np.linalg.inv(V+P);Ci=np.linalg.inv(M.sum(0));add('two_mm',Ci@np.einsum('kij,kj->i',M,b),Ci)
    if want_reml:
        Pr,_=reml(b,V,P if np.trace(P)<10*p else np.eye(p)*.05)
        M=np.linalg.inv(V+Pr);C=np.linalg.inv(M.sum(0));mu=C@np.einsum('kij,kj->i',M,b);add('two_reml',mu,C)
        res=b-mu;q=np.einsum('ki,kij,kj->',res,M,res)/(k*p-p);cr=stats.t.ppf(.975,k*p-p)
        add('two_reml_jr',mu,q*C,cr);add('two_reml_jr_floor',mu,max(1,q)*C,cr)
    return out,min(conds)
