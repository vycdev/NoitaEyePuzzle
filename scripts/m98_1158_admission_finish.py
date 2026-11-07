"""Consolidate exact positive witnesses without regrading retained CP caps."""
from m98_1158_models import *
def main():
    clock('stage2_consolidation_start');primary=read(R/'SOURCESAT1158.json');write(R/'PRIMARY_CP_DIAGNOSTICS1158.json',primary)
    rows=[]
    for name in DESIGNS:
        for grammar,stem in [('G_FREE','positive_'),('G_NAT','table_NAT_')]:
            out=read(G/f'outputs/{stem}{name}.json');assert out['verdict']=='WITNESS';w=read(ROOT/out['artifact']['path'])
            assert w['name']==name and w['grammar']==grammar and all(w['checks'].values())
            assert encode(name,w['key'],w['plaintext'])==w['ciphertext']==independent_encode(name,w['key'],w['plaintext'])
            rows.append(dict(id=name,**out))
    write(R/'SOURCESAT1158.json',dict(rows=rows,primary_diagnostics=pin(R/'PRIMARY_CP_DIAGNOSTICS1158.json'),interpretation='All four finite grammar/modelexistence claims have exact witnesses. Earlier jointCPcaps remain UNKNOWNand are not regraded; independent positive front ends establish existence.',grammar='UnchangedSOURCESAT1151G_FREE/G_NAT4source grammar, copy/fork/mask geometry and1054metric contract. Positive constructor failure never rejects a design.'))
    c=read(R/'CONTROLS1158.json');p=read(R/'OPENING_KEY_MASS1158.json');p['verified_opening_graph_maximum_degree']=c['opening_maximum_incident_restrictions'];write(R/'OPENING_KEY_MASS1158.json',p)
    d=read(R/'DEVELOPMENT_DISCLOSURES1158.json');d['corrections'].append(dict(stage='stage2',issue='DirectjointCPwithunknownaffines reaches its frozen cap after a poor source candidate; itsNATcompanion also retains a cap if returned.',resolution='A finite-table positive source constructor solves the unchanged grammar with held legal keys in0.81and0.61seconds. Bothfreegrammarwitnesses also pass. These are additional exact witnesses, not a cap-as-UNSATor a regradedCPreturn.'))
    write(R/'DEVELOPMENT_DISCLOSURES1158.json',d)
    with (ROOT/'notes/MARATHON98_20261107.md').open('a') as f:f.write('\nSource consolidation: allfourdesign/grammarpairs have exact witnesses. The direct jointCPcaps remain preserved separately. PositiveG_NATconstruction takes0.812s(AFFINE17)and0.614s(PROJECTIVE13), with the same frozen window/copy/mask/metric contract. No recovery plants have yet been generated.\n')
    clock('stage2_consolidation_complete',witnesses=4);checkpoint('stage2 consolidate four exact source witnesses retain separate CP caps')
if __name__=='__main__':main()
