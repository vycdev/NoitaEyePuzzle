"""Correct source-boundary classification, preserving every earlier artifact."""
from gp1040_sources import *
from gp1040_plants import pool
import shutil
def main():
    clock('source_quality_correction_start')
    preserve=['PRIORS1040','PRIOR_VERIFICATION1040','RESERVATIONS1040','PLANTS1040','RECOUNT1040','REPLAY_PROTOCOL1040','GRADES1040','STOP_ANATOMY1040','PILOT1040']
    for name in preserve:
        dest=R/(name+'_V1.json')
        if not dest.exists():shutil.copyfile(R/(name+'.json'),dest)
    res=read(R/'RESERVATIONS1040.json');used=set(read(G/'freshness_FINAL.json')['ids'])|set(res['book_ids']);hashes=set(read(G/'freshness_FINAL.json')['hashes'])
    for b in res['books']:
        if b['role']=='prior_heldout':b['role']='invalid_development_heldout_v1'
        if b['A']==30 and b['role']=='natural_plant':b['role']='quality_rejected_plant_v1'
        if b['A']==30 and b['role']=='pilot_reserved':b['role']='natural_plant'
    for a in [27,30]:
        ids=read(ROOT/f'results/skeleton_fields_1026_20261104/generated/CATALOG_A{a}.json')['ids'];random.Random(1040600000+a).shuffle(ids);selected=[]
        for bid in ids:
            if bid in used or bid in [56900,56902,56903,56904]:continue
            clock('before_corrected_heldout_source',A=a,book=bid)
            try:
                b=fetch(bid,a,'prior_heldout');assert not({b['raw']['sha256'],b['normalized_sha256'],b['collapsed_sha256']}&hashes)
                valid=pool([b],a)
                # Heldout evaluation uses full sentence starts exclusively.
                valid=[s for s in valid if s['boundary'][0]in'.!?'and re.match(r'[^A-Za-zÄÖÅäöå]*[A-ZÄÖÅ]',source_tail(b,s['offset']))]
                assert len(valid)>=300,('too few genuine sentence starts',bid,len(valid))
            except(OSError,UnicodeError,AssertionError)as e:
                res.setdefault('correction_source_rejects',[]).append(dict(book=bid,reason=str(e)));continue
            write(G/f'books/sentence_starts_{bid}_v2.json',valid);b['sentence_only_segments']=pin(G/f'books/sentence_starts_{bid}_v2.json');b['sentence_only_count']=len(valid)
            selected.append(b);res['books'].append(b);used.add(bid)
            if len(selected)==2:break
        assert len(selected)==2
    res.update(status='CORRECTED_SOURCE_BOUNDARIES_FROZEN',book_ids=[b['book']for b in res['books']],heldout_ids=[b['book']for b in res['books']if b['role']=='prior_heldout'],plant_ids=[b['book']for b in res['books']if b['role']=='natural_plant'],pilot_ids=[b['book']for b in res['books']if b['role']=='pilot_reserved'],used_ids=[b['book']for b in res['books']if b['role']!='pilot_reserved'])
    write(R/'RESERVATIONS1040.json',res)
    write(R/'SOURCE_QUALITY_CORRECTION1040.json',dict(status='CORRECTED_BEFORE_ANY_GROWTH',utc=dt.datetime.now(dt.timezone.utc).isoformat(),cause='Initial punctuation/paragraph extractor admitted table-of-contents headings and clauses into a requested sentence-start heldout sample. Initial scores are preserved development measurements, not the valid sentence-start gate.',prior_model_laws_unchanged=True,new_parameters_tried=False,corrected_training='Same8trainingbooks/alphabet, same2modeldefinitions and fixed hyperparameters; count only punctuation-marked non-heading/non-abbreviation clause/sentence starts. New count assets in_v2files; v1assets untouched.',corrected_heldout='Entirely fresh2books/alphabet; sentence-only punctuation boundaries, uppercase first letter, abbreviation/heading/frontmatter rejection; no old heldout text used for selection.',new_heldout_ids=res['heldout_ids'],corrected_plant_ids=res['plant_ids'],old_seals=[pin(R/(name+'_V1.json'))for name in preserve],old_plant_answer_paths_preserved=True,model_or_growth_calls_before_fix='4modeltoolcalls;0growthcalls',extractor=pin(ROOT/'scripts/gp1040_plants.py')))
    clock('source_quality_correction_sources_complete')
def source_tail(b,off):
    raw=Path(b['raw']['path']).read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();return raw[lo+off:lo+off+200].lstrip(' \t\r\n\"”’\x27)')
if __name__=='__main__':main()
