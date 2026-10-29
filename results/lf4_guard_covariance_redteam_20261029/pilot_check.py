"""Independent exhaustive Python cross-check of every pilot finite CSV cell."""
import pathlib,sys,csv,itertools,collections
from physical import toy,make_path
from pipeline import dump
p=pathlib.Path(sys.argv[1]);actual=list(csv.DictReader((p/'finite.csv').open()));key=toy(6,2);count=0
for row in actual:
 d=int(row['depth']);burn=int(row['burn']);mode=row['mode'];guard=bool(int(row['guard']));want={f:0 for f in ['paths','visited_conflicts','raw_bank_failures','effective_bank_failures','all_letter_conflicts','guard_activations','selected_changes']}
 for left in itertools.product(range(2),repeat=2):
  for right in itertools.product(range(2),repeat=2):
   for s in itertools.product(range(2),repeat=d):
    j={'id':'pilot_crosscheck','key':key,'mode':mode,'guard':guard,'left':list(left),'right':list(right),'suffix':list(s)};r=make_path(j);m=r['measure'][str(burn)];want['paths']+=1;want['visited_conflicts']+=not m['visited']['censored'];want['raw_bank_failures']+=m['raw_bank_failure'] is not None;want['effective_bank_failures']+=m['effective_bank_failure'] is not None;want['all_letter_conflicts']+=m['all_letter_conflict'] is not None;want['guard_activations']+=sum(m['guard_activations']);want['selected_changes']+=sum(m['selected_changes']);count+=1
 for f,v in want.items():assert v==int(row[f]),(row,f,v)
dump(p/'PYTHON_CROSSCHECK.json',{'status':'PASS','csv_cells':len(actual),'physical_path_replays':count,'all_fields_equal':True})
