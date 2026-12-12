import sys,re
from pathlib import Path
import numpy as np,pandas as pd
R=Path(sys.argv[1])
sim=pd.concat([pd.read_csv(p) for p in (R/'results/sim').glob('*.csv')])
by=pd.concat([pd.read_csv(p) for p in (R/'results/sim').glob('*.bydose')])
files=sorted((R/'results/knots').glob('*.csv'))
d=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
print(len(files),len(d), len(sim), len(by))
# independent summaries
ok=d[d.ok.astype(bool)]
s=ok.groupby(['design','scenario','k','knots','method']).agg(n=('cov','size'),cov=('cov','mean'),sd=('cov','std'),wid=('wid','mean'),med=('wid','median'),bias=('err','mean'),mse=('err2','mean')).reset_index()
s['mcse']=s['sd']/np.sqrt(s['n']); s['rmse']=np.sqrt(s.mse)
S=pd.read_csv(R/'results/knots_summary.csv')
m=s.merge(S,on=['design','scenario','k','knots','method'])
print('summary diff',(m['cov']-m.coverage).abs().max(),(m.rmse_x-m.rmse_y).abs().max(),(m.med-m.median_width).abs().max())
# manuscript tables
md=(R/'manuscript.md').read_text(encoding='utf-8')
SC={"1 Linear":"1_linear","2 Quadratic":"2_quadratic","3 Logarithmic":"3_log","4 Threshold":"4_threshold","5 U-shaped":"5_ushape","6 Kinked increasing":"6_jshape","7 Quadratic, curved heterogeneity":"7_curved_het"}
def table(n):
    a=md.split(f'**Table {n}.')[1].split('\n')
    rows=[];started=False
    for l in a[1:]:
        if l.startswith('|'): started=True; rows.append([c.strip() for c in l.strip('|').split('|')])
        elif started: break
    return rows[2:]
M=['two_fixed','two_mm','two_reml','two_reml_jr','two_reml_jr_floor']
simi=sim.set_index(['scenario','k','method'])
bad=[]
for r in table(2):
    for j,me in enumerate(M):
        v=f"{100*simi.loc[(SC[r[0]],int(r[1]),me)].coverage:.1f}"
        if v!=r[2+j]: bad.append(('T2',r[0],r[1],me,r[2+j],v))
for r in table(3):
    g=lambda me:simi.loc[(SC[r[0]],15,me)]
    v=[f"{g(x).mean_width:.3f}" for x in ['two_fixed','two_mm','two_reml','two_reml_jr_floor']]+[f"{g(x).rmse:.3f}" for x in ['two_fixed','two_mm','two_reml']]+[f"{g('two_reml').bias:+.3f}"]
    if v!=r[1:]: bad.append(('T3',r,v))
si=s.set_index(['scenario','k','design','knots','method'])
C=[(3,3),(3,4),(5,3),(5,4),(5,5)]
for r in table(4):
    v=[f"{100*si.loc[(SC[r[0]],int(r[1]),a,b,'two_reml')]['cov']:.1f} ({100*si.loc[(SC[r[0]],int(r[1]),a,b,'two_reml')].mcse:.1f})" for a,b in C]
    if v!=r[2:]: bad.append(('T4',r,v))
for r in table(5):
    k=int(r[0]); v=[]
    for a,b in C:
        g=d[(d.design==a)&(d.knots==b)&(d.k==k)&(d.method=='two_reml')]
        v.append(f"{100*(1-g.ok.astype(bool).mean()):.1f}")
    if v!=r[1:]: bad.append(('T5',r,v))
for r in table(6):
    a,b=map(int,r[1].split(', '))
    x=si.loc[(SC[r[0]],15,a,b,'two_reml')]; y=si.loc[(SC[r[0]],15,a,b,'two_mm')]
    rm=S[(S.design==a)&(S.knots==b)&(S.k==15)&(S.scenario==SC[r[0]])&(S.method=='two_reml')].rmse_mcse.iloc[0]
    v=[f"{x.rmse:.3f} ({rm:.3f})",f"{x.med:.3f}",f"{y.med:.3f}",f"{100*y['cov']:.1f} ({100*y.mcse:.1f})"]
    if v!=r[2:]: bad.append(('T6',r,v))
