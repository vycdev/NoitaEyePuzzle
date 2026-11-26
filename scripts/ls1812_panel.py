"""Blind development and stage gates for the W4 suffix reader."""

import ls1812_run as run


def main(action):
    if action == "stage1":
        run.configure()
        from ls1812_checks import stage1
        stage1()
    elif action == "stage2":
        from ls1812_dev import stage2
        stage2(*run.configure())
    elif action == "grade":
        from ls1812_dev import grade_completed
        run.DEADLINE = run.read(run.OUT / "STAGE2_START.json")["stage_deadline_awake"]
        runner, _ = run.configure()
        grade_completed(runner)
    else:
        raise ValueError(action)
