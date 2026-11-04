"""Audit excluded verse introductions without changing the frozen menu."""
from kt1000_common import *
from kt1000_menu import windows,kalevala_segments,decoy_segments,fetch
from kt1000_tree_recount import census

def main():
    clock('coverage_audit_before');out=[]
    for kind,path in [('kalevala',ROOT/'data/reference_texts/kalevala_english_pg5186.txt'),('hiawatha',fetch(19))]:
        lines=path.read_text(encoding='utf-8-sig').splitlines(keepends=True)
        if kind=='kalevala':
            a=max(i for i,s in enumerate(lines)if s.strip()=='PROEM');b=next(i for i,s in enumerate(lines)if re.fullmatch(r'RUNE I\.\s*',s));segments=kalevala_segments(path,'en')
        else:
            a=max(i for i,s in enumerate(lines)if s.strip()=='Introduction');b=next(i for i,s in enumerate(lines)if s.strip()=='I');segments=decoy_segments(path,'en')
        intro=[(i+1,lines[i])for i in range(a+1,b)];rows,_=windows([(0,intro)]+segments,27)
        x=census(rows);out.append(dict(source=kind,additional_introduction_lines=sum(bool(s.strip())for _,s in intro),all_verse_total=x['total'],triples20=len(x['triples20']),obstruction=x['obstruction'],changed_frozen_menu=False))
    write(R/'COVERAGE_AUDIT1000.json',dict(rows=out,scope='Separate robustness check only. Frozen50rune/22canto menu is unchanged; no source-normalization alternative, gate or Eye call.'))
    clock('coverage_audit_checkpoint',rows=out)
if __name__=='__main__':main()
