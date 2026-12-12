import re,json,urllib.request,sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
t=open('manuscript.md',encoding='utf-8').read().split('## References')[1]
for line in t.strip().splitlines():
    m=re.match(r'(\d+)\. (.*)',line)
    if not m: continue
    n,txt=m.groups()
    for d in re.findall(r'doi:(10\.[^\s]+)',txt):
        d=d.rstrip('.,;')
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/'+d,headers={'User-Agent':'refcheck/1.0'}),timeout=30))['message']
            print(n,d,'OK',r['title'][0][:60],'|',r.get('issued',{}).get('date-parts',[[None]])[0][0],'|',r.get('volume'),r.get('page'))
        except Exception as e: print(n,d,'FAIL',e)
