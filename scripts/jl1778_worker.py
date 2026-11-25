"""Guarded entry point for the unchanged 1776 reader adapter and width worker."""

from unittest.mock import patch

from jl1778_data import OUT, WORK
import lr1776_width as adapter


if __name__ == "__main__":
    with patch.multiple(adapter, WORK=WORK, OUT=OUT, ASSETS=WORK / "assets"):
        adapter.main()
