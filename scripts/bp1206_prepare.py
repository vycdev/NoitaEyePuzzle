"""Restore pinned public assets locally; never import an Eye packet or submit.

The ignored asset donor is the completed lane3 task, read-only. Public source
bytes can also be fetched from their committed URLs and must match their pins.
"""
from bp1206_common import *
from bp1206_supervisor import run
import urllib.request,unicodedata

def ensure_executable(p):
 p=Path(p)
 if not p.stat().st_mode&0o100:p.chmod(p.stat().st_mode|0o100)
 assert os.access(p,os.X_OK),'Pinned engine must be executable by this task owner'
def mode_test():
 source=ROOT/'generated/bp1206/bp1206_solver3';probe=G/'tmp/preparation_mode_probe';shutil.copyfile(source,probe);probe.chmod(0o600);before=probe.stat().st_mode&0o777;ensure_executable(probe);after=probe.stat().st_mode&0o777;assert before==0o600 and after==0o700 and probe.read_bytes()==source.read_bytes();probe.unlink();dump('PREPARATION_MODE1206',dict(status='PASS',copied_binary_before_mode=oct(before),restored_binary_after_mode=oct(after),bytes_unchanged=True,R_calls=0,Eye_imports=0,probe_removed=True));print('EXECUTABLE RESTORE PASS;0Rcalls/0Eyeimports',flush=True)
def main():
 frozen=read(R/'LONG_DECODER_FREEZE1206.json');old=read(ROOT/'results/basemem_1203_20261108/DECODER_FREEZE1203.json');forbidden={(ROOT/old['Eye']['cache']).resolve(),(ROOT/'data/derived/messages.json').resolve()}
 def audit(event,args):
  if event=='open'and isinstance(args[0],(str,bytes,os.PathLike)):assert Path(os.fsdecode(args[0])).resolve()not in forbidden,'PREPARATION_EYE_ACCESS_FORBIDDEN'
 sys.addaudithook(audit)
 for s in read(R/'SOURCES1206.json')['books']:
  raw=ROOT/s['raw']['path'];body=ROOT/s['body']['path'];raw.parent.mkdir(parents=True,exist_ok=True)
  if not raw.exists():raw.write_bytes(urllib.request.urlopen(s['url'],timeout=45).read())
  assert pin(raw)==s['raw'];text=raw.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and b
  if not body.exists():body.write_text(text[a.end():b.start()])
  assert pin(body)==s['body']
 # All donor paths are exact, task-owned and read-only. Never copy Eye input.
 donor=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/bp1206')
 for item in frozen['pins']:
  p=ROOT/item['path']
  if p.exists():assert pin(p)==item;continue
  assert p.is_relative_to(G),'Missing tracked source pin; restore the frozen commit'
  source=donor/p.relative_to(G);assert source.exists(),'Pinned ignored asset unavailable from task donor: '+str(source)
  p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,p);assert pin(p)==item
 binary=ROOT/frozen['engine']['path']
 if not binary.exists()and(donor/binary.relative_to(G)).is_file():shutil.copyfile(donor/binary.relative_to(G),binary)
 if not binary.exists():
  with(G/'logs/prepare_build.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/bp1206_solver3.cpp','-o',str(binary)],120,G/'logs/prepare_build.resource.json',stdout=f)
  assert m['reason']=='EXIT'
 ensure_executable(binary)
 assert pin(binary)==frozen['engine']
 relative=str((R/'LONG_DECODER_FREEZE1206.json').relative_to(ROOT));commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],text=True).strip();published=subprocess.check_output(['git','show',commit+':'+relative]);assert hashlib.sha256(published).hexdigest()==pin(R/'LONG_DECODER_FREEZE1206.json')['sha256'];assert subprocess.run(['git','merge-base','--is-ancestor',commit,'refs/remotes/origin/main']).returncode==0
 write(G/'DECODER_FREEZE_COMMIT1206.json',dict(commit=commit,freeze=pin(R/'LONG_DECODER_FREEZE1206.json')));dump('PREPARATION1206',dict(status='PASS',Eye_imports=0,pins=len(frozen['pins']),engine=frozen['engine'],freeze_commit=commit));print('PREPARATION PASS;0Eyeimports;0submissions',flush=True)
if __name__=='__main__':mode_test()if '--mode-test'in sys.argv else main()
