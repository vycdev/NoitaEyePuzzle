from runtime903 import *
def run():
    clock('AGREEMENT_EN_BEFORE');t=time.monotonic();ref=json.loads((P/'REFERENCE_EN.json').read_text());cells={};ps=[]
    for cell in ['HDR_I','HDR_K']:
        r=json.loads((P/('AGREEMENT_STUDY_'+cell+'.json')).read_text());o=ref[cell];tests={}
        for e in ['MAPW','LATE5','joint']:
            k=r['parent']['events'][e];j=o['events']['joint_map_late' if e=='joint' else e]
            tests[e]=dict(new=k,new_n=2048,reference=j,reference_n=o['n'],p=prop(k,2048,j,o['n']));ps.append(tests[e]['p'])
        cells[cell]=dict(tests=tests,measurements=r)
    passed=all(p>=.01 for p in ps)
    save('AGREEMENT_EN.json',dict(passed=passed,label='AGREES_EN' if passed else 'REBUILD_DISAGREES_EN',scope_line=SCOPE,all_six_p=ps,cells=cells,scientific_files_unchanged=True))
    charge('agreement_finalizer',t);clock('STAGE1_CHECKPOINT',passed=passed,p=ps)
    print(canonical(dict(passed=passed,p=ps)))
    return passed
if __name__=='__main__':run()
