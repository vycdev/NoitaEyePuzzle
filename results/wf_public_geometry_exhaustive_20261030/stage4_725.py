"""Write a later-run protocol only after the gate and its validation pass."""
from common725 import *
import itertools
assert read(D/'SUMMARY.json')['verdict']=='GATE_PASS'
assert read(D/'VALIDATION.json')['status']=='PASS'
clock('stage4_before')
rows=[];valid=[]
# Public mathematical domain, never read from a target packet.
domain=range(83)
for order in itertools.permutations(range(3)):
    for pi in itertools.permutations(range(5)):
        values=[]
        for v in domain:
            digits=(v//25,(v//5)%5,v%5)
            values.append(25*pi[digits[order[0]]]+5*pi[digits[order[1]]]+pi[digits[order[2]]])
        legal=max(values)<=82
        alpha=(values[1]-values[0])%83;beta=values[0]%83
        affine=legal and alpha!=0 and all(y==(alpha*x+beta)%83 for x,y in enumerate(values))
        row={'name':'order_'+''.join(map(str,order))+'_digits_'+''.join(map(str,pi)),'digit_order':list(order),'global_digit_relabelling':list(pi),'legal_on_entire_public_alphabet':legal,'minimum':min(values),'maximum':max(values),'affine_equivalent':affine}
        if affine:row['affine']={'u':alpha,'v':beta}
        if legal:row['permutation']=values;valid.append(row)
        rows.append(row)
save(D/'DIGIT_CONVENTIONS.json',{'provenance':'enumeration of public canonical labels0..82 as width3 base5 numbers, independent of Eye data','count':len(rows),'legal':len(valid),'rows':rows})
primary='order_012_digits_01234'
assert len(valid)==1 and valid[0]['name']==primary
p=read(D/'PROTOCOL.json')
save(D/'FROZEN_EYE_PROTOCOL.json',{
 'status':'written only; no target read or run; later owner/orchestrator task required',
 'authorized_by_gate':sha(D/'SUMMARY.json'),'gate_protocol_sha256':sha(D/'PROTOCOL.json'),'validation_sha256':sha(D/'VALIDATION.json'),
 'scope':'one later run of exactly the40-cell public catalogue with common resets and affine initial decks',
 'standard_repository_loader':{'file':'data/derived/messages.json','loader':'JSON.parse(fs.readFileSync(file,utf8))','array':'raw.messages[name].values.slice(1)','JSON_pointer_pattern':'/messages/{name}/values','names':['east1','west1','east2','west2','east3','west3','east4','west4','east5'],'body_lengths':LENGTHS,'c0':'opaque metadata excluded; c1 index0 is the first encoded character'},
 'primary_reading':{'name':primary,'rule':'published canonical base5 trigram value25*d0+5*d1+d2, represented by repository canonical face labels0..82; width3 leading zeros retained','digit_order':[0,1,2],'digit_relabelling':[0,1,2,3,4]},
 'named_alternates':[],
 'convention_audit':{'candidate_count':720,'digit_orders':6,'global_digit_relabellings':120,'legal_count':1,'table':'DIGIT_CONVENTIONS.json','table_sha256':sha(D/'DIGIT_CONVENTIONS.json'),'public_domain_rule':'A convention must map every public canonical label0..82 into0..82, without observing target support. The exhaustive720 audit leaves only the primary identity convention. No observed-label filtering, rank remapping or offset normalization is part of this menu.','scope_limitation':'This audits recodings of the repository canonical83-label alphabet. It does not infer or fit a new raw-glyph transcription rule.'},
 'affine_label_equivalence':'For any valid F(c)=u*c+v mod83, relabelling is absorbed by alpha_prime=u*alpha mod83 and beta_prime=u*beta+v mod83. Equivalent conventions share one exhaustive run; recovered keys transform by the inverse face map. The sole admitted convention here is identity.',
 'catalogue':IDS,'legal_alphabets':[1,41],'canonical_A':p['canonical_A'],'reader_indices':'anonymous symbols naming public readers, not automatically letters',
 'settings':{'solver_source':'solver725.cpp','solver_sha256':sha(D/'solver725.cpp'),'binary_sha256':sha(G/'solver725'),'geometry_sha256':sha(G/'geometry.json'),'budget_seconds':p['case_seconds'],'worker_threads':1,'priority':'attempt below-normal priority; record sandbox rejection without changing system settings','fault_mode':'none','case_budget':'300seconds for the whole catalogue under the sole admitted reading; same frozen setting as planted gate'},
 'output':{'complete_cell_zero_keys':'NO_KEY, geometry, visited-node count, selector branches if available, elapsed time, complete=true','complete_cell_with_keys':'KEYS, all returned cubes: geometry, alpha,beta,A, fixed selector bits and independent free bits, decoded index bodies, independent legal-key exact physical re-encryption certificate for every body','capped_cell':'UNKNOWN_BUDGET with visited nodes and time; never NO_KEY','remaining_cells_after_global_cap':'NOT_RUN','readability':'report index text first. Monoalphabetic reading may still be needed because indices name readers, not language letters. No fitted language scorer, crib or plaintext selection enters this run.'},
 'negative_scope':'A completed NO_KEY result excludes only this40-cell catalogue with common resets, affine decks, the admitted reading and the fixed legal selector rules. It excludes no arbitrary-deck, wider-dial, non-reset or other cipher family.',
 'prohibitions':'Do not access private fixtures, historical answers or running-step outputs; do not change or tune the frozen solver on the Eye packet. Do not run any target access during step725.'})
clock('stage4_checkpoint')
