"""Source freshness, exact968CL table agreement, naming aliases, all before Eye."""
from m67_974_common import *
import m67_974_models as M
from m67_974_setup import prior,SOURCE_PATHS
import ast

def run():
 clock('pre_gate_audit_before');exc,hs,receipts=prior();src=read(R/'SOURCES.json');out=[]
 for bid in src['pilot']+src['gate']+src['word_list_books']:
  assert bid not in exc;raw=(G/'books'/f'pg{bid}.txt').read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=raw[a.end():z.start()].lower();variants={}
  for name,text in [('exact_A27',''.join(c for c in body if c in ABC)),('collapsed_A27',' '.join(re.sub('[^a-z]+',' ',body).split())),('letters_only',''.join(c for c in body if c in ABC[:-1])),('exact_A30',''.join(c for c in body if c in ABC+'äöå'))]:variants[name]=hashlib.sha256(text.encode()).hexdigest();assert variants[name]not in hs,('SOURCE_HASH_ALREADY_USED',bid,name)
  out.append(dict(book=bid,no_prior_id=True,normalized_hashes=variants,no_prior_hash=True))
 note_evidence={}
 for p in ['notes/IDEAS.md','data/research-map.json']:
  s=(ROOT/p).read_text();matches=[dict(book=bid,matches=len(re.findall(r'(?<!\d)'+str(bid)+r'(?!\d)',s)))for bid in src['word_list_books']];assert all(r['matches']==0 for r in matches);note_evidence[p]=dict(sha256=sha(ROOT/p),word_book_id_matches=matches)
 # Exact function copied from read-only source, without importing any old
 # module or touching any earlier generated directories.
 old=(ROOT/'scripts/m66_968_models.py').read_text();tree=ast.parse(old);f=next(f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name=='rankperm');namespace={};exec(ast.get_source_segment(old,f),namespace);reference=namespace['rankperm'];compared=0
 for n in [27,56]:
  for a in range(27):
   for w in range(27):assert M.rankperm(n,a,w)==reference('CL',n,a,w);compared+=n
 aliases=[]
 for m in M.IDS:
  decks=[M.naming(m,w)for w in M.words()];counts=collections.Counter(tuple(d)for d in decks);assert all(sorted(d)==list(range(83))for d in decks);aliases.append(dict(machine=m,nominal_words=len(decks),distinct_namings=len(counts),max_naming_aliases=max(counts.values()),nominal_key_bits=math.log2(len(decks)*27**4),distinct_naming_action_domain_upper_bits=math.log2(len(counts)*27**4)))
 write(R/'PRE_GATE_AUDIT.json',dict(label='PASS',sources=out,historical_receipts=receipts,word_books_never_in_published_ledger=note_evidence,reference_rankperm_cells=compared,exact968_CL=True,naming_aliases=aliases,alias_note='Nominal word-count domain fully paid and censused. CT/DG depend on keyword order patterns, RS on finalsymbol/length because secondary sort key is total; earlier RS passes are overwritten. No extra entropy or naming support is claimed. Alias keys cannot inflate recovered-text counts.',source973='Read-onlylane1PILOT_FREEZE says exactstep972plants, no new secret source. Copied metadata only; no973engine/job/control rerun.',preflight_corrections='No python on shellPATH: explicitvenvpythonused. InitialFI793xxmetadatawereotherlanguages;79219chosenbeforeplants. Word source25007has982eligiblewords; frozenlistusesup to2048perlanguage. Engine source drafted duringmetadatafetch, but proposalcommit precedes allcompilation,controlsandplants.'))
 clock('pre_gate_audit_checkpoint',reference_cells=compared,aliases=aliases)
if __name__=='__main__':stage('pre_gate_audit',run)
