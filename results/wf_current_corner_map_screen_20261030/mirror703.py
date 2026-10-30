"""Rebuild task-owned dependency and source mirrors from authenticated inputs."""
import pathlib,shutil,json,hashlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';C=G/'closure';ref=ROOT/'results/repeat_map_delay_tension_20261030/reused611';wf=ROOT/'results/wf_corner_confirmation_v3_20261030'
assert not C.exists(),'start in empty task-owned generated/closure'
C.mkdir(parents=True);shutil.copytree(ref/'vendor',C/'vendor');(C/'wf').mkdir()
for name in ('machines599.cjs','constructions599.cjs'):shutil.copyfile(ref/name,C/name)
for name in ('keys437.cjs','keys450.cjs','keys426.cjs','keys419.cjs','keys406.cjs','canonical419.cjs'):shutil.copyfile(wf/name,C/'wf'/name)
p=C/'vendor/results/marathon31_delayed_commit_20261030/source.cjs';s=p.read_text();assert s.count('module.exports={packet,forks};')==1;p.write_text(s.replace('module.exports={packet,forks};','module.exports={packet,forks,editedSource};'))
q=C/'marathon18_late_resync_20261029/encoders.cjs';q.parent.mkdir();shutil.copyfile(C/'vendor/results/marathon18_late_resync_20261029/encoders.cjs',q)
w=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030/generated/injected397_packets.jsonl');assert hashlib.sha256(w.read_bytes()).hexdigest()=='60fdf7820dee2b9d301496a86b0950ad043d87becf71a057c4a448d0e6d63c66';shutil.copyfile(w,G/'injected397_packets.jsonl')
