"""Measured prices only for orbit/block screens that become pair fragile."""
from rt1065_common import *
def price(machine):
    # Frozen historical model code is reused only after independent screen.
    from na1058_models import initial,update,READERS,compose
    from m82_1061_models import other_recipe
    rng=random.Random(1065500000+['W13C5','WALL9','S3C7C41'].index(machine));packet=[[rng.randrange(83) for _ in range(n)] for n in L]
    domain=82**3*83 if machine!='WALL9' else 2**24;count=4096;times=[];complete=0;checks=0
    for i in range(count):
        tick=time.monotonic()
        if machine!='WALL9':
            key=(rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83));deck=initial(machine,key);bank=READERS
        else:
            key=rng.randrange(domain);deck,actions,bank=other_recipe(machine,key)
        for row in packet:
            state=deck;b=0
            for y in row:
                checks+=1
                try:a=[state[r] for r in bank].index(y)
                except ValueError:break
                u=update(machine,key,a,b) if machine!='WALL9' else actions[a];state=compose(state,u);b=a
            else:continue
            break
        else:complete+=1
        times.append(time.monotonic()-tick)
    return dict(machine=machine,seed=1065500000+['W13C5','WALL9','S3C7C41'].index(machine),sample_keys=count,nominal_domain=domain,seconds=sum(times),mean_seconds_per_key=sum(times)/count,projected_reference_whole_seconds=sum(times)/count*domain,complete_texts=complete,label_checks=checks,scope='Synthetic uniform-label packets, read-only frozen model tables, reference literal-deck prefix decode. A Monte Carlo computational price, not an upper bound or an Eye census. Universal no-double legality would be checked only on complete text witnesses; no complete witnesses in this price expected. A compiled decoder can be much faster; no claim of optimized minimum price.')
if __name__=='__main__':
    clock('pair_price_start');models=sys.argv[1:] or ['W13C5'];rows=[price(m) for m in models];write(R/'PAIR_PRICES1065.json',dict(rows=rows));clock('pair_price_checkpoint',rows=rows)
