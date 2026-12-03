"""Generate every allowed reported chart for paired fresh 28- and 36-move prefixes."""

from followup import fresh_plants, plant_metadata, save_fixture
from settings import WINDOWS, corrected_chart, menu

DOSES = (28, 36)
LENGTH = 44


def main():
    public, omitted, books = {}, {}, {}
    previous = ["main", "depth", "close", "edit"]
    for plant, checksum in fresh_plants("atlas", LENGTH, previous):
        books[plant.language] = checksum
        traces = [plant.trace(index, f"reset/{index}")[0] for index in range(WINDOWS)]
        metadata = plant_metadata(plant, traces)
        for dose in DOSES:
            windows = [{"glyphs": trail[:dose + 1], "names": source["names"][:dose]}
                       for trail, source in zip(traces, plant.sources)]
            nominal = {"chart": plant.chart, "windows": windows}
            charts, truth = {}, {}
            for index, correction in enumerate(menu(nominal)):
                tag = plant.label(f"dose/{dose}/fault/{index}")
                charts[tag] = corrected_chart(plant.chart, correction)
                truth[tag] = correction
            group = plant.label(f"dose/{dose}/group")
            public[group] = {"windows": windows, "charts": charts}
            omitted[group] = {**metadata, "dose": dose, "faults": truth}
    save_fixture("atlas", public, omitted, books)


if __name__ == "__main__":
    main()
