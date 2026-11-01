"""Administrative rebase preservation, no scientific execution."""
import json
import subprocess
import sys
from runtime import ROOT,entry,clock,write,digest

G=['git','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false']
def git(*a):return subprocess.check_output(G+list(a),cwd=ROOT.parents[1],stdin=subprocess.DEVNULL)

if __name__=='__main__':
    entry();mode=sys.argv[1];clock('delivery:before:lineage:'+mode)
    frozen=json.loads((ROOT/'FREEZE.json').read_bytes());target=ROOT/'generated/lineage'
    receipt=ROOT/'REBASE_LINEAGE.json'
    if mode=='before':
        old=git('rev-parse','HEAD').decode().strip();ref='refs/eyeloop/step861/pre-rebase'
        subprocess.run(G+['update-ref',ref,old],cwd=ROOT.parents[1],check=True,stdin=subprocess.DEVNULL)
        bundle=target/'pre_rebase.bundle'
        assert not bundle.exists()
        subprocess.run(G+['bundle','create',str(bundle),ref,'^'+frozen['head_before']],cwd=ROOT.parents[1],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        raw=git('cat-file','commit',old);(target/'original_delivery.commit').write_bytes(raw)
        write(receipt,{'original_freeze':'103f5b78','original_delivery':old,'raw_original_delivery':raw.decode(),
            'original_parent':frozen['head_before'],'preservation_ref':ref,'bundle':digest(bundle.read_bytes()),
            'events':[{'event':'push_rejected_remote_advanced','utc':clock('delivery:checkpoint:lineage:before')}]})
    elif mode=='after':
        record=json.loads(receipt.read_bytes());head=git('rev-parse','HEAD').decode().strip()
        freeze=git('log','--format=%H','-1','--grep=Freeze step861 Fano dual deck character proof and controlled protocol').decode().strip()
        scientific_delivery=git('log','--format=%H','-1','--grep=Record step861 Fano character proof and required control failure after numerical mains').decode().strip()
        for n,expected in frozen['sources'].items():assert digest((ROOT/n).read_bytes())==expected
        for label,sha in [('rebased_delivery',head),('rebased_freeze',freeze)]:
            (target/(label+'.commit')).write_bytes(git('cat-file','commit',sha))
        record.update(rebased_delivery=head,rebased_scientific_delivery=scientific_delivery,rebased_freeze=freeze,frozen_sources_unchanged=True)
        record['events'].append({'event':'ordinary_pull_rebase_completed','utc':clock('delivery:checkpoint:lineage:after')})
        write(receipt,record)
        delivery=json.loads((ROOT/'DELIVERY.json').read_bytes())
        delivery.update(freeze_rebased=True,rebased_freeze_commit=freeze,original_delivery_commit=record['original_delivery'],
            rebased_delivery_commit=head,lineage_receipt='REBASE_LINEAGE.json',last_delivery_utc=record['events'][-1]['utc'])
        write(ROOT/'DELIVERY.json',delivery)
        manifest=json.loads((ROOT/'GENERATED_MANIFEST.json').read_bytes());previous=manifest['bytes'];files=[]
        for p in sorted((ROOT/'generated').rglob('*')):
            if p.is_file():files.append({'path':str(p.relative_to(ROOT)),**digest(p.read_bytes())})
        manifest.update(files=files,file_count=len(files),bytes=sum(f['bytes'] for f in files));write(ROOT/'GENERATED_MANIFEST.json',manifest)
        for name in ('notes/FANO_DUAL_DECK_CHARACTERS_20261101.md','notes/pending/step861_IDEAS_ROWS.md'):
            p=ROOT.parents[1]/name;p.write_text(p.read_text().replace(f'{previous:,}',f"{manifest['bytes']:,}"))
        print(json.dumps({'rebased_freeze':freeze,'rebased_delivery':head,'generated_bytes':manifest['bytes']}))
    else:raise ValueError(mode)
