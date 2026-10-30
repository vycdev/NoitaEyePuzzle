#!/Users/vycdev/eyeloop/venv/bin/python
import hashlib,json,pathlib,subprocess
R=pathlib.Path.cwd();D=R/'results/corner_map_e_independent_rebuild_20261030/generated';out={}
for name,anchor,old,new in [('661','5e91fa8c','r63_held_out_card_20261030','repeat_map_delay_tension_20261030'),('680','99caea60','repeat_map_delay_tension_20261030','repeat_map_repair_frontier_20261030')]:
    data=json.loads((R/'results'/new/'AUTHENTICATION.json').read_text());checks=[]
    for item in data['files']:
        p=R/item['path'];raw=p.read_bytes(); blob=subprocess.run(['git','show',f'{anchor}:{item["path"]}'],capture_output=True,check=True).stdout
        actual=hashlib.sha256(raw).hexdigest();assert actual==item['sha256'] and len(raw)==item['bytes'] and raw==blob,(name,str(p))
        # Only compare inherited copies actually present; generated/source fields are separately authenticated.
        target=pathlib.Path(str(p).replace('/results/'+old+'/', '/results/'+new+'/',1))
        copy_exists=target.exists() and target.is_file()
        if copy_exists and '/reused611/' in str(target):assert target.read_bytes()==raw,(name,str(target))
        checks.append({'path':item['path'],'sha256':actual,'committed_match':True,'inherited_copy_checked':copy_exists and '/reused611/' in str(target)})
    out[name]={'anchor':anchor,'files':checks,'checked':len(checks),'copy_checked':sum(x['inherited_copy_checked'] for x in checks)}
for anchor,names in [('5e91fa8c',['results/r63_held_out_card_20261030/GENERATED_MANIFEST.json']),('99caea60',['results/repeat_map_delay_tension_20261030/PROTOCOL_661.json','results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json']),('af578177',['results/repeat_map_repair_frontier_20261030/PROTOCOL_680.json','results/repeat_map_repair_frontier_20261030/source680.cjs','results/repeat_map_repair_frontier_20261030/worker680.cjs']),('c4bbdd39',['results/repeat_map_repair_frontier_20261030/GENERATED_MANIFEST.json'])]:
    for name in names:
        p=R/name;raw=p.read_bytes();blob=subprocess.run(['git','show',f'{anchor}:{name}'],capture_output=True,check=True).stdout;assert raw==blob,(anchor,name)
        out.setdefault('anchors',[]).append({'commit':anchor,'path':name,'sha256':hashlib.sha256(raw).hexdigest()})
(D/'DEPENDENCIES.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print([(k,v['checked'],v['copy_checked']) for k,v in out.items() if k!='anchors'])
