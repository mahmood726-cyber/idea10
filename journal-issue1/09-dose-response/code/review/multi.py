import sys,time;exec(open(sys.argv[1]+'/mine.py').read())
_r=reml
def reml(b,V,start):  # best of several starts
    p=b.shape[1]
    S=np.cov(b.T).reshape(p,p)
    cands=[_r(b,V,s) for s in (start if np.trace(start)<1e3 else np.eye(p)*.05, np.eye(p)*.05, np.eye(p)*1.0, np.diag(np.minimum(np.diag(S),50)), np.eye(p)*1e-3)]
    return min(cands,key=lambda z:z[1])
d=pd.read_csv(SD/'data.csv')
sc={'lin':'1_linear','log':'3_log','kink':'6_jshape','quad':'2_quadratic'}
for cell,nk in [('lin_d3_k5',3),('quad_d3_k15',3),('log_d3_k15',3),('kink_d3_k15',3),('kink_d3_k15',4),('log_d5_k15',3),('log_d5_k15',5)]:
    s,nd,k=cell.split('_');nd=int(nd[1:]);k=int(k[1:])
    st=pd.concat([pd.read_csv(f) for f in (ROOT/'results/knots').glob(f'd{nd}_{sc[s]}_k{k:02d}_*.csv')]).set_index(['rep','method','knots'])
    z=[];t0=time.time()
    for r,g in d[d.cell==cell].groupby('rep'):
        if time.time()-t0>75: break
        th=st.loc[(r,'two_reml',nk)]
        if not th.ok: continue
        try:o,_=fit([(h.x.values,h.y.values) for _,h in g.groupby('id')],F[s],nk)
        except np.linalg.LinAlgError: continue
        if o is None: continue
        v=o['two_reml'];z.append((abs(v[2]-th.err)>.005 or abs(v[1]/th.wid-1)>.02,v[0],th['cov'],v[3],th.err2,v[1],th.wid))
    z=pd.DataFrame(z,columns='dif cov tcov mse tmse w tw'.split())
    print(cell,nk,'n',len(z),'differ',int(z.dif.sum()),'| coverage multi',round(100*z['cov'].mean(),2),'study',round(100*z.tcov.mean(),2),'| rmse',round(z.mse.mean()**.5,4),round(z.tmse.mean()**.5,4),'| width',round(z.w.mean(),4),round(z.tw.mean(),4),flush=True)
