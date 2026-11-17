from ng1381_run import *
def run():
 began=clock('AUDIT_BEGIN');clock('BUILD_CHECK',True);log=(G/'tmp/check_build.log').open('w');args=['clang++','-std=c++17','-O3','-DNDEBUG','scripts/ng1381_check.cpp','-o',str(G/'check')];cp=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT);event('CHILDREN',event='launch',tag='BUILD_CHECK',pid=cp.pid,cap=120,argv=args)
 try:rc=cp.wait(timeout=120)
 except subprocess.TimeoutExpired:cp.kill();cp.wait();raise
 finally:log.close();event('CHILDREN',event='reap',tag='BUILD_CHECK',pid=cp.pid,returncode=cp.returncode)
 assert rc==0
 checkpoint('AUDIT_FREEZE',binary=pin(G/'check'),source=pin(ROOT/'scripts/ng1381_check.cpp'),cap_per_call=240)
 for tag,src,bp,plant in main_specs():
  tag='DECODE_'+tag;ip=G/'inputs'/(tag+'.txt');ng=G/'outputs'/(tag+'.json.nogoods.jsonl');s=read(R/('PROBE_SEAL_'+tag[7:]+'.json'));use=s['rows_deleted_by_probing']>0 or s['cells_before']!=s['cells_after'];dom=str(ROOT/s['domains']['path']) if use else '-';Path(str(ip)+'.audit').write_text(str(ng)+'\n'+dom+'\n')
  x=calls([dict(tag='AUDIT_'+tag,input=ip,binary=G/'check',cap=240,args=['unused','240'])])[0];assert read(x['op'])['status']=='PASS';assert read(x['op'])['nogoods_replayed']==read(G/'outputs'/(tag+'.json'))['nogood_count']
 checkpoint('AUDITED_NOGOODS',status='PASS',seconds=clock('audit_end')-began,all_stored_cores_replayed_from_original_root=True,truth_not_used=True)
if __name__=='__main__':run()
