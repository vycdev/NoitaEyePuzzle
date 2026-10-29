import json,tempfile,unittest
from pathlib import Path
from verify import dump,load
class Stream(unittest.TestCase):
    def test_missing_duplicate_truncation_unknown(self):
        rows=[{'trial':1,'id':'TB3-S0','control':False,'closure_status':'UNKNOWN'}];expected={(1,'TB3-S0',False)}
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent/'generated') as p:
            path=Path(p)/'rows';dump(rows,path);self.assertEqual(load(path,expected),rows)
            with self.assertRaises(AssertionError):load(path,expected|{(2,'TB3-S0',False)})
            with self.assertRaises(AssertionError):dump(rows+rows,path)
            dump(rows,path);path.write_text(path.read_text().splitlines()[0]+'\n')
            with self.assertRaises(AssertionError):load(path,expected)
if __name__=='__main__':unittest.main()
