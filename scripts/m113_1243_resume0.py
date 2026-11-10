"""Reconstruct wrappers for sealed, completed roots; never rerun a solver."""
from m113_1243_tail import *
def main():
    setup();d=readspec(0)['design'];cases=read(G/'actual_cases.json');rr=[]
    for c in cases:
        label='TAIL0_ROOT_'+c['label'];ip=G/'inputs'/(label+'.txt');op=G/'outputs'/(label+'.json');gz=G/'outputs'/(label+'.deaths.u16.gz');obj=read(op)
        assert obj['visited']==d['count']and sum(obj['death_histogram'])+len(obj['legal'])==d['count']
        with gzip.open(gz,'rb')as f:raw=f.read()
        assert len(raw)==2*d['count'];rawpin=dict(path=str((G/'outputs'/(label+'.deaths.u16')).relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());head=list(map(int,ip.read_text().splitlines()[0].split()));assert head[:4]==[d['recipe'],d['first'],d['count'],d['root_cells']]
        rec=dict(status='COMPLETE',label=label,limit=d['root_cells'],first=d['first'],count=obj['visited'],legal_count=len(obj['legal']),seconds=obj['seconds'],input=pin(ip),output=pin(op),trace_fnv64=obj['trace_fnv64'],death_histogram=obj['death_histogram'],deaths=dict(**pin(gz),uncompressed=rawpin,format='gzip little-endian uint16 per key;65535=survivor'))
        rr.append(dict(case=c,receipt=rec))
    dump('TAIL0_ROOT_SEAL1243',dict(utc=utc(),design=d,rows=rr,reconstructed_wrapper_only=True));dump('TAIL_ROOT_WRAPPER_REPAIR1243',dict(utc=utc(),reason='A wrapper asserted every original parent passed the extra entry-comparison root. Parent0 instead has an additional literal comparison(0,54)/(1,57); this is already an exact initial ownS3death. All17nativecausalrootcensuses had completed with matching per-key gzip streams before the assertion. Preserve those inputs/outputs, rebuild only metadata wrappers, and handle structural deaths explicitly. No model, key range, prediction, native code or numerical output changes; no root repeated.',parent0=base.rootS3(getct(cases[1])),native=pin(G/'tail_decoder_core'),old_engine=pin(R/'TAIL_ENGINE1243_CORE.json')));checkpoint('preserve all completed tail0 roots and repair structural-death wrapper')
    contrast(0);gates(0)
if __name__=='__main__':main()
