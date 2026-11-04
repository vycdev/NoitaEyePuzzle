"""Update the existing free-naming research node and preserve folded lane scopes."""
import sys
sys.dont_write_bytecode=True
from tq1011_common import *

def main():
    p=ROOT/'data/research-map.json';data=read(p)
    node=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib')
    marker='Step1011: frozen leading-letter certificates'
    if marker not in node['observed']:
        node['description']+=' Step1011 predeclares the owner\'s 98% rule with a constructive leading-letter certificate, followed by fresh gates and frozen tolerant Eye menus.'
        node['observed']+=' '+marker+' pass 6 selected alternatives, 112 historical witnesses, 78 constructed variants and 3/3 fault rejections; quotient not adopted. Fresh A27/A30 ladders select 3/4 and 4/4 exact texts plus 1/4 and 0/4 certified equivalents; enumeration caps 1/4 and 0/4; all 12 negatives empty; both tested L*(1) rungs pass at188. Each owner gate passes4/4 (3 exact+1 equivalent), all248 negatives empty with0keys/caps. Eye A27:400null+1000real+1000D1+100D2 all empty;0keys/caps. Eye A30:400null+1047real empty;0keys/caps;953real+200decoys untested at its frozen arm cutoff. Recount4473native calls,146physical witnesses,149942characters; no readable Eye text. Folded1009 reports completed A27 Finnish and Kanteletar continuations empty, no same-passage word-start tuple in either pinned source, and an unsubmitted original R1/A27 remainder. Folded1010 reports90tree-cell agreements,20identical historical witnesses,200wrong entries empty,1500Eye replays and6000null calls empty; two positive censuses remain unresolved and no fresh gate credit. Folded1012 reports32/32exact synthetic power plants and1600negative empties; its owner gates/Eye calls remain0 because that task lacked permitted reservation provenance.'
        node['rule']+=' Step1011 freezes >=98% selected plaintext plus constructive ciphertext-equivalence certification, exact nine-body re-encryption and all negative calls exhaustive EMPTY; valid complete positive witnesses within60s can pass without exhaustive naming enumeration. Gate/Eye protocols are pushed before plants; each admitted Eye arm has30machine minutes including four matched parent-null controls.'
        node['limits']+=' Step1011 does not regrade1008. Its first-letter construction certifies9/1027differences at99.12366%; other equivalences remain uncertified. A30untested ranks carry no emptiness claim and its decoy rate is unmeasured. The closing source audit distinguishes a later lane\'s inherited inventory references from actual book use, preserving raw flags and exact provenance; solver/inputs/grades stay unchanged. Folded handoff results retain their own historical rules and supply no broader family exclusion or readable Eye text.'
        node['next']='Build table-driven bitset propagation for the free-class interval bound, proving complete answer-set equivalence on reduced synthetic cases.'
    node['limits']=node['limits'].replace('No family exclusion, readable Eye text or new recovery-gate credit.',
        'No family exclusion or readable Eye text is claimed; step1011 supplies owner-gate credit only for its frozen method.')
    node['revisitWhen']='A changed method first passes fresh frozen synthetic controls and the owner gate. Further actual-input work requires separate owner/orchestrator direction that binds exact unsubmitted ranks and budgets; a larger cap alone earns no new Eye run.'
    evidence=[('Step1011 certified 98-percent gates and bounded Eye runs','notes/TOLERANT_GATE98_20261104.md'),
              ('Step1011 certificate controls','results/tolerant_gate98_1011_20261104/CERTIFICATE_CONTROLS1011.json'),
              ('Step1011 fresh owner gates','results/tolerant_gate98_1011_20261104/GATE_RESULT1011.json'),
              ('Step1011 frozen Eye dispositions','results/tolerant_gate98_1011_20261104/EYE_RESULT1011.json'),
              ('Step1011 separate recount','results/tolerant_gate98_1011_20261104/RECOUNT1011.json'),
              ('Step1011 source-inventory reflection provenance','results/tolerant_gate98_1011_20261104/METADATA_REFLECTION_RULE1011.json'),
              ('Folded1009 Finnish word starts and empty continuations','notes/FINNISH_WORDSTART_CRIBS_20261104.md'),
              ('Folded1010 independent natural-pipeline audit','notes/NATURAL_PIPELINE_REDTEAM_20261104.md'),
              ('Folded1012 Marathon74form and power scope','notes/MARATHON74_FORM_SKELETON_20261104.md')]
    have={e['path'] for e in node['evidence']}
    node['evidence'] += [dict(label=label,path=path) for label,path in evidence if path not in have]
    assert node['status']=='inconclusive'
    data['updated']='2026-11-04'
    write(p,data)
    print(canon(dict(updated_node=node['id'],added_or_existing_evidence=len(evidence),status=node['status'])))

if __name__=='__main__':main()
