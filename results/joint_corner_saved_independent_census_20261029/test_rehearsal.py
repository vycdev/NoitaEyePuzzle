import copy,json,tempfile,unittest
from pathlib import Path
from aggregate import report
from comparator import differences
from verify import dump,load
class Rehearsal(unittest.TestCase):
    def test_real_writer_twelve_cells_and_corruptions(self):
        hits={k:True for k in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')}
        rows=[]
        for t in range(32):
            for s in ('S0','S1'):
                for mechanism in ('TB3','DP2','GX'):
                    for control in (False,True):
                        row={'trial':t,'id':mechanism+'-'+s,'control':control,'language':'en' if t<16 else 'fi','onset':False,'closure_status':'EXACT','doubles':0,'S2':30,'E8':.2,'C6':40,'copy_fraction':.2,'copy_tokens':200,'marginals':{'early_share':.06,'late_share':.5,'slope':.01,'ratio':.5},'hits':hits.copy()}
                        row.update(dict.fromkeys(('flatness','b','bc','T_b','T_bc','EW_b'),0));rows.append(row)
        expected={(r['trial'],r['id'],r['control']) for r in rows}
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent/'generated') as temp:
            path=Path(temp)/'384.jsonl';dump(rows,path);read=load(path,expected);summary=report(read);self.assertEqual(len(summary['cells']),12)
            from aggregate_oracle import compare
            self.assertEqual(compare(summary,read),[])
            for field,value in [('b',3),('hits',dict(hits,closures=False)),('copy_tokens',0),('onset',True)]:
                damaged=copy.deepcopy(rows);damaged[0][field]=value;dump(damaged,path);actual=load(path,expected)
                self.assertTrue(differences(actual[0],rows[0]),field)
            with self.assertRaises(AssertionError):dump(rows+[rows[0]],path)
            dump(rows,path)
            with self.assertRaises(AssertionError):load(path,expected-{next(iter(expected))})
    def test_worker_failure_does_not_create_valid_footer(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent/'generated') as temp:
            path=Path(temp)/'partial';path.write_text('{"trial":1,"id":"TB3-S0","control":false}\n')
            with self.assertRaises(AssertionError):load(path,{(1,'TB3-S0',False)})
if __name__=='__main__':unittest.main()

