"""Stage1 per-rule model declarations and synthetic exactness controls."""
from short_rule_crib_common import *
import short_rule_crib_check as independent

def protocol(rule):
 p=R/f'CRIB_MODE923_{rule}.md'
 if p.exists():return p
 descriptions={'T1':'Rank by(gcd(i+1,a+w[a mod6]+1),(i+w[(a+1)mod6])mod n,i).','H2':'Apply1+(a+w[a mod6])mod12 perfect out-riffles to each region.','H3':'Three rounds move markers n−2 by1+(a+w[k])mod3 and n−1 by1+(a+w[k+3])mod4 in the shortened circle, then triple-cut.','B3':'Round-robin matching with fixed0 and the rest rotated by(a+w[a mod6])mod(m−1); omit dummy pair.','L1':'Rank by the four-bit reversal of i XOR((a+w[a mod6]+w[0])mod16).'}
 p.write_text(f'''# Frozen exact {rule} crib mode —923\n\nWritten before any {rule} plant. {descriptions[rule]} All other Marathon53 settings unchanged:83cards; A27/A30; six alphabet symbols; nonzero affine multiplier1..82 and offset0..82; stable keyword-column route; fixed readers floor(83*a/A); delay3; recent-three letter naming. Three disjoint swaps in each region (first14 readers and first13 nonreaders), then +1 frame pull. Full nominal bounds41.261916/42.173935bits; aliases counted, no generic uniqueness assertion.\n\nThe first FOUR emissions precede every action capable of affecting that emission. For each of720 stable column orders and6806 affine labels, transform each observed face to its time-zero site minus time. Reject if any early emission is outside the read bank; at known positions require exact recent-three naming index. Labels without known text may be cached, then exact known-prefix predicates applied. No candidate is lost: the first filter is a necessary condition independent of all keyword action parameters.\n\nFor every survivor enumerate all six-symbol words whose stable sorted columns equal that route, including repeats with index tie-breaks. Physical lazy locations follow every intervening action of previously decoded letters; reject illegal read sites immediately, then crib mismatches. Every surviving complete key and all1027 plaintext letters are emitted. Stable-order count per route is binomial(A+5−number_of_descents,6). The catalogue includes all nominal A^6*6806 keys. No score, readability, probable-word or search-conditioned selection. A120-second cap is unresolved, never zero.\n\n{('H3 tables use exact residues w0..2 modulo3 and w3..5 modulo4, letter modulo12; this is a proven action equivalence, not keyword-domain pruning.'if rule=='H3'else'Action tables cover every alphabet letter and both required keyword inputs; stable-order enumeration retains all six symbols.')}\n\nOPEN_6 guesses body0 first6. OPEN_SHARED_6 is exact filtering of the full OPEN_6 key/decryption superset on bodies0/1/2. A completed superset establishes exact counts for both shapes; a cap propagates to both. Repeated headers carry no extra independent information. All nine body resets/lengths fixed. The4096-entry menu costs12bits and remains the exact921 menu; the64-entry gate costs6bits.\n\nControls:64 random keys/alphabet, byte-identical ciphertext to original Marathon53 encoder and separate physical encoder; full-size true-key decode; exhaustive384-key reduced catalogues/alphabet with separate physical/native counters, plus complete D2/D3/D4 stable-word catalogues. Three faults changed sixth character, shifted opening, other alphabet must exhaust with zero keys. No original-key recovery credit: guessed opening is explicit side information.\n''')
 return p

def run():
 checkpoint('stage1_before');native=Native();ref,reb=marathon();results={}
 for ri,rule in enumerate(RULES):
  checkpoint('stage1_'+rule+'_before');t=time.monotonic();protocol(rule)
  try:
   reserve(240);checks=[]
   for A in[27,30]:
    native.init(A,rule);rng=random.Random(923001000+100*ri+A)
    for i in range(64):
     k=sample(A,923010000+ri*10000+A*100+i);pt=[[rng.randrange(A)for _ in range(n)]for n in L];own=native.expand(k,rule);original=ref.expand(params(k,rule));assert all(own[x]==original[x]for x in own),(rule,A,i,'EXPAND')
     c=encrypt(pt,original);assert encrypt(pt,own)==c and independent.physical(pt,k,rule)==c;assert native.evaluate(c,k,rule)==pt
     if i==0:write(G/f'control_{rule}_{A}.json',dict(key=k,plaintext=pt,ciphertext=c))
    checks.append(dict(A=A,keys=64,byte_identical_ciphertexts=64,characters=64*1027))
   toys=[independent.toy(native,rule,A)for A in[27,30]];faults=[];timings=[]
   for A in[27,30]:
    q=read(G/f'control_{rule}_{A}.json');crib=q['plaintext'][0][:6];true=native.search(q['ciphertext'],A,rule,crib);assert not true['capped']and any(h['key']==q['key']and h['plaintext']==q['plaintext']for h in true['hits']);timings.append(dict(A=A,**{k:v for k,v in true.items()if k not in['hits','A','rule']}))
    altered=crib[:];altered[5]=(altered[5]+1)%A;other=30 if A==27 else 27;txt=''.join(alphabet(A)[x]for x in crib);wrong=[alphabet(other).index(c)if c in alphabet(other)else other for c in txt]
    for name,a,c in[('changed_character',A,altered),('off_by_one',A,q['plaintext'][0][1:7]),('wrong_alphabet',other,wrong)]:
     z=native.search(q['ciphertext'],a,rule,c);assert z['count']==0 and not z['capped'],(name,z['count']);faults.append(dict(name=name,source_A=A,search_A=a,**{k:v for k,v in z.items()if k not in['hits','A','rule']}))
   # All frozen menu entries on synthetic control packets: timing distribution
   # forecasts the complete menu cost; no Eye read or menu subsampling.
   forecasts=[];menu=read(G/'MENU.json')
   for A in[27,30]:
    q=read(G/f'control_{rule}_{A}.json');tt=time.monotonic();zero=0;survive=0
    for e in menu['alphabets'][str(A)]:
     ls,_,_=native.labels(q['ciphertext'],A,rule,known(e['symbols']));zero+=not len(ls);survive+=len(ls)
    seconds=time.monotonic()-tt;true=next(r for r in timings if r['A']==A);perword=(true['seconds']-true['label_seconds'])/max(1,true['tested_words']);words=sum(routewords(A,r)for e in menu['alphabets'][str(A)]for r,_,_ in native.labels(q['ciphertext'],A,rule,known(e['symbols']))[0]);cost=seconds+words*perword
    forecasts.append(dict(A=A,menu_entries=4096,warmup_zero_entries=zero,label_survivors=survive,expected_words=int(words),menu_filter_seconds=seconds,true_OPEN6_seconds=true['seconds'],forecast_eye_plus_decoys_seconds=cost*1.25+2))
   results[rule]=dict(build='PASS',encoder_checks=checks,toys=toys,true_controls=timings,faults=faults,forecasts=forecasts,seconds=time.monotonic()-t)
  except Exception as e:
   results[rule]=dict(build='BUILD_BLOCKED',reason=repr(e),seconds=time.monotonic()-t)
  write(R/'BUILD.json',results);charge('stage1_'+rule,time.monotonic()-t);checkpoint('stage1_'+rule+'_complete',build=results[rule]['build'])
 checkpoint('stage1_complete',rules={k:v['build']for k,v in results.items()})
if __name__=='__main__':run()
