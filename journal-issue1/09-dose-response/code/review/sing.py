import sys;exec(open(sys.argv[1]+'/mine.py').read())
d=pd.read_csv(SD/'data.csv')
for cell,nk in [('lin_d3_k5',3),('quad_d3_k15',3),('quad_d3_k15',4),('log_d5_k15',4),('log_d5_k15',5),('lin_d5_k30',5)]:
    big=[];pat={};nfail=0
    for r,g in d[d.cell==cell].groupby('rep'):
        studies=[(h.x.values,h.y.values) for _,h in g.groupby('id')]
        t=np.quantile(np.concatenate([a for a,_ in studies]),PR[nk]);Xg=basis(G,t);worst=0;fail=False
        for x,y in studies:
            Z=basis(x[1:],t);se=.05*(1+.1*x/100);L=np.linalg.cholesky(np.linalg.inv(se[0]**2+np.diag(se[1:]**2))).T
            U,s,Vt=np.linalg.svd(L@Z,full_matrices=False)
            if s[-1]/s[0]<1e-9:
                fail=True
                cnt=tuple(np.histogram(x[1:],bins=[0,*t[1:-1],t[-1],101])[0]);pat[cnt]=pat.get(cnt,0)+1
                continue
            A=(Xg@Vt.T)/s;worst=max(worst,np.sqrt((A**2).sum(1)).max())
        if fail: nfail+=1
        else: big.append(worst)
    big=np.array(big)
    print(cell,nk,'failed',nfail,'| of fitted: share with a study curve SE>1:',round((big>1).mean(),3),' >10:',round((big>10).mean(),3),'median worst',round(float(np.median(big)),2))
    print('   failing-study dose counts per interval (below k2,...,above last knot):',sorted(pat.items(),key=lambda v:-v[1])[:6],'total',sum(pat.values()))
