"""Collect sealed native Eye/parent verdict metadata; never open their inputs."""
from jc1215_common import *
def main():
    clock('collect_finished_job_receipts');watch(True);publication();j=job_path();donor=j.parents[3];s=read(j/'PROGRESS.json');rows=[]
    assert s['effective_deadline_utc']=='2026-11-10T20:18:07+00:00'
    for tag,row in sorted(s['completed'].items()):
        if not tag.startswith('eye_'):continue
        seal=row['seal'];record=dict(tag=tag,status=row['status'],seconds=row['seconds'],cap=row['cap'])
        for field in ['output','resource']:
            q=seal.get(field)
            if not q:continue
            p=donor/q['path'];assert (p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())==(q['bytes'],q['sha256']);record[field]=q
        if seal.get('resource'):
            m=read(donor/seal['resource']['path']);assert m['reaped'] and m['peak_threads']<=1 and m['peak_rss_bytes']<=6*1024**3
            record['resource_summary']={k:m[k] for k in ['reason','seconds','peak_rss_bytes','peak_threads','reaped']}
        if seal.get('output'):
            o=read(donor/seal['output']['path']);record['native_counters']={k:o.get(k) for k in ['status','complete','global_settings','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','memo_hits','alias_skips']}
        rows.append(record)
    dump('JOB_COLLECT1215',dict(utc=utc(),state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip(),phase=s['phase'],completed_calls=len(s['completed']),Eye_imports=s['Eye_imports'],effective_deadline=s['effective_deadline_utc'],rows=rows,pending_active=s['active'],inputs_opened_or_hashed=0,read_only_donor=str(donor),COSTAS=s['designs'].get('M1_COSTAS19'),readable_Eye=any(d.get('Eye',{}).get('readable_Eye',False) for d in s['designs'].values())))
    checkpoint('collect sealed job verdicts resources and unchanged deadline')
if __name__=='__main__':main()
