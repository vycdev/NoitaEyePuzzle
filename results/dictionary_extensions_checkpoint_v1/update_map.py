"""Record dictionary constraints and a separately calibrated fixed-insertion model."""
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
def ev(path,label):return {'path':path,'label':label}
CERT=ev('results/dictionary_extensions_checkpoint_v1/RESULT.json','Independent saved-certificate derivation and complete comparisons')
REC=ev('results/dictionary_extensions_checkpoint_v1/RECOVERY_REVIEW_RESULT.json','Independent scalar full-witness review')
def node(id,parent,kind,status,title,entry,rule,observed,limits,next,refs,revisit=None):
    n=dict(id=id,parent=parent,kind=kind,status=status,title=title,description=title,entryCondition=entry,rule=rule,observed=observed,limits=limits,next=next,evidence=refs)
    if revisit:n['revisitWhen']=revisit
    return n

def main():
    d=json.loads((OUT/'RESULT.json').read_text(encoding='utf-8'))
    r=json.loads((OUT/'RECOVERY_REVIEW_RESULT.json').read_text(encoding='utf-8'))
    assert d['status']==r['status']=='PASS_SCOPED_REVIEW' and not d['eye_solution'] and not r['eye_solution']
    m=r['final_counts']['MATCH'];unknown=r['final_counts']['UNKNOWN']
    status='calibration' if m==8 else 'inconclusive'
    ledger=ROOT/'data/research-map.json';data=json.loads(ledger.read_text(encoding='utf-8'));by={n['id']:n for n in data['nodes']}
    assert 'fixed-depth-insertion-deck' not in by
    by['dynamic-code-dictionary']['observed'] += ' Saved pair certificates now constrain frozen dictionaries and hidden resets separately.'
    by['arbitrary-transposition']['evidence'].append(ev('results/coordinate_next_design_v2/REPORT.json','Bounded novelty review; no new coordinate test selected'))
    data['nodes'] += [
        node('lzw-frozen-inventory-bound','dynamic-code-dictionary','gate','excluded',
            'A frozen LZW table needs a large initial inventory',
            'A common injective code-label map is used across reset bodies; a greedy encoder appends at every nonterminal output until capacity C, then freezes permanently, with zero or one preceding code.',
            'If a repeated pair first starts at zero-based i after h preceding codes, the first occurrence must already find the table full: m >= C-h-i. All 83 observed labels also require C >= 83. Combine this with the separate index-availability bound.',
            'The earliest first repeated-pair starts are 23 forward and 4 reversed. At the smallest possible capacity C=83, initial inventories must be at least 60/59 forward and 79/78 reversed for h=0/1. Larger capacities strengthen the bound. Smaller inventories contradict this precise frozen-table model.',
            'An initially full dictionary remains possible; this does not eliminate all frozen LZW or compression. A different label mapping, omitted-prefix length, reset or insertion schedule changes the model. Results derive from previously verified certificates, with no fresh Eye input.',
            'A proposed frozen-table decoder must supply its initial entries and capacity; compare the pair and index constraints before fitting content.',
            [CERT,ev('results/lzw_freeze_design_v1/DESIGN.md','Proof and timing convention'),ev('results/lzw_freeze_root_v1/RESULT.json','37,289 independent canonical encoder controls')],
            'The common mapping, capacity policy, initialization or framing changes with a separately testable reason.'),
        node('lzw-hidden-resets','dynamic-code-dictionary','method','open',
            'Can hidden dictionary resets explain the repeated pairs?',
            'The stream may restart a greedy dictionary between visible code labels; each segment otherwise always appends, with no freeze or code relabeling.',
            'Specify where resets occur and how their positions are encoded or derived. A reset boundary may break a visible adjacent pair or separate two occurrences into different segments.',
            'The pair certificates yield exact constraints on reset positions; some schedules survive that relaxation.',
            'A schedule that avoids duplicate pairs does not establish a canonical encoder, key or plaintext. Undeclared resets add freedom and cannot be treated as evidence of a solution.',
            'Apply the interval constraints, then test a concrete reset mechanism and complete dictionary legality.',[CERT]),
        node('lzw-reset-intervals','lzw-hidden-resets','gate','compatible',
            'Every repeated pair must be broken or separated by a reset',
            'Each reset segment must have unique ordered adjacent pairs under the always-growing greedy rule.',
            'For identical pair starts i<j, at least one internal boundary b must satisfy i+1 <= b <= j+1. A boundary b lies between tokens b-1 and b. This includes resets inside either pair.',
            'Both orientations require at least five internal resets across the eight bodies: one each in west2, east3 and east4, and two in west4. Independent dynamic programming agrees with interval minima on all 9,841 ternary words through length 8. The peer separately verifies all 10,922 segmentations of its binary controls.',
            'Five is the exact minimum only for the repeated-pair relaxation. Other dictionary constraints may require more or reject every schedule. The peer saved its result before a summary-print error; independent comparison verifies the saved arithmetic.',
            'A periodic-reset proposal must also pass the shared period and phase gate below.',[CERT,ev('results/lzw_reset_design_v2/DESIGN.md','Boundary proof and preserved failed print')]),
        node('lzw-periodic-reset-limit','lzw-reset-intervals','test','excluded',
            'Long fixed reset periods cannot satisfy the pair constraints',
            'Resets occur every P visible codes, with either one common phase or an independently chosen phase for each body.',
            'Every body interval must contain a boundary congruent to its declared phase modulo P. Enumerate all phases for P=1..136; larger periods allow at most one boundary in west4, which needs two.',
            'Independent calculations agree on all 18,632 direction-period-phase settings. A common phase permits only periods 1..47; independent body phases permit only 1..68. Thus P>=48 is excluded for a common phase, and P>=69 for separate phases. Surviving common-phase schedules need at least 16 total resets forward or 21 reversed; independent phases need at least 9.',
            'Shorter periods merely pass the pair condition. These are not recovered reset positions or decoded text. Irregular schedules remain a separate hypothesis.',
            'Keep the excluded period ranges closed. A shorter or irregular schedule needs a concrete encoding rule and full phrase/index checks.',[CERT],
            'The reset schedule ceases to be periodic, or the one-code-per-label, greedy-growth or phase-sharing premise changes.'),
        node('fixed-depth-insertion-deck','stateful','method','open',
            'Emit a selected card, then move it to one fixed depth',
            'A plaintext character selects one fixed deck position; the selected card is emitted and reinserted at a fixed depth without rotation.',
            'Use a permutation of 83 cards, an injective plaintext-to-position key, a fixed insertion depth and an explicit body-reset policy. Remove the emitted card from its position and insert it at that depth, shifting intervening cards.',
            'A primary public implementation defines this operation. A separate mathematical reduction and key-recovery prototype are now calibrated below. No Eye compatibility test or recovered plaintext is claimed.',
            'The external authors report simulation compatibility, not a solution. Their inspected links are branch-relative, with no pinned commit. The operation is explicit here and distinct from the rotate/swap branches.',
            'Use the exact rank reduction and complete-key controls before designing a candidate-text or unknown-text search.',
            [ev('results/external_breadth_review_v1/REPORT.json','Primary-source mechanism review and caveats'),ev('results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md','Exact locally specified operation and proof')]),
        node('fixed-insertion-side-bits','fixed-depth-insertion-deck','gate','calibration',
            'Repeated outputs reduce to 82 routed side bits',
            'Begin after the first output; the last emitted card occupies the insertion position. Unknown initial order is split into left and right sides.',
            'Give each nonpivot card one initial side bit, and exchange bit owners between the emitted card and old pivot. For a repeated card, its rank depends only on its side and the more recently emitted cards sharing that side. The rank is affine-linear in the 82 bits; equal known plaintext characters give homogeneous equations in their centered signs.',
            'Literal full-permutation controls verify 92,732 repeated ranks across 28,950 exhaustive small traces and 300 random traces, including83-card decks. Independent controls verify the affine identity on 22 repeated outputs. This removes initial within-side order from the repeated-output equations.',
            'First-occurrence ranks still need an initial-order witness. The rank reduction alone supplies neither an unknown plaintext nor a valid complete key.',
            'Solve the bit equations for a supplied plaintext candidate, reconstruct the first-occurrence order, and verify complete reencryption.',
            [ev('results/fixed_insertion_root_v1/RESULT.json','Independent full-permutation checks'),ev('results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md','Affine identity and safe modular rank triage')]),
        node('fixed-insertion-known-plaintext-recovery','fixed-insertion-side-bits','gate',status,
            f'Complete known-plaintext witnesses: {m} of 8 generated controls',
            'All bodies share one initial deck, rank key and first output; the complete candidate plaintext is supplied to the solver.',
            'Solve equal-character equations over a fixed prime, enumerate bounded sign candidates, complete missing character ranks through shared first-occurrence slot bindings, and require a full injective key and literal reencryption witness. Caps remain UNKNOWN.',
            f'The latest fixed eight-case trial returns {m} MATCH and {unknown} UNKNOWN. Independent scalar decoding verifies every returned full witness across the preserved trials. The menu includes 7- and 11-card controls, two 83-card cases with the 914-event body-length profile, and two longer83-card controls. Earlier attempts and capped completions are retained.',
            'Known plaintext is supplied; unknown text has not been recovered. These implementation repairs reuse the same generated targets, so they are not blind validation. All recovery plants use central insertion depth. Unobserved initial-order details need not be uniquely identified. No actual Eye run.',
            'Verify a complete candidate-text rejection path and broaden the constructed recovery cases before applying a frozen, genuinely discriminating Eye test.',[REC],
            'A new protocol addresses missing observability, candidate-text selection or the recorded cap with an independently verified complete witness.')
    ]
    by_new={n['id']:n for n in data['nodes']};by_new['fixed-depth-insertion-deck']['focus']=True
    summary=f'A distinct fixed-depth insertion deck now has an exact 82-bit repeated-rank reduction and complete known-plaintext witnesses in {m}/8 generated controls; first-occurrence binding and full scalar replay are checked. No Eye input or unknown text recovered. Saved LZW certificates separately require large frozen initial dictionaries and at least five hidden resets; fixed reset periods are sharply bounded. The coordinate review selected no new test.'
    data['history'].insert(0,{'date':'2026-10-07','summary':summary})
    ledger.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    p=ROOT/'README.md';text=p.read_text(encoding='utf-8');marker='The latest [dictionary and anchored-search checkpoint]'
    assert marker in text
    text=text.replace(marker,f'''The latest [dictionary extensions and insertion-deck checkpoint](results/dictionary_extensions_checkpoint_v1/RESULT.json)
adds a distinct fixed-depth insertion mechanism. Its repeated-output ranks reduce
to 82 routed side bits, with 92,732 literal rank checks and an independent affine
proof. The [known-plaintext prototype](results/dictionary_extensions_checkpoint_v1/RECOVERY_REVIEW_RESULT.json)
returns complete witnesses for {m} of 8 fixed generated targets; every returned
witness is independently decoded in full. Known plaintext is supplied. This is
not an Eye decoding, and no new Eye input was accessed.

Separately, previously saved LZW pair certificates require frozen-table initial
inventories of at least 60/59 forward or 79/78 reversed under the stated framing.
Hidden resets must satisfy exact interval constraints. At least five internal
resets are necessary across the eight bodies; a fixed period cannot exceed 47
with a common phase or 68 with separate phases. Passing these conditions is not
a complete compression model. **The Eye messages remain unsolved.**

The preceding [dictionary and anchored-search checkpoint]''',1)
    p.write_text(text,encoding='utf-8',newline='\n')
    print(json.dumps({'status':'UPDATED','added_nodes':7,'nodes':len(data['nodes']),'recovery_matches':m}))

if __name__=='__main__':main()
