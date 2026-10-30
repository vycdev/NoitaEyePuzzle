"""Single receipt writer, used for the injected-failure rehearsal and final report."""
import json
from fractions import Fraction

def conditional_upper(successes,alpha,B):
    if not all(successes): return None
    return min(Fraction(1),B/alpha) if alpha else Fraction(1)

def write(folder,report):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'WRITER.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    message=report.get('message','')
    (folder/'WRITER.md').write_text('# Validation receipt\n\n'+report['verdict']+': '+message+'\n')
    assert json.loads((folder/'WRITER.json').read_text())==report
