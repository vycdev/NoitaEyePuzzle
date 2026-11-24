"""Score selected synthetic puzzle replays after answer release."""

from fl1714_proposal import choose
from fl1714_runtime import at, awake, pin, read, write
from fl1714_search import portfolio
from fl1714_stock import open_grade, planted_ranks, verify_path


def cpu_seconds(record):
    """Add unique child timings within one case, including its proposal and scan."""
    timings = {}

    def visit(value):
        if isinstance(value, dict):
            if {"cpu_seconds", "pid", "launched_utc"} <= value.keys():
                timings[value["pid"], value["launched_utc"]] = value["cpu_seconds"]
            else:
                for child in value.values():
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(record)
    return round(sum(timings.values()), 3)


def solve_case(packet, root, directory, language, end, stock=None):
    choice = choose(packet, root, directory, end, stock)
    if choice["method"] is None:
        return dict(proposal=choice, decision=dict(status=choice["status"], route=None))
    if end - awake() < 3:
        return dict(proposal=choice, decision=dict(status="NOT_RUN_HARD_LIMIT", route=None))
    guess = at(choice["proposal"]["proposal"])
    decision = portfolio(packet, root, guess, directory, language, end)
    return dict(proposal=choice, decision=decision)


def grade_case(case, row, directory, end):
    packet = at(case["packet"])
    truth = read(at(case["answer"]))
    result = open_grade(row["decision"], packet, truth)
    answer = dict(grade=result)
    choice = row["proposal"]
    if choice["method"] is not None:
        guess = at(choice["proposal"]["proposal"])
        proposed = read(guess)
        wrong = [pin_row for pin_row in proposed["frequent"][:8] if proposed["T"][pin_row] != truth["T"][pin_row]]
        answer.update(wrong_pins=wrong, replay_count=choice["proposal"]["prefix_hits"])
        if end - awake() > 3:
            ranks = planted_ranks(packet, directory, truth, guess, end)
            assert wrong == [pin_row for pin_row in proposed["frequent"][:8] if ranks["pin_ranks"][pin_row] != 1]
            answer["planted_ranks"] = ranks
        if result is not None:
            decision = row["decision"]
            ending = decision["ending"]
            if ending.get("status") == "COMPLETE":
                witness = read(verify_path(ending, "snapshot"))["witness"]
            else:
                witness = read(verify_path(decision, "snapshot"))["certificate"]["witness"]
            location = directory / "fl1714_selected_replay.json"
            write(location, witness)
            answer["selected_replay"] = pin(location)
    return answer


