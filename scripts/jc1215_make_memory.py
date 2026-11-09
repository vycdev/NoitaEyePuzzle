"""Separate fixed-key M1 construction adapter; preserve all earlier freezes."""
from jc1215_common import *
def main():
    source=(ROOT/'scripts/jc1215_nodouble_cp.py').read_text()
    source=source.replace("assert len(set(key['tau']))==1", "assert cfg['steps']==[0,1,2]")
    a=source.index("            v=key['tau'][0] if t else 0")
    end=source.index('av.append(a);gv.append(g)',a)+len('av.append(a);gv.append(g)')
    block="""            v=model.new_int_var(0,2,f'v{b}_{t}')
            if t:model.add_element(av[flat[b]+t-1],key['tau'],v)
            else:model.add(v==0)
            table=[]
            for state in (range(3) if t else [0]):
                h=((t if t<49 else t-ALIGN[b]+key['offsets'][b])+state)%key['period']+key['period']*key['rank']
                for letter in range(27):
                    x=(key['multiplier']*pow(letter+1,key['power'],83)+key['shift'])%83;site=rankperm(cfg['base_name'],h)[x]
                    if t>=49:site=chart(b)[site]
                    table.append((state,letter,sigma[site]))
            g=model.new_int_var_from_domain(cp_model.Domain.from_values([q[2] for q in table]),f'g{b}_{t}')
            model.add_allowed_assignments([v,a,g],table);av.append(a);gv.append(g)"""
    source=source[:a]+block+source[end:]
    (ROOT/'scripts/jc1215_memory_cp.py').write_text(source)
    driver=(ROOT/'scripts/jc1215_nodouble_features.py').read_text().replace('jc1215_nodouble_cp.py','jc1215_memory_cp.py').replace("+'_NODOUBLE'","+'_NODOUBLE_MEMORY'").replace('1215030000','1215040000').replace('1215030100','1215040100').replace("k['tau']=[1]*27", "assert len(set(k['tau']))>1").replace('tau_fixed=1,', "tau_prior='Unchanged uniform0..2 per source letter',")
    driver=driver.replace("        seed=1215040000+i;tag=", "        state=read(job_path()/'PROGRESS.json')\n        if 'eye_M1_STERN17' in state['completed'] and not (R/'EYE_CONTRAST1215_M1_STERN17.json').exists():\n            dump('FEATURE1215_'+label,dict(utc=utc(),rows=rows,pending_stern_priority=True));checkpoint('defer M1 construction for STERN17 priority');return\n        seed=1215040000+i;tag=")
    driver=driver.replace('1800+RESERVE+10:', '1800+RESERVE+4*425+60:')
    driver=driver.replace("no_doubles=True,construction=", "no_doubles=True,STERN_root_reserve_seconds=1700,construction=")
    (ROOT/'scripts/jc1215_memory_features.py').write_text(driver)
    dump('MEMORY_ADAPTER1215',dict(utc=utc(),sources=[pin(ROOT/'scripts/jc1215_memory_cp.py'),pin(ROOT/'scripts/jc1215_memory_features.py')],preserved_sources=[pin(ROOT/'scripts/jc1215_nodouble_cp.py'),pin(ROOT/'scripts/jc1215_nodouble_features.py')],change='Fresh keys use the unchanged uniform variable predecessor-memory prior. Exact supplied-key CP tables carry tau[previous source letter] across49 and reset at each body. Same18rich passage relations, mask, openings and no-doubles; fresh source/key seeds1215040000+i/1215040100+i. Not an unknown-key gate or an Eye fit.'))
if __name__=='__main__':main()
