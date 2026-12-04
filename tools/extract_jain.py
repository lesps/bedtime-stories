#!/usr/bin/env python3
"""Jain stories from Hermann Jacobi's Jaina Sūtras (Sacred Books of the East 22 and 45, 1884 and 1895):
Queen Trisalā's fourteen dreams and Mahāvīra's birth from the Kalpa Sūtra, and Arishtanemi's
wedding from the Uttarādhyayana.

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/jonnyg23/mahabrain.git src/mahabrain
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/jai/sbe22 sacred_obsidian_vault/jai/sbe45
    python3 tools/extract_jain.py src

The text is the sacred-texts.com edition, as mirrored in that repository. A story is one or more
runs of paragraphs (see `sacred_texts.run`), less any paragraphs a run skips at its start; Jacobi's
section and verse numbers, "(33)", are left out. Writes `jacobi-jaina-sutras`, every story marked
`livingTradition`.

The Kalpa Sūtra's Life of Rishabha, which the plan named, is not used: Jacobi's text of it is a
list of dates and numbers with the narrative left as "&c." references to the Life of Mahāvīra, and
its one sentence on Rishabha teaching writing and the arts is not a story.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import finish, load_index, save_index, upsert_collection  # noqa: E402
from sacred_texts import apply_fixes, paragraphs, run  # noqa: E402

JACOBI = {"id": "jacobi-jaina-sutras", "title": "Jaina Sūtras", "author": "The Jain Āgamas",
          "contributor": "Translated by Hermann Jacobi", "firstPublished": 1884,
          "source": "https://sacred-texts.com/jai/sbe22/index.htm", "license": "Public domain in the USA",
          "language": "en", "originalLanguage": "pra"}
PAGE = "mahabrain/sacred_obsidian_vault/jai/{}.md"
LIVING = "Jains"
SBE45 = {"source": "https://sacred-texts.com/jai/sbe45/index.htm", "firstPublished": 1895}

# (title, workId, extra fields, note, [(page, start, end, paragraphs to skip)])
STORIES = [
    ("The Fourteen Dreams", "jain-fourteen-dreams", {},
     "From the Kalpa Sūtra, the Life of Mahāvīra, sections 32–96. Mahāvīra, “the Venerable Ascetic”, "
     "is the twenty-fourth and last of the Tīrthaṅkaras, the great teachers whom Jains honour. His mother "
     "is Queen Trisalā, a Kshatriya, of the warrior caste, and his father King Siddhārtha. In this book, "
     "which Śvetāmbara Jains read, the god Śakra has had the unborn child carried to Trisalā from the womb "
     "of a Brahmin woman, Devānandā; Digambara Jains tell the story without that. Where the original "
     "repeats a long description, Jacobi writes “&c.” and the section to look back to.",
     [("sbe22/sbe2283", "In that night in which the embryo", "the famous Arhat enters her womb.", 1),
      ("sbe22/sbe2284", "When the Kshatriyânî Trisalâ, having seen", "gave birth to a perfectly healthy boy.", 0)]),
    ("Arishtanemi's Wedding Day", "jain-arishtanemi", SBE45,
     "From the Uttarādhyayana, lecture 22, verses 1–32. Arishtanemi, or Nemi, is the twenty-second of the "
     "Tīrthaṅkaras, the great teachers whom Jains honour. Keśava is Krishna, and Rāma his brother "
     "Balarāma; Jains count Arishtanemi as their cousin. The lecture goes on to tell how Rāgīmatī kept "
     "Arishtanemi's brother Rathanemi true to his vows.",
     [("sbe45/sbe4524", "In the town of Sauryapura", "to enter the order too.", 0)]),
]

# Quotation marks the digitization lost or misplaced, and a footnote marker's leftover space.
FIXES = [
    ("Now, beloved of the gods, quickly make ready", "'Now, beloved of the gods, quickly make ready"),
    ("That is so, O beloved of the gods, &c. (see § 11", "'That is so, O beloved of the gods, &c. (see § 11"),
    ("Now, O beloved of the gods, you have seen these fourteen", "'Now, O beloved of the gods, you have seen these fourteen"),
    ("From the moment that this our boy", "'From the moment that this our boy"),
    ("Mahâvîra --after the lapse", "Mahâvîra--after the lapse"),
    ("overwhelmed with affliction'.", "overwhelmed with affliction."),
]

SECTION = re.compile(r"\s*\((?:I )?\d+(?: ?b)?(?:(?:, | and )\d+)*\)")  # "(33)", "(46 b)", "(11, 12)"


def main(src):
    src, used, stories = Path(src), set(), []
    for order, (title, work_id, extra, note, runs) in enumerate(STORIES, 1):
        blocks = []
        for page, start, end, skip in runs:
            blocks += run(paragraphs(src / PAGE.format(page)), start, end)[skip:]
        blocks, used = apply_fixes(blocks, FIXES, used)
        for b in blocks:
            b["text"] = SECTION.sub("", b["text"]).strip()
        stories.append(finish({
            "id": f"{JACOBI['id']}--{re.sub(r'[^a-z0-9]+', '-', title.lower().replace(chr(39), '')).strip('-')}",
            "collectionId": JACOBI["id"], "order": order, "title": title, "origin": None, "excluded": False,
            "flags": [], "moral": None, "blocks": [{"type": "note", "text": note}] + blocks, "workId": work_id,
            "livingTradition": LIVING, **extra}))
    unused = [a for a, _ in FIXES if a not in used]
    if unused:
        raise SystemExit(f"unused FIXES: {unused}")
    index = load_index()
    upsert_collection(index, JACOBI, stories)
    save_index(index)
    for st in stories:
        lv = st["readingLevel"]
        print(f"{st['id']:62} {st['wordCount']:5}w {st['readingMinutes']:3}m {lv['fkGrade']:5} {lv['band']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
