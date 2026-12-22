import sys,json,os,re
txt=open('Packages',encoding='utf-8').read(); out=[]
try: ov=json.load(open('overrides.json',encoding='utf-8'))
except: ov={}
norm={k.split('/')[-1]:v for k,v in ov.items()}
try: cm=json.load(open('categories.json',encoding='utf-8')); cats=cm.get('assignments',{}) if isinstance(cm,dict) else {}
except: cats={}
cats={k.split('/')[-1]:v for k,v in cats.items()}
try: details=json.load(open('package-details.json',encoding='utf-8'))
except: details={}
repo_url=os.environ.get('REPO_URL','').rstrip('/')
gh_repo=os.environ.get('GITHUB_REPOSITORY','').split('/')
if len(gh_repo)==2 and all(gh_repo):
    gh_owner,gh_name=gh_repo
    repo_url='https://'+gh_owner+'.github.io'+('' if gh_name.lower().endswith('.github.io') else '/'+gh_name)
m=0
for b in txt.split('\n\n'):
    if not b.strip(): out.append(b); continue
    lines=b.split('\n'); fn=None; pkg=''
    for l in lines:
        if l.startswith('Filename:'): fn=l.split(':',1)[1].strip()
        elif l.startswith('Package:'): pkg=l.split(':',1)[1].strip()
    key=fn.split('/')[-1] if fn else None; o=norm.get(key); sec=cats.get(key,''); dm=details.get(pkg,{}) if isinstance(details,dict) else {}
    slug=re.sub(r'[^A-Za-z0-9._-]+','_',pkg).strip('_') or 'package'
    icon_path=(dm.get('icon') or '') if isinstance(dm,dict) else ''
    icon=(repo_url+'/'+str(icon_path).lstrip('/')) if repo_url and icon_path else ''
    dep=(repo_url+'/depictions/'+slug+'.json') if repo_url and (dm.get('description') or dm.get('screenshots') or dm.get('downloadCount') is not None) else ''
    if o or sec or dep or icon:
        nm=(o.get('name') or '') if o else ''; ds=(o.get('desc') or o.get('description') or '') if o else ''
        nl=[]; replaced=False
        for l in lines:
            if l.startswith('Name:') and nm: nl.append('Name: '+nm); replaced=True
            elif l.startswith('Description:') and ds: nl.append('Description: '+ds); replaced=True
            elif l.startswith('Section:') and sec: nl.append('Section: '+sec); replaced=True
            elif l.startswith('SileoDepiction:') and dep: nl.append('SileoDepiction: '+dep); replaced=True
            elif l.startswith('Icon:') and icon: nl.append('Icon: '+icon); replaced=True
            else: nl.append(l)
        if not replaced and (nm or ds or sec):
            ins=[]; added=False
            for l in nl:
                if l.startswith('Package:') and not added and nm: ins.append('Name: '+nm); added=True
                ins.append(l)
            nl=ins
        if sec and not any(x.startswith('Section:') for x in nl): nl.insert(1,'Section: '+sec)
        if dep and not any(x.startswith('SileoDepiction:') for x in nl): nl.insert(1,'SileoDepiction: '+dep)
        if icon and not any(x.startswith('Icon:') for x in nl): nl.insert(1,'Icon: '+icon)
        m+=1; out.append('\n'.join(nl))
    else: out.append(b)
open('Packages','w',encoding='utf-8').write('\n\n'.join(out))
print('metadata overrides applied:',m)