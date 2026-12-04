#!/usr/bin/env python3
"""Sikh stories from the life of Guru Nanak in Max Arthur Macauliffe's The Sikh Religion (vol. I,
1909): his call at the river Bein, Lalo's bread and Malik Bhago's feast, and the hand on the rock at
Hasan Abdal.

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/jonnyg23/mahabrain.git src/mahabrain
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/skh/tsr1
    python3 tools/extract_sikh.py src

The text is the sacred-texts.com edition, as mirrored in that repository. Its pages are older
markup than the other sacred-texts books: hymns are paragraphs inside <dir>, footnotes are small
print in the running text and page numbers are paragraphs of their own ("{p. 34}"). A story is a
run of paragraphs (see `sacred_texts.run`), footnotes and note markers left out, and a prose
paragraph or hymn split by a page break joined up again. Writes `macauliffe-sikh-religion`, every
story marked `livingTradition`.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import finish, load_index, save_index, upsert_collection  # noqa: E402
from sacred_texts import apply_fixes, clean, run  # noqa: E402

MACAULIFFE = {"id": "macauliffe-sikh-religion", "title": "The Sikh Religion", "author": "Max Arthur Macauliffe",
              "contributor": None, "firstPublished": 1909, "source": "https://sacred-texts.com/skh/tsr1/index.htm",
              "license": "Public domain in the USA", "language": "en", "originalLanguage": "pa"}
PAGE = "mahabrain/sacred_obsidian_vault/skh/tsr1/{}.md"
LIVING = "Sikhs"
NANAK = ("From Macauliffe's life of Guru Nanak (1469–1539), the first of the ten Sikh Gurus, which he "
         "told from the Janamsakhis, the old lives of the Guru. Mardana, a Muslim minstrel, travelled with "
         "the Guru and played the rebeck (rabab) while he sang his hymns.")

# (title, workId, note, page, start, end)
STORIES = [
    ("The Call at the River Bein", "sikh-nanak-bein",
     f"{NANAK} Nanak was then a young man, working as storekeeper for Daulat Khan, the Nawab or governor of "
     "Sultanpur. The first words he speaks to God here open the Japji, the morning prayer of the Sikhs.",
     "tsr106", "A watch before day, Nanak used to go", "had forgotten the precepts of their religions."),
    ("Lalo's Bread and Malik Bhago's Feast", "sikh-nanak-lalo",
     f"{NANAK} Hindus were divided into four castes, and a Khatri like Nanak was not expected to eat in "
     "the house of a Sudar, of the lowest caste. Saiyidpur is Eminabad, now in Pakistan.",
     "tsr107", "After a short stay with the holy men", "The Guru hesitated not to accept the former."),
    ("The Hand on the Rock", "sikh-nanak-panja-sahib",
     f"{NANAK} The Sidhs are yogis whom the Guru had met in the mountains. Hasan Abdal is a town now in "
     "Pakistan, and Panja Sahib is the gurdwara, the Sikh temple, built around the rock.",
     "tsr118", "After his sojourn with the Sidhs", "held in reverence by the Sikhs."),
]

FIXES = [
    ("that Nanak was, possessed with", "that Nanak was possessed with"),
    ("if Mardana's master were such a holy man. he ought", "if Mardana's master were such a holy man, he ought"),
    ("O true Formless One, Thou art in Thine own place-", "O true Formless One, Thou art in Thine own place--"),
]


def macauliffe_paragraphs(path):
    """(kind, text) for each paragraph of a page: "verse" inside <dir>, lines joined by newlines."""
    s = path.read_text(encoding="utf-8")
    s = re.sub(r'<font size="2">.*?</font>', "", s, flags=re.S)  # footnotes
    s = re.sub(r"<p>\{p\. [\dixvlc]+\}</p>", "\x01", s)  # page numbers
    out, depth, page_break = [], 0, False
    for tok in re.split(r"(</?dir>|</?p\b[^>]*>)", s):
        if tok in ("<dir>", "</dir>"):
            depth += 1 if tok == "<dir>" else -1
            continue
        if tok.startswith("<p") or tok == "</p>":
            continue
        page_break |= "\x01" in tok
        lines = [x for x in (clean(line) for line in re.split(r"<br\s*/?>", tok.replace("\x01", ""))) if x]
        if not lines:
            continue
        kind = "verse" if depth > 0 else "p"
        if out and out[-1][0] == kind and page_break and re.search(r"[a-z,;-]$", out[-1][1]):
            out[-1] = (kind, out[-1][1] + ("\n" if kind == "verse" else " ") + "\n".join(lines))
        else:
            out.append((kind, "\n".join(lines)))
        page_break = False
    return out


def main(src):
    src, used, stories = Path(src), set(), []
    for order, (title, work_id, note, page, start, end) in enumerate(STORIES, 1):
        blocks, used = apply_fixes(run(macauliffe_paragraphs(src / PAGE.format(page)), start, end), FIXES, used)
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")
        stories.append(finish({
            "id": f"{MACAULIFFE['id']}--{slug}", "collectionId": MACAULIFFE["id"], "order": order, "title": title,
            "origin": None, "excluded": False, "flags": [], "moral": None,
            "blocks": [{"type": "note", "text": note}] + blocks, "workId": work_id, "livingTradition": LIVING}))
    unused = [a for a, _ in FIXES if a not in used]
    if unused:
        raise SystemExit(f"unused FIXES: {unused}")
    index = load_index()
    upsert_collection(index, MACAULIFFE, stories)
    save_index(index)
    for st in stories:
        lv = st["readingLevel"]
        print(f"{st['id']:62} {st['wordCount']:5}w {st['readingMinutes']:3}m {lv['fkGrade']:5} {lv['band']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
