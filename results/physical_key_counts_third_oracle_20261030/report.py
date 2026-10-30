import json,pathlib,sys
p=pathlib.Path(sys.argv[1]);h=json.loads(pathlib.Path(sys.argv[2]).read_text());d=json.loads(p.read_text());
s=['# Third physical-key counter and frame census','', 'Synthetic finite supports only. The enumerator is independent; historical fixture generation and published headlines were shared. No outcome blindness is claimed.','', 'C0: physically decodable; CE: C0 plus decoded passage equalities; CEI: CE plus observed partial injection. A zero CEI can coexist with a positive CE.', '', 'Historical fixtures:']
for x in h:s.append(f"- {x['reader']} {x['kind']}: C0/CE/CEI = {x['counts'][1]}/{x['counts'][2]}/{x['counts'][3]}, {x['verdict']}.")
s += ['', 'Fresh fixtures: each pair is plant then fixed observation corruption. K is the full physical support; factor is (N)_A; orbit is the checked coordinate class. All rows are complete.', '', '| id | K | C0 | CE | CEI | observed isomorph | orbit | frame factor |', '|---|---:|---:|---:|---:|---:|---:|---:|']
for r in d['rows']:
 c=r['counts'];s.append(f"| {r['id']} | {c['K']} | {c['C0']} | {c['CE']} | {c['CEI']} | {c['isomorph']} | {r['orbit']} | {c['frame_factor']} |")
s += ['', 'N5/A3: EMPTY SUPPORT because three readers and their three distinct successors cannot be disjoint among five sites.', '', 'For TC all N! coordinate transforms are legal equivalences. For LF4 the first nonreader must map to the first nonreader of the transformed frame, giving N!/(N-A). Each generating key was transformed explicitly; all transformed keys were distinct and legal and reproduced ciphertext and plaintext. Divisibility was checked on each count. Any residual quotient multiplicity can include other physical equivalences and is not identified as a language-information estimate.', '']
print('\n'.join(s))
