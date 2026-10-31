print('780_SYNTAX_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import ast,pathlib,json
D=pathlib.Path(__file__).resolve().parent
for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
print('ALL_TASK_PYTHON_SYNTAX_PASS',flush=True)
