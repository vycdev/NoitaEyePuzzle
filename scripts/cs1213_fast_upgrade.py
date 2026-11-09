"""Equivalent shared-domain optimization, validated before queued Stage1 calls."""
from cs1213_stage1 import *
def main():
 clock('stage1_shared_domain_upgrade');disk('upgrade');worker_policy('upgrade');p=ROOT/'scripts/cs1213_core_fast.cpp';s=p.read_text().replace('for(int sh=0;sh<key.P;sh++){Dom x;x.fill(ALL83);','for(int sh=0;sh<key.P;sh++){Dom x=d;');p.write_text(s)
 # At most two single-thread owned numerical children including the old sweep.
 # The other existing child is untouched; this bounded build/control is the second.
 old=pin(G/'core_fast');before=utc();res=wave([('build_core_v2',['/usr/bin/clang++','-O3','-std=c++17',str(p),'-o',str(G/'core_v2')],120)],'bounded_second_child_upgrade');assert res['build_core_v2']['returncode']==0
 jobs=[('necessity_v3',[str(G/'core_v2'),str(G/'inputs/necessity.txt'),str(G/'outputs/necessity_v3.jsonl'),'-1'],180)]
 ip=G/'inputs/Eye_ALIGN_ONLY.txt';jobs.append(('rate_v2',[str(G/'core_v2'),str(ip),str(G/'outputs/rate_v2.json'),'256','4096'],45))
 wave(jobs,'v2_necessary_and_rate_checks');out=[json.loads(s)for s in(G/'outputs/necessity_v3.jsonl').read_text().splitlines()];assert len(out)==2200 and all(x['surviving_tuples']==1 for x in out);a=read(G/'outputs/rate_v2.json');b=read(G/'outputs/Eye_PFXWORD7_ALIGN_ONLY.json');assert a['tuples_tested']==b['tuples_tested']==4096 and a['surviving_tuples']==b['surviving_tuples']
 shutil.copyfile(G/'core_fast',G/'core_fast_v1');new=pin(G/'core_v2');shutil.copy2(G/'core_v2',G/'core_fast.new');os.replace(G/'core_fast.new',G/'core_fast')
 # Change only pending input caps. Already-running/finished files are preserved.
 active=read(R/'PROGRESS1213.json')['active'];active={x['tag']for x in active};changed=[]
 for ip in sorted((G/'inputs').glob('full_*_ALIGN_ONLY.txt')):
  tag=ip.stem;op=G/f'outputs/{tag}.json'
  if tag in active or op.exists():continue
  oldpin=pin(ip);text=ip.read_text();ip.write_text(text.replace('180 0\n','145 0\n',1));changed.append(dict(before=oldpin,after=pin(ip)))
 dump('SHARED_DOMAIN_UPGRADE1213',dict(utc=utc(),started=before,old_binary=old,new_binary=new,replacement_utc=utc(),positive_checks=2200,rate=a,proof='Before suffix-alternative construction, intersect with the already necessary shared domain d. The later prefix-domain combination already intersects with d, so distributivity gives identical final options. Earlier empty-domain rejection avoids constructing useless alternatives. Free-multiplier projection additionally retains v=0, which is unaffected by any multiplier.',resource='A bounded build/control second child overlaps the existing Stage1 sweep. Maximum2singlethreadownednumericalchildren, within ownerlimit. All other waves retain1child while the longjobruns.',prospective_pending_cap_changes=changed,completed_outputs_preserved=True))
if __name__=='__main__':main()
