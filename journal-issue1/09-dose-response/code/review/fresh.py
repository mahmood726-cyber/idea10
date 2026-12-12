import sys;exec(open(sys.argv[1]+'/mine.py').read())
rng=np.random.default_rng(987654)
def gen(f,tau,k,nd):
    out=[]
    for i in range(k):
        lo=rng.uniform(0,20);hi=100-rng.uniform(0,20);x=np.concatenate([[0],np.sort(rng.uniform(lo,hi,nd))])
        se=.05*(1+.1*x/100);u=rng.normal(0,se);y=f(x)-f(0)+rng.normal(0,tau)*x/100+u-u[0];y[0]=0;out.append((x,y))
    return out
for s,tau,k,nks in [('lin',.10,5,[3]),('kink',.22,15,[3,4]),('log',.316,15,[3])]:
    acc={n:[] for n in nks};bd={n:[] for n in nks}
    for r in range(500):
        st=gen(F[s],tau,k,3)
        for n in nks:
            try:o,_=fit(st,F[s],n)
            except np.linalg.LinAlgError: continue
            if o is None: continue
            acc[n].append({m:v[0] for m,v in o.items()});bd[n].append(o['two_reml'][4])
    for n in nks:
        a=pd.DataFrame(acc[n]);print(s,k,n,'knots n',len(a),dict((100*a.mean()).round(1)),'mcse reml',round(100*a.two_reml.std()/len(a)**.5,2))
        print('   by dose REML',(100*np.mean(bd[n],axis=0)).round(1))
