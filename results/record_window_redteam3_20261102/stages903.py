"""Sequential stages 1 finalizer through 4; intentionally no stage5 imports."""
from runtime903 import *
import sys
def run():
    from agreement903 import run as agree
    if not agree():
        save('MAIN.json',dict(label='REBUILD_DISAGREES_EN',scope_line=SCOPE,cells={},reason='Stage1 English agreement failed; controls, pilot and main forbidden',readable_unknown_plaintext=False))
        for n in ['CONTROLS.json','FORECAST.json','PILOT.json']:save(n,dict(status='NOT_RUN',reason='REBUILD_DISAGREES_EN',scope_line=SCOPE))
        return
    from controls903 import run as controls
    controls()
    if not json.loads((P/'CONTROLS.json').read_text())['passed']:
        save('MAIN.json',dict(label='FAILED_CONTROL',scope_line=SCOPE,cells={},reason='Stage2 failed',readable_unknown_plaintext=False));return
    from forecast903 import run as forecast
    forecast()
    from main903 import pilot, main
    pilot();main()
if __name__=='__main__':run()
