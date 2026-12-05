"""Load W375's driver by its path, leaving W251's unqualified run import free."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

spec = spec_from_file_location(__name__, Path(__file__).with_name("run.py"))
driver = module_from_spec(spec)
spec.loader.exec_module(driver)
sys.modules[__name__] = driver
