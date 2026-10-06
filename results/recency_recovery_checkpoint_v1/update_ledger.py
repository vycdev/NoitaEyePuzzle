"""Record failed exact recovery and stop an insensitive proposed Eye screen."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
path=ROOT/'data/research-map.json'
data=json.loads(path.read_text(encoding='utf-8-sig'))
nodes={n['id']:n for n in data['nodes']}
assert 'recency-greedy-full-text-recovery' not in nodes
evaluation=json.loads((ROOT/'results/recency_language_trial_v1/EVALUATION_RESULT.json').read_bytes())
audit=json.loads((ROOT/'results/recency_recovery_audit_v1/AUDIT_RESULT.json').read_bytes())
assert not evaluation['constrained_complete_recovery'] and not evaluation['baseline_complete_recovery']
assert audit['all_maps_physically_legal'] and audit['all_objectives_match']

def ev(path,label):return {'path':path,'label':label}

data['history'].insert(0,{'date':'2026-10-06','summary':
    'Six fixed constrained searches produce legal maps but fail complete natural-text recovery: selected English/Finnish results recover131/914 and191/914 characters. An established solver with a larger fixed budget reaches912/914 and913/914; both wrong keys remain physically legal and score above the true keys. The new exact-recovery gate fails, exposing both search and objective weaknesses. A proposed body-offset rotor screen is stopped after weak synthetic discrimination. No new Eye-input screen or Eye plaintext.'})
split=nodes['recency-discoverable-split']
split['focus']=False
split['next']='The split generator passes physical controls, but greedy split/merge text recovery fails in the child test. Improve exploration and the text objective together; do not repeat the same legal-only greedy search with more seeds.'
split['related'].append({'id':'recency-greedy-full-text-recovery','label':'Full-size recovery exposed the remaining search failure'})
fixture=nodes['recency-natural-recovery-fixture']
fixture['title']='Fixed natural-text fixtures expose recovery errors'
fixture['description']='Full-size English and Finnish controls distinguish legal maps, approximate reading and exact key recovery.'
fixture['observed']='Both fixed914-character targets expose all83labels and replay under their saved keys. Six constrained unknown-key runs now produce legal maps but fail exact text recovery. An established unconstrained baseline recovers all but2 English and1 Finnish characters; its selected wrong maps are physically legal and outscore the true keys. The child recovery and objective gates retain all outcomes.'
fixture['limits']='Constructed controls only, with all8cipher bodies fitted and no ciphertext holdout. Original public metadata reveals the source offsets and pools; solver processes received only sanitized ciphertext and train-only weights. The original encoder builder was not STARTED-pinned, and parser repairs are disclosed. Near-complete reading is not the frozen exact-recovery criterion.'
fixture['next']='Use the recorded errors to define an improved objective and search rule, then freeze a fresh control before judging recovery. Keep all old outcomes; do not choose different seeds or lower the exact threshold after seeing the answer.'
nodes['recency-depth-one']['next']='Retain the at-most24used-class bound and five forced triples. Current greedy legal-partition search and quadgram objective fail full recovery on constructed controls; follow those gates before another Eye language run.'
nodes['recency-single-label-move-trap']['next']='Coordinated splits escape this small trap, but the full-size greedy split/merge search still fails. Improving move reachability alone is insufficient; follow the recovery and text-objective gates.'
data['nodes'].extend([
 {'id':'recency-greedy-full-text-recovery','parent':'recency-natural-recovery-fixture','kind':'test','status':'inconclusive',
  'title':'Greedy legal split/merge search fails complete recovery',
  'description':'An executed full-size calibration tests the decoder, rather than only the existence of legal splits.',
  'entryCondition':'The proposed decoder starts from a legal two-pool split and accepts only score-improving legal splits, merges and whole-class letter swaps.',
  'rule':'Freeze three seeds per target,50000proposals and500000global DPLL nodes per seed. Fit all8bodies with train-only log(quadcount+1) times normalized entropy. Select the highest objective before comparing every914character and83observed key entries with truth.',
  'observed':'All6runs finish, satisfy physical recency and match independent score recomputation. The selected English result recovers131/914characters and10/83key entries; Finnish191/914and14/83. Neither recovers an entire body. Both remain far below the available true-key objective. Native functions pass9252assignment and3660DPLL controls; the corrected independent physical oracle passes29484cases.',
  'limits':'This is a failed solver calibration, not an exclusion of recency, homophones or a language. Greedy improvements can get trapped even when legal moves connect states. All8constructed bodies are fitted. Diagnostic cap-counter caveats are preserved; no trial violates its budget. No Eye input is used.',
  'next':'Replace the greedy exploration strategy and test a stronger text objective on a freshly frozen control. The near-complete baseline can motivate initialization choices, but its own selected errors show objective changes are also required.',
  'revisitWhen':'A concrete change to exploration, initialization or objective is fixed before evaluation on a fresh complete control; extra seeds alone do not justify repeating this failed menu.',
  'evidence':[ev('results/recency_language_trial_v1/RUN_STARTED.json','Frozen search budget and selection'),
              ev('results/recency_language_trial_v1/SELECTION.json','Candidates selected before known answers'),
              ev('results/recency_language_trial_v1/EVALUATION_RESULT.json','All recovery outcomes and true-key scores'),
              ev('results/recency_recovery_audit_v1/AUDIT_RESULT.json','Independent legality, objective and cap audit')],
  'related':[{'id':'recency-quadgram-objective-failure','label':'The same score can prefer a wrong legal key'}]},
 {'id':'recency-quadgram-objective-failure','parent':'recency-natural-recovery-fixture','kind':'gate','status':'calibration',
  'title':'The current text score can prefer a wrong legal key',
  'description':'Near-complete baseline recovery supplies explicit counterexamples to exact selection by this objective alone.',
  'entryCondition':'A decoder chooses its final plaintext solely by quadgram weight sum multiplied by normalized character entropy, even after enforcing recency.',
  'rule':'The selected candidate must recover the complete target, and an incorrect physically legal map scoring above the true key demonstrates an objective-selection failure on that control.',
  'observed':'The unchanged baseline runs12restarts of200000proposals per language. It recovers912/914English characters and913/914Finnish characters, with82/83key entries correct in each. Both selected maps satisfy every physical recency rule. Their scores exceed the true keys by0.9838507169 and0.6448259924, respectively; the exact-recovery gate therefore fails.',
  'limits':'The larger baseline budget is a capability reference, not an equal-cost performance comparison. These two constructed errors establish a limitation of this objective, not that quadgrams are useless or that an Eye language has been identified. The two targets are now known evaluation data.',
  'next':'Specify additional language context or a principled candidate-uncertainty rule, freeze it, and test complete recovery on fresh controls. More optimization of the unchanged objective cannot make these true keys outrank the already found wrong maps.',
  'evidence':[ev('results/recency_language_trial_v1/BASELINE_STARTED.json','Separate baseline protocol frozen before truth'),
              ev('results/recency_language_trial_v1/EVALUATION_RESULT.json','Legal wrong maps and exact score comparisons'),
              ev('results/recency_language_trial_v1/EVALUATION_STARTED.json','Post-selection evaluation inputs and limits')], 'focus':True},
 {'id':'clocked-body-offset-pair-gate','parent':'arithmetic','kind':'gate','status':'deferred',
  'title':'Unknown body offsets: the proposed pair test is too weak',
  'description':'Allowing a different starting phase for each body changes the rotor model and requires a new discriminating test.',
  'entryCondition':'The83-cycle wheel and codebook are shared, but each body has its own arbitrary initial clock offset.',
  'rule':'For a fixed body pair, minimize the selected-label translated-support bound over all83relative offsets. To justify an Eye-data run at K<=30, first demonstrate useful discrimination with fixed synthetic controls.',
  'observed':'The necessary pair bound has small-modulus oracle controls. On8fixed uniform-label surrogates with matching body lengths, its four-label d=0 scores are12..17. Minimizing over offsets can only lower them, so all8fail to discriminate at30. Root repeats these values and supplies20valid bijective-encoder positives. No actual-input screen is run.',
  'limits':'This stops the proposed pair-only top4test, not the arbitrary-offset rotor family. Eight synthetic surrogates are not a probability estimate or an actual-data result. The earlier37symbol common-reset bound does not transfer to this model. A producer truncated digest and noninjective planted-support example are corrected in the root review.',
  'next':'Derive a compact constraint coupling more bodies or additional structure, then calibrate discrimination before using Eye input. Do not run the current insensitive menu or a direct83^7offset grid.',
  'revisitWhen':'A stronger bounded cross-body constraint or an independently justified reset restriction passes physical controls and demonstrates useful discrimination.',
  'evidence':[ev('results/rotor_offset_bound_v1/REPORT.md','Pair-bound derivation and proposed finite menu'),
              ev('results/recency_recovery_checkpoint_v1/OFFSET_REVIEW_RESULT.json','Independent sensitivity replay and physical positives')],
  'related':[{'id':'clocked-83-cycle-small-codebook','label':'The completed exclusion assumes common reset'}]}
])
def space_numbers(value):
    return re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',value)

for node in data['nodes']:
    if node['id'] in ('recency-greedy-full-text-recovery','recency-quadgram-objective-failure',
                      'clocked-body-offset-pair-gate','recency-natural-recovery-fixture','recency-depth-one'):
        for field in ('title','description','entryCondition','rule','observed','limits','next','revisitWhen'):
            if field in node:node[field]=space_numbers(node[field])
data['history'][0]['summary']=space_numbers(data['history'][0]['summary'])
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'nodes':len(data['nodes']),'exclusions':sum(n['status']=='excluded' for n in data['nodes'])}))
