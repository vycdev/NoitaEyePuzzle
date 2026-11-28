"""Replay published coordinates and test the deck word on known-key sheets."""
from wl2011_cases import book_path, draw, draw_source, intake_layout, load_books, source_parts
from wl2011_replay import audit_word, ladder, verify
from wl2011_runtime import EYE_LAYOUT, check_clock, check_disk, pin, receipt, write

def main():
    check_clock()
    receipt("STAGE0_START", status="START", free_bytes=check_disk())
    layout = intake_layout()
    write(EYE_LAYOUT, layout)
    books, parts = load_books(), source_parts(layout)
    entries = []
    for index in range(20):
        check_clock()
        book = tuple(books)[index % len(books)]
        label = f"intake/{index:02d}/{book}"
        text, provenance = draw_source(layout, books[book], label, parts)
        packet, witness, info = draw(layout, "A", label, text, provenance)
        assert verify(packet, packet["windows"], witness, 16, 16, 12)
        maps, pairs, arrows = audit_word(packet, witness)
        entries.append(dict(label=label, mapped_values=maps, aligned_cells=pairs,
                            distinct_arrows=arrows, source_seed=info["source_seed"],
                            bank_seed=info["bank_seed"], move_seed=info["move_seed"]))
    receipt("STAGE0", status="PASS", sheets=len(entries), windows_per_sheet=18,
            maps=sum(row["mapped_values"] for row in entries),
            aligned_cells=sum(row["aligned_cells"] for row in entries),
            distinct_arrows=sum(row["distinct_arrows"] for row in entries),
            coordinates=pin(EYE_LAYOUT), counts=layout["published_counts"], ladder=ladder(layout),
            editions={label: pin(book_path(label)) for label in books}, intake=entries)

if __name__ == "__main__":
    main()
