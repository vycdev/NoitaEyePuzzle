"""Supplemental literal995 binary replay; no new puzzle search method."""
from mo1003_common import *
def main():
 clock('stage0_literal_binary_identity_recheck_begin')
 original=S995/'generated/engine';build=read(S995/'BUILD995.json');assert sha(original)==build['binary']
 source=ROOT/'scripts/n1x995_engine.cpp';assert sha(source)==build['source']
 (ROOT/'scripts/mo1003_replay_995_original.cpp').write_bytes(source.read_bytes())
 target=G/'replay_original995';target.write_bytes(original.read_bytes());target.chmod(0o755);assert sha(target)==sha(original)
 p=parse(S995/'generated/inputs/anatomy_p0.in','995')
 hs,s=call('literal995_wall0',p,target,'-',format='995');assert not hs and s['status']=='UNKNOWN'
 write(R/'LITERAL_REPLAY1003.json',dict(passed=True,binary_identical_to_original995_build=True,source_sha256=sha(source),binary_sha256=sha(target),row=s,classification='Supplemental identity verification after the pilot stop, not a new research variant or gate.',timed_node_totals_not_expected_to_match=True))
 clock('stage0_literal_binary_identity_recheck_complete')
if __name__=='__main__':main()
