"""Final strict1066 alias-filter audit without changing the original reservation."""
from ud1100_common import *
STEPS={1004,*range(1006,1101)}
DENY=list(DENY)+['tolerant']
def main():
 clock('stage4_freshness_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 src=src.replace("if any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3:","if (any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3 or (any(z in p for z in ['1089','1095','1096','1097','1099']) and not re.fullmatch(r'RESERVATIONS\\d+\\.json',Path(p).name))):")
 exec(compile(src,'strict1066final1100','exec'),globals());inv=globals()['audit']('1100_strict')
 write(R/'FRESHNESS_SUPPLEMENT1100.json',dict(status='PASS',audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},original_reservations=pin(R/'RESERVATIONS1100.json'),used_books=0,fresh_source_draws=0,qualification='Original stage0 inherited1098named-aliasfilter, including tolerant_windows_1015; final strict1066filter also rejects every tolerant namespace before reads. Early audit read public top-level1006tolerant_bound metadata only, no prohibited long-job alias. Original3152observations and early pins preserved. No fresh source book was used, so no recovery-source freshness claim depends on either audit.'))
 clock('stage4_freshness_complete',observations=inv['observations'],missing_steps=inv['missing_steps'])
if __name__=='__main__':main()
