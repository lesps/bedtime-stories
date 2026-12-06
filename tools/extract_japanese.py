#!/usr/bin/env python3
"""Japanese myths from Basil Hall Chamberlain's translation of the Kojiki (1882; the 1919 second
edition, as sacred-texts.com has it): Ōkuninushi's trials, from Mount Tema to the Nether-Distant
Land (sections XXII–XXIII), and Ninigi's descent from heaven with the two princesses (sections
XXXIII, XXXVII and XXXVIII).

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/jonnyg23/mahabrain.git src/mahabrain
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/shi/kj
    python3 tools/extract_japanese.py src

The rest of the Kojiki's myths that the plan named are in the app already as Grace James's and
Yei Theodora Ozaki's retellings (the islands and Yomi, Susanoo, the rock-cave and the serpent, the
hare of Inaba, the lost fish-hook). Writes `chamberlain-kojiki`, every story marked
`livingTradition`, and gives Grace James's "The Star Lovers" the workId of the Chinese herd boy
and weaving maiden, whose Japanese festival, Tanabata, it tells.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import finish, link_work, load_index, save_index, upsert_collection  # noqa: E402
from sacred_texts import apply_fixes, paragraphs, run  # noqa: E402

CHAMBERLAIN = {"id": "chamberlain-kojiki", "title": "The Kojiki", "author": "Ō no Yasumaro",
               "contributor": "Translated by Basil Hall Chamberlain", "firstPublished": 1882,
               "source": "https://sacred-texts.com/shi/kj/index.htm", "license": "Public domain in the USA",
               "language": "en", "originalLanguage": "ja"}
PAGE = "mahabrain/sacred_obsidian_vault/shi/kj/{}.md"
LIVING = "followers of Shinto"
NAMES = ("Chamberlain translates the gods' names into English. ")

# (title, workId, flags, note, [(page, start, end)])
STORIES = [
    ("Mount Tema and the Nether-Distant Land", "ja-okuninushi", [],
     "From the Kojiki, sections XXII and XXIII. " + NAMES + "The Deity Great-Name-Possessor is "
     "Ōnamuchi, who becomes Ōkuninushi, the Master-of-the-Great-Land; the eighty Deities are his "
     "half-brothers, who have just lost the Princess of Yakami to him (it was he who helped the white "
     "hare of Inaba on the way). His Divine-Producing-Wondrous-Augustness is the god Kamimusubi, "
     "His Impetuous-Male-Augustness is Susanoo, the storm god, and the Forward-Princess is his daughter "
     "Suseri-bime. The Nether-Distant-Land is the underworld.",
     [("kj029", "Thereupon the Princess of Yakami answered", "and disappeared."),
      ("kj030", "[The Deity Great-House-Prince spoke to him", "and then he began to make the land.")]),
    ("The Descent of the August Grandchild", "ja-ninigi", ["mature-themes"],
     "From the Kojiki, sections XXXIII, XXXVII and XXXVIII. " + NAMES + "The Heaven-Shining-Great-"
     "August-Deity is the sun goddess Amaterasu, and His Augustness Prince-Rice-ear-Ruddy-Plenty her "
     "grandson Ninigi. The Heavenly-Alarming-Female is the goddess Ame-no-Uzume, whose dance once "
     "brought Amaterasu out of the rock-cave, and the Deity Prince of Saruta is Sarutahiko. "
     "Princess-Blossoming-Brilliantly-Like-the-Flowers-of-the-Trees is Konohana-sakuya-hime, and "
     "Princess-Long-as-the-Rocks her sister Iwa-naga-hime. The mirror, the curved jewels and the sword "
     "are the three treasures of Japan's emperors. Like other translators of his time, Chamberlain put "
     "a sentence about lovemaking into Latin.",
     [("kj040", "Then the Heaven-Shining-Great-August-Deity and the High-Integrity-Deity",
       "and reverence it as if reverencing us.\""),
      ("kj044", "Hereupon His Augustness Heaven's-Sun-Height", "Heavenly Sovereigns are not long."),
      ("kj045", "So later on Princess-Blossoming-Brilliantly", "(three Deities in all).")]),
]

# The digitization's slips: a misprint, stray spaces inside brackets and lost or wrong quotation marks.
FIXES = [
    ("[The Deity Great-House-Prince spoke to him ] saying", "[The Deity Great-House-Prince spoke to him] saying"),
    ("His Impetuous-Mate-Augustness", "His Impetuous-Male-Augustness"),
    ("and said: 'This is the Ugly-Male-Deity", "and said: \"This is the Ugly-Male-Deity"),
    ("which thou earnest", "which thou carriest"),
    ("the High-Integrity-Deity", "the High-Integrating-Deity"),
    ("His August ness", "His Augustness"),
    ("[ As for this august child", "[As for this august child"),
    ("Prince-Rice-ear-Ruddy-Plenty. ]", "Prince-Rice-ear-Ruddy-Plenty.]"),
    ("from the Rock-Dwelling, ]", "from the Rock-Dwelling,]"),
    ("[saying]: Though thou art", "[saying]: \"Though thou art"),
    ("replied, saying \"I am an Earthly Deity", "replied, saying: \"I am an Earthly Deity"),
    ("flowers of the trees. So it is for this reason", "flowers of the trees.\" So it is for this reason"),
    ("Rice-ear-Ruddy-Plenty, and said: \"I am pregnant", "Rice-ear-Ruddy-Plenty], and said: \"I am pregnant"),
    ("approaches. \"It is not fit", "approaches. It is not fit"),
]


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")


def main(src):
    src, used, stories = Path(src), set(), []
    for order, (title, work_id, flags, note, runs) in enumerate(STORIES, 1):
        blocks = []
        for page, start, end in runs:
            blocks += run(paragraphs(src / PAGE.format(page)), start, end)
        blocks, used = apply_fixes(blocks, FIXES, used)
        stories.append(finish({
            "id": f"{CHAMBERLAIN['id']}--{slug(title)}", "collectionId": CHAMBERLAIN["id"], "order": order,
            "title": title, "origin": None, "excluded": False, "flags": flags, "moral": None,
            "blocks": [{"type": "note", "text": note}] + blocks, "workId": work_id, "livingTradition": LIVING}))
    unused = [a for a, _ in FIXES if a not in used]
    if unused:
        raise SystemExit(f"unused FIXES: {unused}")
    index = load_index()
    upsert_collection(index, CHAMBERLAIN, stories)
    link_work(index, "japan-james--the-star-lovers", "chinese-cowherd-weaver")
    save_index(index)
    for st in stories:
        lv = st["readingLevel"]
        print(f"{st['id']:62} {st['wordCount']:5}w {st['readingMinutes']:3}m {lv['fkGrade']:5} {lv['band']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
