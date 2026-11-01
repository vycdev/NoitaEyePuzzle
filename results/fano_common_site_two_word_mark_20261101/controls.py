"""Actual boundary/report/parser/C consumers; no standalone boundary precheck."""
import copy,itertools,json
from runtime import ROOT,clock,dump,write,parse
from worker import consumer
from catalog import boundary
import check_c

def main():
    clock('controls');calls=[];complete=False
    base=parse((ROOT/'generated/coldA/report.json').read_bytes())
    def test(tag,obj,accept=True,syntax=False):
        receipt=[];row={'tag':tag,'expected':'accept' if accept else 'syntax_only' if syntax else 'semantic_reject','calls':receipt};calls.append(row)
        raw=obj if isinstance(obj,bytes) else dump(obj)
        try:
            result=consumer(raw,'law',receipt)
        except (ValueError,json.JSONDecodeError) as exc:
            assert syntax,(tag,'unexpected syntax failure',repr(exc));row['result']='syntax_only'
        except AssertionError as exc:
            assert not accept and not syntax,(tag,'unexpected semantic failure',repr(exc));row['result']='semantic_reject'
            assert 'C_ENTER' in receipt or tag=='false_completion'
        else:
            assert accept,(tag,'false acceptance');row['result']='accept';row['C']=result[1]
        write(ROOT/'CONTROL_CALLS.json',{'complete':False,'calls':calls})
    try:
        test('full_pipeline_baseline_epsilon_zero_unchanged_whole_naming',base)
        test('empty_actual_constructor',boundary('empty'))
        test('cap0_actual_constructor_INCOMPLETE',boundary('cap0'))
        def fault(tag,edit):
            obj=copy.deepcopy(base);edit(obj);test(tag,obj,False)
        fault('false_intersection_correct_individual_characters',lambda o:o['atlas']['point/id'][0].__setitem__(6,0))
        i,j=base['selection'];k=i*168+j
        ma=base['single'][i][1];mb=base['single'][j][1]
        independent=None
        for p in itertools.permutations(range(7)):
            moved=sum(1<<p[q] for q in range(7) if mb>>q&1)
            if (ma&moved).bit_count()!=(ma&mb).bit_count():independent=ma&moved;break
        assert independent is not None
        def independent_fault(o):
            row=o['atlas']['point/id'][k];row[6]=independent;row[7]=independent.bit_count();row[9]=row[7]+row[8]
        fault('independent_word_names_falsely_common',independent_fault)
        fault('missing_pair',lambda o:o['atlas']['point/id'].pop())
        fault('duplicate_pair',lambda o:o['atlas']['point/id'].__setitem__(1,o['atlas']['point/id'][0]))
        fault('empty_pairs_full_domain',lambda o:o['atlas'].__setitem__('point/id',[]))
        fault('wrong_representative',lambda o:o['atlas']['point/id'][0].__setitem__(2,'0'))
        fault('wrong_length',lambda o:o['atlas']['point/id'][0].__setitem__(4,76))
        fault('unpaid_clock',lambda o:o['atlas']['point/id'][0].__setitem__(8,0))
        fault('selected_witness',lambda o:o.__setitem__('selection',[0,0]))
        fault('inverse_bank',lambda o:o['physical'][1]['data'].__setitem__('decoded',[1]))
        fault('reset',lambda o:o['physical'][0]['data']['final'].__setitem__(0,1))
        fault('action',lambda o:o['physical'][5]['data']['events'][1].__setitem__(1,0))
        fault('false_verdict',lambda o:o['decision'].__setitem__('minimum_words',1))
        fault('false_summary',lambda o:o['observer'].__setitem__('bad_paths',1))
        fault('false_completion',lambda o:o.__setitem__('complete',False))
        fault('empty_group_full_domain',lambda o:o.__setitem__('group',[]))
        fault('wrong_rank',lambda o:o['ranks'][0].__setitem__(1,3))
        test('malformed',b'{',False,True)
        test('trailing',dump(base)+b'{}',False,True)
        test('duplicate_key',b'{"schema":"864","schema":"864"}',False,True)
        # Exact structural companions across the WHOLE pair catalogue.
        compared=0
        h=[(3*q+1)%7 for q in range(7)];hinv=[h.index(q) for q in range(7)]
        def transport(mask):return sum(1<<h[q] for q in range(7) if mask>>q&1)
        for rep in ('point','plane'):
            rows=base['atlas'][rep+'/id'];named=base['atlas'][rep+'/rho']
            for a in range(168):
                for b in range(168):
                    row=rows[a*168+b];reverse=rows[b*168+a]
                    assert row[6:]==reverse[6:] and row==named[a*168+b]
                    m1=base['single'][a][1 if rep=='point' else 2];m2=base['single'][b][1 if rep=='point' else 2]
                    assert transport(m1)&transport(m2)==transport(row[6]);compared+=1
        # Transport all actual original generator maps, readers, reset and decks.
        import route_a
        fullh=h+list(range(7,83));back=[fullh.index(q) for q in range(83)]
        transported_events=0
        for record in base['physical']:
            rep=record['rep'];A=record['A'];name=record['name'];word=record['word']
            naming=[q if name=='id' else (q**3+7)%83 for q in range(83)]
            deck=[naming[back[q]] for q in range(83)]
            readers=[fullh[q] for q in [0]+[7+2*k for k in range(A-1)]]
            actions=[[fullh[p[back[q]]] for q in range(83)] for p in [route_a.action(g,rep,1) for g in route_a.G]]
            labels=[]
            for char in word:
                a=int(char);labels.append(deck[readers[a]]);deck=[deck[q] for q in actions[a]]
            assert labels==[e[2] for e in record['data']['events']]
            assert deck==[record['data']['final'][back[q]] for q in range(83)]
            transported_events+=len(labels)
        complete=True
    finally:
        write(ROOT/'CONTROL_CALLS.json',{'complete':complete,'calls':calls,
          'boundary_consumers':'both actual constructor outputs enter production, C and witness',
          'all_zero_path':'zero7 retained, exact supplied inverse and replay',
          'companions':{'pair_checks':locals().get('compared',0),'transported_events':locals().get('transported_events',0)}})
        clock('controls',True)
    assert complete
if __name__=='__main__':main()
