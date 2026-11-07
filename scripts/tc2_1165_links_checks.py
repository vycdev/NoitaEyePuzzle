"""Same complete independent key sets for the compact conditional-link encoding."""
from tc2_1165_common import *
import tc2_1165_checks as checks
from tc2_1165_links_runner import child
if __name__=='__main__':
    checks.child=child
    checks.controls('LINKS')
