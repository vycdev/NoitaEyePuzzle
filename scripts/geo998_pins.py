from geo998_common import *
def main():
 clock('stage0_before')
 orders={};nominal=0
 for digit in itertools.permutations(range(5)):
  for pos in itertools.permutations(range(3)):
   for reverse in [False,True]:
    def value(y):
     d=[y//25,(y//5)%5,y%5];return sum(digit[d[p]]*5**(2-k)for k,p in enumerate(pos))
    order=tuple(sorted(range(83),key=value,reverse=reverse));nominal+=1
    if order not in orders:orders[order]=dict(digit=list(digit),positions=list(pos),descending=reverse)
 rows=[dict(id=i,order=list(o),q=[o.index(y)for y in range(83)],convention=v)for i,(o,v)in enumerate(sorted(orders.items()))]
 write(R/'GEO_ORDERS998.json',dict(nominal=nominal,distinct=len(rows),definition='Label y has digits (floor(y/25),floor(y/5)%5,y%5). Permute five digit names, permute positions, sort by transformed base5 value ascending/descending. order[site]=label; q[label]=site in fixed981 chart. No rotations in base domain.',orders=rows))
 files=['scripts/fpm991_models.py','scripts/fpm991_physical.py','scripts/fpm991_source.py','scripts/clrt992_engine.cpp','scripts/lfnm984_physical.py','scripts/efrt959_nulls.py','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp','scripts/c1k1_eye_frame933.py','scripts/m71_996_models.py','scripts/m71_996_reference.py','scripts/geo998_common.py','scripts/geo998_pins.py']
 meta=read(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json')
 write(R/'PINS998.json',dict(start=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files={p:sha(ROOT/p)for p in files},packet933_from_metadata_only=meta,geo_sha256=sha(R/'GEO_ORDERS998.json'),workers=1,budget_machine_minutes=200,owned=['scripts/geo998_*','results/glyph_orders_998_20261104/','notes/GLYPH_GEOMETRY_ORDERS_20261104.md','shared lane1 ledger/map'],forbidden=['scratch/','jl964 paths','longjob copy','other clone writes'],synthetic_until_stage4=True))
 clock('stage0_checkpoint',nominal=nominal,distinct=len(rows))
if __name__=='__main__':main()
