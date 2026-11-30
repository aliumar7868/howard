import csv, os, re, json, hashlib, time, sys, wpmcp as mcp
R=sys.argv[1]  # folder with PAGES-AND-SLUGS.csv and the page folders
rows=list(csv.DictReader(open(R+'/PAGES-AND-SLUGS.csv',encoding='utf-8-sig')))
ST='state.json'
state=json.load(open(ST)) if os.path.exists(ST) else {'/':{'id':0,'done':True}}
def save(): json.dump(state,open(ST,'w'),indent=1)
def call(fn,*a):
    for t in range(4):
        try:
            r=fn(*a)
            if isinstance(r,dict) and ('_rpc_error' in r) and t<3: raise Exception(json.dumps(r)[:300])
            return r
        except Exception as e:
            print('  retry',t,e,flush=True); time.sleep(3*(t+1)); mcp.init()
    return fn(*a)
mcp.init()
SKIP={'/'}  # add paths of pages that already exist
for r in rows:
    path=r['Slug (URL)']
    if path in SKIP: continue
    if state.get(path,{}).get('done'): continue
    parent=state.get(r['Parent page'])
    if not parent or not parent.get('id') and r['Parent page']!='/':
        print('SKIP no parent',path,flush=True); continue
    slug=path.strip('/').split('/')[-1]
    s=state.get(path)
    if not s or 'id' not in s:
        c=call(mcp.tool,'elementor-create-page',{'title':r['Page name'],'post_type':'page','template':'default'})
        if 'id' not in c: print('CREATE FAIL',path,c,flush=True); break
        s=state[path]={'id':c['id'],'done':False}; save()
        u=call(mcp.ability,'hostinger-ai/pages-update',{'id':c['id'],'slug':slug,'parent':parent['id']})
        d=u.get('data',{})
        s['slug']=d.get('slug'); save()
        call(mcp.tool,'elementor-update-page-settings',{'post_id':c['id'],'settings':{'template':'default'}})
    pid=s['id']
    d=os.path.join(R,r['Folder in the zip'])
    files=sorted([f for f in os.listdir(d) if re.fullmatch(r'\d\d-.+\.html',f) and not f.startswith('00-')],key=lambda f:int(f[:2]))+['schema.html']
    secs=[{'label':f,'html':open(os.path.join(d,f),'rb').read().decode('utf-8')} for f in files]
    ok=True
    for i in range(0,len(secs),4):
        res=call(mcp.ability,'html-sections/add-to-draft',{'post_id':pid,'mode':'replace' if i==0 else 'append','sections':secs[i:i+4]})
        dd=res.get('data',res) if isinstance(res,dict) else {}
        if not isinstance(dd,dict) or not dd.get('all_exact'):
            print('ADD FAIL',path,json.dumps(res)[:600],flush=True); ok=False; break
    if not ok: continue
    v=call(mcp.ability,'html-sections/list',{'post_id':pid}).get('data',{})
    exp=[hashlib.sha256(open(os.path.join(d,f),'rb').read()).hexdigest() for f in files]
    got=[e['html_widgets'][0]['sha256'] if e['html_widgets'] else None for e in v.get('top_level_elements',[])]
    s.update(done=(got==exp), widgets=len(got), files=len(files), status=v.get('status'), slug=v.get('slug'), template=v.get('template')); save()
    print(f"{'OK ' if s['done'] else 'BAD'} {pid:>4} {path} slug={s['slug']} widgets={len(got)}/{len(files)}",flush=True)
print('FINISHED',flush=True)
