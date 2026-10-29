"""Input-only wrapper: unchanged step157 search, with passive witness receipts."""
import argparse
from common import *
import search

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input'); parser.add_argument('output'); parser.add_argument('catalog')
    args = parser.parse_args()
    extracted = []
    original_loader = search.load_solver
    def loader():
        cp = original_loader()
        original_extract = cp.extract
        def extract(*values, **kw):
            out = original_extract(*values, **kw)
            extracted.append(out)
            return out
        cp.extract = extract
        return cp
    search.load_solver = loader
    packet = json.loads((ROOT / args.input).read_text())
    result = search.run(packet)
    assert len(extracted) == result['distinct_witnesses']
    save(args.output, result)
    save(args.catalog, extracted)
    print(json.dumps({'id': packet['id'], 'witnesses': len(extracted), 'seconds': result['seconds']}), flush=True)

if __name__ == '__main__':
    main()
