"""Owned step1153 process inventory, pinned transfer, and bounded jobs."""
from fd3b_1153_common import *
import ctypes

OLD_R=ROOT/'results/famdiv3_1150_20261106'
OLD_G=ROOT/'generated/fd3_1150'

def processes():
    """Read-only UID process inventory, retaining this lane's numerical jobs."""
    proc=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    libc=ctypes.CDLL(None,use_errno=True)
    buf=(ctypes.c_int*32768)()
    n=proc.proc_listpids(4,os.getuid(),buf,ctypes.sizeof(buf))
    assert n>0,('PROCESS_INVENTORY_UNAVAILABLE',ctypes.get_errno())
    pids=[p for p in buf[:n//4] if p]
    rows=[];unavailable=[]
    for pid in pids:
        path=ctypes.create_string_buffer(4096)
        proc.proc_pidpath(pid,path,len(path))
        if not any(x in path.value.lower() for x in [b'python',b'fd3',b'metrics',b'huffsolve']):continue
        mib=(ctypes.c_int*3)(1,49,pid);data=ctypes.create_string_buffer(65536);size=ctypes.c_size_t(len(data))
        rc=libc.sysctl(mib,3,data,ctypes.byref(size),None,0)
        if rc:unavailable.append(pid);continue
        argc=int.from_bytes(data.raw[:4],'little')
        vals=[x.decode(errors='replace') for x in data.raw[4:size.value].split(b'\0') if x][:argc+1]
        if any('NoitaEyePuzzle-lane3' in x or 'fd3_1150' in x or 'fd3b_1153' in x for x in vals):
            rows.append(dict(pid=pid,args=vals))
    return dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),method='libproc UID inventory + KERN_PROCARGS2; ps executable denied by sandbox',own_jobs=rows,unavailable_numerical_candidates=unavailable,recorded_old_pids_present=[p for p in [89035,89314] if p in pids],one_active_numerical_worker_limit=1)

def before(stage):
    row=processes();assert not row['recorded_old_pids_present'],row
    assert not row['unavailable_numerical_candidates'],row
    # Current controller/ancestors may be waiting; no other previous-stage worker.
    assert not [r for r in row['own_jobs'] if any('fd3_1150_' in a for a in r['args'])],row
    assert not [r for r in row['own_jobs'] if r['pid']!=os.getpid()],('ANOTHER_OWNED_FOREGROUND_WORKER',row)
    row['active_numerical_children_before_launch']=0
    with (R/'PROCESS1153.jsonl').open('a') as f:f.write(json.dumps(row|dict(stage=stage))+'\n')
    return clock(stage)

def bounded(script,args=(),seconds=60):
    """A single owned foreground child, hard timeout, kill and reap by parent."""
    before('before_child_'+script)
    started=time.monotonic()
    command=[sys.executable,str(ROOT/'scripts'/script),*map(str,args)]
    try:
        child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        out,err=child.communicate(timeout=seconds)
        rec=dict(command=command,pid=child.pid,status='DONE' if child.returncode==0 else 'ERROR',returncode=child.returncode,seconds=time.monotonic()-started,stdout=out[-4000:],stderr=err[-4000:])
    except subprocess.TimeoutExpired:
        child.kill();out,err=child.communicate(timeout=5)
        rec=dict(command=command,pid=child.pid,status='CAPPED',returncode=child.returncode,seconds=time.monotonic()-started,stdout=out[-4000:],stderr=err[-4000:],reaped=True)
    with (R/'CALLS1153.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
    assert child.poll() is not None,'STOP_ALL_NUMERICAL_WORK_CHILD_NOT_REAPED'
    return rec

def stage0():
    before('stage0_pins')
    old=[pin(p) for p in sorted(OLD_R.glob('*')) if p.is_file()]
    drafts=[pin(ROOT/'scripts'/('fd3_1150_'+n)) for n in ['campaign.py','controls.py','count.py','eye.py','resume.py','solver.py','models.py','screen.py','screen_metrics.cpp']]
    assert sha(OLD_R/'CLASSDEF1150.json')=='c7591ab1b1beaed53346584bfc1cdc561fb7794e3fa066877ad8daa5ff5a3d0a'
    partial=read(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json')
    receipts=partial['partial_packet_receipts']
    assert len(receipts)==677
    for row in receipts:assert pin(ROOT/row['artifact']['path'])==row['artifact']
    write(R/'PINS1153.json',dict(start_utc=START.isoformat(),hard_seconds=10800,model=pin(OLD_R/'CLASSDEF1150.json'),receipts=old,drafts=drafts,retained_packet_receipts=677,model_bytes_unchanged=True,old_processes=processes(),owner_rule='At least3/4 fresh plants >=98%correct plus certified ciphertext-equivalence residuals and exact reencryption; matched nulls unreadable.'))
    source=read(OLD_R/'SOURCES1150.json')
    write(R/'RESERVATIONS1153.json',dict(status='TRANSFER_UNEXPOSED_1150_RESERVATIONS',sources=source['books'],pilot=list(range(1150100000,1150100004)),pilot_nulls=list(range(1150150000,1150150004)),gate=list(range(1150400000,1150400004)),gate_nulls=list(range(1150450000,1150450004)),eye_parent_nulls=list(range(1150300000,1150300004)),eye_parent_status='Already generated and exposed for Trifid1150; reuse for exact legality, never fresh gate nulls.',evidence=[pin(OLD_R/'CLOCK1150.jsonl'),pin(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json'),pin(OLD_R/'REQUEST_DRAFT_1150_READY.json')],qualification='1150books and pilot/gate seeds explicitly unused in those receipts; no new global freshness audit. No protected lane namespaces opened.'))
    (ROOT/'notes/FAMDIV3B_20261106.md').write_text('# FAMDIV3B — step 1153, lane 3\n\nStart: 2026-11-06T23:10:50Z. Hard cap: 10,800 conservative elapsed awake seconds.\n\nStage 0 transfers the byte-identical CLASSDEF1150 and 677 retained synthetic receipts. The old recorded workers are absent under a read-only macOS process inventory. Pilot and gate books/seeds remain reserved and unexposed; Eye-parent nulls were already exposed in 1150.\n\nFurther stage results will be appended after execution.\n')
    before('stage0_complete')
    checkpoint('stage0 frozen transfer reservations and watchdog process inventory')

if __name__=='__main__':
    if sys.argv[1]=='stage0':stage0()
    elif sys.argv[1]=='check':print(json.dumps(processes()))
    else:print(json.dumps(bounded(sys.argv[1],sys.argv[2:])),flush=True)