print('table mismatches',len(bad),bad[:10])
# text claims
c=sim.assign(c=100*sim.coverage)
p=c.pivot_table(index=['scenario','k'],columns='method',values='c')
re4=['two_mm','two_reml','two_reml_jr','two_reml_jr_floor']
print('fixed',p.two_fixed.min(),p.two_fixed.max())
for nm,l in [('lin',['1_linear']),('thrU',['4_threshold','5_ushape']),('logk',['3_log','6_jshape']),('quad',['2_quadratic','7_curved_het']),('nonlin',list(SC.values())[1:])]:
    q=p.loc[l][re4]; print(nm,q.min().min(),q.max().max())
for col in ['two_reml_jr_floor','two_reml_jr']:
    df=p[col]-p.two_reml
    print(col,'-reml by k',df.groupby(level='k').agg(['min','max']).round(2).to_dict('index'))
print('max mcse main',100*sim.coverage_mcse.max(),'nok min',sim.n_ok.min())
print('max mcse ext',100*s.mcse.max(), 'reml',100*s[s.method=='two_reml'].mcse.max())
P=pd.read_csv(R/'results/knots_paired.csv'); print('paired max mcse',100*P.mcse.max())
pp=P[(P.design==3)&(P.method=='two_reml')&(P.knots_a==4)]
print((100*pp.groupby('scenario')['diff'].agg(['min','max'])).round(2))
b=by[(by.k==15)&(by.method=='two_reml')]
for sc,x in [('6_jshape',10),('6_jshape',40),('6_jshape',100),('3_log',10)]:
    g=b[(b.scenario==sc)&(b.dose==x)]; print(sc,x,g['cov'].values,g.err.values)
BD=pd.read_csv(R/'results/knots_bydose.csv')
print(BD[(BD.k==15)&(BD.scenario=='3_log')&(BD.method=='two_reml')&(BD.dose==10)][['design','knots','coverage']])
# paired-set 3-knot check
w=ok.set_index(['design','scenario','k','method','rep','knots'])['cov'].unstack('knots')
mx=[]
for key,g in w[w.index.get_level_values('method')=='two_reml'].groupby(level=[0,1,2]):
    full=g[3].mean()
    for nk in [4,5]:
        if nk in g and g[nk].notna().any():
            sub=g[3][g[nk].notna()&g[3].notna()].mean(); mx.append((100*abs(sub-full),key,nk))
print('max 3-knot subset diff',max(mx))
mm=s[(s.method=='two_mm')&(((s.design==3)&(s.knots==4))|((s.design==5)&(s.knots==5)))]
print('mm sat cov',100*mm['cov'].min(),100*mm['cov'].max())
q=s[s.k==15].pivot_table(index=['scenario','design','knots'],columns='method',values='med'); r=q.two_mm/q.two_reml
print(r.round(2).unstack([1,2]).to_string())
e=s[((s.design==3)&(s.knots==4))|((s.design==5)&(s.knots>=4))].pivot_table(index=['scenario','design','knots','k'],columns='method',values='cov')*100
for col in ['two_reml_jr','two_reml_jr_floor']:
    df=e[col]-e.two_reml; print(col,df.min(),df.max())
e5=s[(s.method=='two_reml')&(s.design==5)&(s.knots==5)]
for sc,g in e5.groupby('scenario'): print(sc,100*g['cov'].min(),100*g['cov'].max())
l=s[(s.scenario=='1_linear')&(s.method=='two_reml')]; print('linear',100*l['cov'].min(),100*l['cov'].max())
# failures by method / cause
f=d.assign(f=~d.ok.astype(bool)).groupby(['design','knots','method']).f.sum(); print(f.to_string())
fs=d[(d.method=='two_reml')].assign(f=lambda x:~x.ok.astype(bool)).groupby(['design','knots','scenario','k']).f.mean()
print('5-5 k30',fs.loc[5,5].xs(30,level='k').round(3).to_dict())
eq=pd.read_csv(R/'results/equivalence_check.csv'); print(len(eq),eq.code_vs_dosresmeta.max(),eq.onestage_vs_twostage_est.median(),eq.onestage_vs_twostage_est.max(),eq.onestage_vs_twostage_se.max(),eq.converged.all(), eq.k.unique())
j=pd.read_csv(R/'results/jr_univariate_check.csv'); print(len(j), j.max().to_dict())
# 4-knot MM, REML-vs-MM at 3 knots
q3=s[(s.design==3)&(s.knots==4)&(s.method=='two_reml')]; print(q3.groupby('scenario')['cov'].agg(['min','max']))
