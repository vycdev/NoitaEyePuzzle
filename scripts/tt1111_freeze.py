from tt1111_model import *
def main():
    clock('stage1_freeze_before')
    ms=read(G/'letter_members.json')
    ws=[]
    for pair in itertools.combinations(range(27),2):
        for rs in [(26,),(26,4)]:
            m=member(pair,rs);m['name']='W_'+m['name'];ws.append(m)
    write(G/'word_catalogue.json',ws)
    write(R/'TICKTIER1111.json',dict(before_any_new_plant=True,letter_count=len(ms),letter_members=pin(G/'letter_members.json'),word_count=len(ws),word_members=pin(G/'word_catalogue.json'),word_status='Frozen new1708; execute only if Stage2 price allows, after1054/F/F2/1085screens',source_order=ABC,tiers=['A: exact compressed same-glyph endpoint clock relations, all-occurrence single-glyph paths and adjacent distinctness','B: deleting-only integer tick-count domains, forward/backward paths, exact naming matching and adjacent distinctness to a fixed point'],OPEN_definition='OPEN_RELAXATION: only survives necessary conditions; never certified nonempty exact legal key set',caps=dict(per_call_seconds=30,full_sweep_seconds=2700),power_rule='Per arm: all four fresh member-hidden plants survive the frozen10percent member union and at least3/4strict matched null unions DEAD. UNKNOWN never counts as DEAD or survival. True-member survival audited after output seal. Also report per-member four-null contrasts.',sample_rule='ceil(10percent of admitted members), seed1111201000for L and1111201001for W, uniform without replacement; plant truth members drawn uniformly from sample, hidden from solver',power_seeds=[1111200000+i for i in range(8)],null_seeds=[1111210000+i for i in range(8)],gate_rule='Owner98percent plus proven equivalent residuals, exact reencryption, at least3/4fresh, strict readable-free nulls; no pilot gate credit',source=pin(ROOT/'scripts/tt1111_check.py'),soundness=pin(R/'SOUNDNESS1111.md'),controls='12reduced per arm; all legal naming/tick witnesses retained, slack reported;4inherited full-size;>=4independently proved premise faults incl supplied-key lag60F2;12static mutants;matching edge census'))
    clock('stage1_frozen',letter=len(ms),word=len(ws))
    checkpoint('freeze TICKTIER soundness model and both synthetic arms before plants')
if __name__=='__main__':main()
