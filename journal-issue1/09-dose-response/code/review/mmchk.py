import sys;exec(open(sys.argv[1]+'/mine.py').read())
# is the MM discrepancy confined to replicates where the moment matrix needed eigenvalue truncation?
d=pd.read_csv(SD/'data.csv')
for cell,s,sc,k in [('lin_d3_k5','lin','1_linear',5),('log_d3_k15','log','3_log',15)]:
    st=pd.concat([pd.read_csv(f) for f in (ROOT/'results/knots').glob(f'd3_{sc}_k{k:02d}_*.csv')]).set_index(['rep','method','knots'])
    res=[]
    for r,g in d[d.cell==cell].groupby('rep'):
        studies=[(h.x.values,h.y.values) for _,h in g.groupby('id')]
        t=np.quantile(np.concatenate([a for a,_ in studies]),PR[3]);b=[];V=[]
        for x,y in studies:
            Z=basis(x[1:],t);se=.05*(1+.1*x/100);W=np.linalg.inv(se[0]**2+np.diag(se[1:]**2));Vi=np.linalg.inv(Z.T@W@Z);b.append(Vi@Z.T@W@y[1:]);V.append(Vi)
        b=np.array(b);V=np.array(V);W=np.linalg.inv(V);A=W.sum(0);Ai=np.linalg.inv(A);rr=b-Ai@np.einsum('kij,kj->i',W,b)
        P=np.linalg.solve(A-np.einsum('kij,jl,klm->im',W,Ai,W),np.einsum('kij,kj,kl->il',W,rr,rr)-(k-1)*np.eye(2));P=(P+P.T)/2
        o,_=fit(studies,F[s],3,want_reml=False)
        th=st.loc[(r,'two_mm',3)]
        res.append((np.linalg.eigvalsh(P).min()<=0,abs(o['two_mm'][1]/th.wid-1),abs(o['two_mm'][2]-th.err)))
    z=pd.DataFrame(res,columns=['trunc','relw','err']);print(cell,z.groupby('trunc').agg(['size','max']))
