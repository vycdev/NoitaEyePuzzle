"""Export masked cribs and independently evaluate opened W4 practice outputs."""

from pathlib import Path
import sys

from cf1583_worker import prefix_packet
from fm1577_common import read, replay, write
from gp1581_grade import grade_null, grade_plant
from gp1581_runtime import pin
from lg1603_worker import restrict
import sg1601_crib_export as exporter


def configure(output, inputs):
    restrict([*inputs, output, output.with_suffix(".json.tmp")])


def crop(output, request, answers):
    labels = list(request["answers"])
    assert len(answers) == len(labels) == 4
    exporter.CUTS = tuple(request["cuts"])
    cribs = {}
    for label, answer in zip(labels, answers, strict=True):
        assert pin(answer) == request["answers"][label]
        cribs[label] = exporter.mask(read(answer)["plaintext"])
    write(output, dict(status="PASS", cribs=cribs))


def grade(output, request, permitted):
    packet_path, *inputs = permitted
    expected = request["inputs"]
    assert [pin(path) for path in permitted] == expected
    packet = read(packet_path)
    packet["known_letter_masks"][str(request["known"])] = request["cuts"]
    run = read(inputs[0]) if inputs else {}
    selected, witness = run.get("certificate"), run.get("witness")
    if packet["kind"] == "shuffle":
        verdict = grade_null(packet, {"certificate": selected or witness}, request["ending_status"])
        assert verdict["outcome"] != "INVALID_CERTIFICATE"
        write(output, dict(status="PASS", grade=verdict))
        return
    answer = read(inputs[-1])
    verdict = grade_plant(packet, answer, selected, selected["plaintext"] if selected else None,
                          request["known"])
    diagnostic = None
    if witness is not None and witness != selected:
        diagnostic = grade_plant(packet, answer, witness, witness["plaintext"], request["known"])
    if request["known"] == 899:
        reference, saved_prefix, saved_selection, saved_grade = map(read, inputs[1:-1])
        assert selected == saved_selection["certificate"]
        assert verdict == saved_grade == request["archived_grade"]
        assert replay(reference, selected, "W4") == 9
        assert replay(prefix_packet(reference), saved_prefix["certificate"], "W4") == 9
    write(output, dict(status="PASS", grade=verdict, unselected_witness_grade=diagnostic))


if __name__ == "__main__":
    output, _stop, action, request_path, *paths = sys.argv[1:]
    output, request_path = Path(output), Path(request_path)
    paths = list(map(Path, paths))
    configure(output, [request_path, *paths])
    request = read(request_path)
    {"crop": crop, "grade": grade}[action](output, request, paths)
