"""Tail-only launch policy: unchanged native caps plus the owner's hard cutoff.

The native encoder, solver, source, selection and success rules are unchanged.
A complete early answer is usable; any deadline-truncated call is CAPPED/UNKNOWN.
"""
from cs1221_engine import *
source=(ROOT/'scripts/cs1221_engine.py').read_text()
node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='wave')
code=ast.unparse(node).replace('def wave(', 'def wave_v2(')
old="if (end - dt.datetime.now(dt.timezone.utc)).total_seconds() < cap + 10:"
assert old in code
code=code.replace(old,"if (end - dt.datetime.now(dt.timezone.utc)).total_seconds() < 10:")
old="if p.poll() is None and elapsed > x['cap'] + 8:"
assert old in code
code=code.replace(old,"if p.poll() is None and (elapsed > x['cap'] + 8 or dt.datetime.now(dt.timezone.utc) >= end):")
code=code.replace("x['reason'] = 'TIME'", "x['reason'] = 'GLOBAL_TIME_LIMIT' if dt.datetime.now(dt.timezone.utc) >= end else 'TIME'")
exec(compile(code,'owned_tail_launch_policy_v2','exec'),globals())
