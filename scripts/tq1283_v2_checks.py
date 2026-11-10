"""Repeat every Stage0 check with the replacement language tables."""
from tq1283_v2_common import *
from tq1283_v2_child import native_input,parse
from tq1283_v2_model import lm_score
import numpy as np
defs(ROOT/'scripts/tq1283_checks.py',{'run'},globals())
if __name__=='__main__':run()
