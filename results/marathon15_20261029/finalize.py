from common import *
import delivery
from run import verify
def main():
    verify();clock('Stage6 before compact report and lane1 pending handoff')
    p=read('protocol.json');pilot=read('PILOT.json');screen=read('SCREEN.json');v=read('VALIDATION.json')
    assert v['status']=='PASS'
    report=delivery.report(pilot,screen,v,p,read('PRECHECK.json'),read('POWER.json'))
    (ROOT/'notes/MARATHON15_20261029.md').write_text(report)
    cat=read('CATALOG.json');lines=[
      '# Step199 Marathon15 Tier1 handoff','',
      f'Marathon15 considered20 ideas ({cat["new_count"]} scoped new) from five personas and built DW, SR and PC as fixed letter-action mechanisms on unchanged TC+BE(3) synthetic sources. The binding32-pair pilot selected '+(', '.join(pilot['selected']) or 'no mechanism')+'; final exploratory verdict '+screen['reading']+', with no readable Eye text, Eye input or recovery-gate credit.','',
      '| Date / tier / ID | Hypothesis and expected observation | Test | Result | Limits |','| --- | --- | --- | --- | --- |']
    for a in cat['ideas']:
        ident=a['id'];z=pilot.get('cells',{}).get(ident)
        if z:
            t=pilot['paired_tests'][ident];h='/'.join(str(x['hits'][0]) for x in z['card']['structure'].values());out=f'Pilot32 meanLmaxshift{t["mean_difference"]:.6g},Holm3p{t["Holm_p"]:.6g},structure{h};'+('SCREEN128 '+screen['cells'][ident]['reading'] if ident in pilot['selected'] else 'STOP')
            test='32paired originals/key-shuffles versus freshsame-source/base-keyTB3;screen128 onlyifpass'
        else:out='UNCLEAR / UNTESTED;0packets,0negativecoverage';test='NOT RUN'
        lines.append(f'| 2026-10-29 / Tier1 / IM15-{ident} | {a["title"]}: '+a['paragraph'].replace('|','/')+f' | {test} | {out} | '+a['overlap'].replace('|','/')+' |')
    lines+=['',f'Validation PASS: {v["packets"]} fresh packets/{v["roundtrip_characters"]} characters; {v["independent_packets"]} independent physical/scalar checks, {v["independent_run_checks"]} run checks, {v["full_seed_replays"]} full seed replays; zero doubles. Report: [MARATHON15_20261029.md](../MARATHON15_20261029.md); compact receipts: results/marathon15_20261029/.','',
      'NEXT: '+screen['next']]
    (ROOT/'notes/pending/step199_IDEAS_ROWS.md').write_text('\n'.join(lines)+'\n')
    manifest=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See REPRODUCE.md; fresh cohorts selected solely by frozen199 allocation and binding pilot. Do not overwrite historical receipts.'))
    save('CHECKS.json',dict(status='PASS',protocol_and_all_pins_unchanged=True,no_unpinned_reads=True,reading=screen['reading'],no_confirmation=True,shared_paths_untouched=True))
    clock('Stage6 report/handoff/manifest checkpoint')
if __name__=='__main__':main()
