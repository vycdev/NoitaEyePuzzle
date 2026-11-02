"""Single raw read under staged, authenticated step933 adapter rules."""
from c1k1_eye_common933 import *
import subprocess
def main():
    checkpoint('stage1_before_input');start=time.monotonic()
    assert read(R/'PINS.json')['pass_pins']
    for m in ['C1','K1']:
        s=read(R/'STANDIN_TEST.json')['summaries'][m]
        assert s['standin_correct']==1027 and s['null_readable']==[0]*4 and s['caps']==0, 'FAILED_CONTROL'
    doc=R/'EYE_INPUT933.md';rel=str(doc.relative_to(ROOT))
    assert subprocess.check_output(['git','show',':'+rel])==doc.read_bytes(), 'ADAPTER_NOT_STAGED'
    assert not (R/'RAW_READ_STARTED.json').exists(), 'NO_SECOND_RAW_READ'
    reference=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')
    expected='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    assert reference['ciphertext_sha256']==expected
    write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),adapter_sha256=sha(doc),raw_read_allowance=1))
    try:
        raw=(ROOT/'data/derived/messages.json').read_bytes()  # The only raw Eye read.
        actual=hashlib.sha256(raw).hexdigest();assert actual==expected
        data=json.loads(raw)['messages']
        names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
        assert reference['names']==names
        cipher=[data[n]['values'][1:] for n in names]
        lengths=[98,102,117,101,136,123,118,119,113]
        assert list(map(len,cipher))==lengths
        assert all(type(x) is int and 0<=x<=82 for b in cipher for x in b)
        assert len(set(sum(cipher,[])))==83
        assert all(x!=y for b in cipher for x,y in zip(b,b[1:]))
        for i in range(9):
            for j in range(i+1,9):
                groups=[(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
                f=max(n for members,n in groups if i in members and j in members)
                assert cipher[i][:f]==cipher[j][:f] and cipher[i][f]!=cipher[j][f]
        path=G/'EYE_INPUT.json';write(path,dict(ciphertext=cipher))
        write(R/'INPUT_RECEIPT.json',dict(label='INPUT_PASSES',source_sha256=actual,raw_reads=1,
            names=names,indexing='original c1 onward; drop c0',lengths=lengths,labels=83,doubles=0,
            exact_opening_forks=36,adapter_sha256=sha(doc),packet_sha256=sha(path),packet_bytes=path.stat().st_size))
    except Exception as exc:
        write(R/'INPUT_RECEIPT.json',dict(label='INPUT_BLOCKED',reason=repr(exc),raw_reads=1))
        raise
    charge('stage1_single_read_frame_checks',time.monotonic()-start)
    checkpoint('stage1_input_complete',packet_sha256=sha(path))
if __name__=='__main__':main()
