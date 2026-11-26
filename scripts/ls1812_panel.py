"""Blind development and stage gates for the W4 suffix reader."""

import sys

import ls1812_run as run


def main(action):
    if action == "stage1":
        run.configure()
        from ls1812_checks import stage1
        stage1()
    elif action == "stage2":
        from ls1812_dev import stage2
        stage2(*run.configure())
    elif action == "stage3":
        from ls1812_pilot import stage3
        stage3(*run.configure())
    else:
        raise ValueError(action)
