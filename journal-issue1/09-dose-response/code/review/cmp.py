import sys,time;exec(open(sys.argv[1]+'/mine.py').read())
d=pd.read_csv(SD/'data.csv')
sc={'lin':'1_linear','log':'3_log','kink':'6_jshape','quad':'2_quadratic'}
allk=pd.concat([pd.read_csv(f) for f in (ROOT/'results/knots').glob('*.csv') if any(s in f.name for s in sc.values())])
plan=[('lin_d3_k5',[3]),('log_d3_k15',[3]),('kink_d3_k15',[3,4]),('quad_d3_k15',[3,4]),('log_d5_k15',[3,5]),('lin_d5_k30',[5])]
rows=[];cd=[]
for cell,knots in plan:
    s,nd,k=cell.split('_');nd=int(nd[1:]);k=int(k[1:]);c=d[d.cell==cell]
    reps=[[ (h.x.values,h.y.values) for _,h in g.groupby('id')] for _,g in c.groupby('rep')]
    for nk in knots:
        t0=time.time()
        st=allk[(allk.design==nd)&(allk.scenario==sc[s])&(allk.k==k)&(allk.knots==nk)].set_index(['rep','method'])
        for r,studies in enumerate(reps,1):
            if time.time()-t0>200: break
            
            try: o,mc=fit(studies,F[s],nk)
            except np.linalg.LinAlgError: cd.append((cell,nk,r,0,bool(st.loc[(r,'two_reml')].ok),False)); continue
            theirok=bool(st.loc[(r,'two_reml')].ok)
            cd.append((cell,nk,r,mc,theirok,o is not None))
            if o is None: continue
            for m,v in o.items():
                th=st.loc[(r,m)]
                if th.ok: rows.append((cell,nk,r,m,v[0],th['cov'],v[1],th.wid,v[2],th.err))
        z=pd.DataFrame(rows,columns='cell nk rep m cov tcov wid twid err terr'.split())
        z=z[(z.cell==cell)&(z.nk==nk)]
        a=z.groupby('m').agg(n=('rep','size'),mine=('cov','mean'),theirs=('tcov','mean'),covdiff_reps=('cov',lambda v:0))
        a['covdiff_reps']=z.assign(df=(z['cov']-z.tcov).abs()>1e-9).groupby('m').df.sum()
        a['maxerr']=z.assign(df=(z.err-z.terr).abs()).groupby('m').df.max()
        a['p99relw']=z.assign(df=(z.wid/z.twid-1).abs()).groupby('m').df.quantile(.99)
        a['maxrelw']=z.assign(df=(z.wid/z.twid-1).abs()).groupby('m').df.max()
        print(cell,nk,'knots',round(time.time()-t0),'s');print(a.to_string(),flush=True)
c=pd.DataFrame(cd,columns='cell nk rep mincond theirok myok'.split());c.to_csv(SD/'cond.csv',index=False)
print('ok agreement',pd.crosstab(c.theirok,c.myok))
print(c[c.myok].groupby(['cell','nk']).mincond.agg(lambda v:(v<1e-3).mean()))
