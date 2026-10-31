print('776_SYNTAX_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import pathlib
P=pathlib.Path(__file__).resolve().parent
for p in sorted(P.glob('*.py')):compile(p.read_text(),str(p),'exec')
print('all Python sources compile',flush=True)
