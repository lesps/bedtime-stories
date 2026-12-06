#!/usr/bin/env python3
"""Chinese myths from E. T. C. Werner's Myths and Legends of China (1922) and Richard Wilhelm's The
Chinese Fairy Book (1921, translated by Frederick H. Martens).

    git clone --depth 1 https://github.com/GITenberg/Myths-and-Legends-of-China_15250.git src/werner-china
    git clone --depth 1 https://github.com/GITenberg/The-Chinese-Fairy-Book_29939.git src/The-Chinese-Fairy-Book_29939
    python3 tools/extract_chinese.py src

Both are Gutenberg plain texts in Latin-1. A story is one or more runs of paragraphs (see
`sacred_texts.run`); a run may start at a section heading of Werner's, kept as a heading block.
Wilhelm's "Note:" paragraphs are note blocks. Werner's footnote markers are left out. Writes
`werner-china` and `wilhelm-chinese`. The Monkey King is a serial: four parts from Wilhelm (his
birth to the Buddha's hand) and a fifth from Werner (the pilgrims and their return). Ozaki's "The
Stones of Five Colors and the Empress Jokwa", a Japanese telling of Nü Kua's mending of the sky, gets
Werner's workId.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import link_work, load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs, report  # noqa: E402
from sacred_texts import run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}
WERNER = {"id": "werner-china", "title": "Myths and Legends of China", "author": "E. T. C. Werner",
          "contributor": None, "firstPublished": 1922, "source": "https://www.gutenberg.org/ebooks/15250",
          "originalLanguage": "zh", **LICENSE}
WILHELM = {"id": "wilhelm-chinese", "title": "The Chinese Fairy Book", "author": "Richard Wilhelm",
           "contributor": "Translated by Frederick H. Martens", "firstPublished": 1921,
           "source": "https://www.gutenberg.org/ebooks/29939", "originalLanguage": "de", **LICENSE}
WERNER_FILE = "werner-china/15250-8.txt"
WILHELM_FILE = "The-Chinese-Fairy-Book_29939/29939-8.txt"

# (title, workId, note, [runs], flags); a run is (start, end) or ("#Heading", end) to start at a heading.
WERNER_STORIES = [
    ("P'an Ku Makes the World", "chinese-pangu",
     "From Werner's chapter on how the Chinese told the beginning of the world. Ju Lai is the Buddha.",
     [("The most conspicuous figure in Chinese cosmogony", "his voice made the thunder, etc.")], []),
    ("Nü Kua Repairs the Heavens", "chinese-nuwa",
     "Nü Kua is the goddess Nüwa. Fu Hsi (Fuxi), Shên Nung (Shennong) and Huang Ti (the Yellow Emperor) "
     "are the first rulers of the Chinese legends.",
     [("It is true that there exist one or two other explanations", "the repairer and not the creator of them.")],
     []),
    ("The Divine Archer", "chinese-archer-moon",
     "Shên I, the Divine Archer, is better known as Houyi, and his wife Hêng O as Chang'e, the lady of the moon. "
     "Chin Mu is the Queen Mother of the West, who has the herb of immortality.",
     [("The Emperor Yao, in the twelfth year of his reign", "traceable on the moon's surface.")], []),
    ("The Kitchen-god", "chinese-kitchen-god",
     "Tsao Chün, the god of the stove, is still honoured in Chinese homes at the New Year.",
     [("Tsao Chün is a Taoist invention", "may be spoken by him while up aloft!")], []),
    ("The Eight Immortals Cross the Sea", "chinese-eight-immortals",
     "The Eight Immortals are eight people of Chinese legend who became immortal through the Taoist arts.",
     [("The phrase Pa Hsien kuo hai", "beyond the frontiers of our present province.")], []),
    ("The Monkey King, Part 5: The Journey to the West", "chinese-monkey-5",
     "The last part of the Monkey King's story, from Werner's summary of the Hsi Yu Chi, Journey to the West. "
     "Hsüan Chuang is the monk Xuanzang, sent from China to India to bring back the Buddhist scriptures; "
     "Kuan Yin is the bodhisattva of mercy, and Yü Huang the Jade Emperor of Heaven.",
     [("#Sha Ho-shang", "for his aid to the Buddhist propaganda."),
      ("#Pai Ma, the White Horse", "'Temple of the White Horse.'"),
      ("#The Return to China", "returned in peace to his own celestial abode.")],
     ["mature-themes"]),  # Werner's pig "vilely assaulted" a goddess and ate his mother
]

WILHELM_STORIES = [
    ("The Herd Boy and the Weaving Maiden", "chinese-cowherd-weaver", None,
     [("The Herd Boy was the child of poor people.", "nothing further is known.")], []),
    ("Notscha", "chinese-nezha",
     "Notscha is Nezha, the boy god. In Wilhelm's notes, the Great One is Tai I, the oneness before the world "
     "divided into its two principles.",
     [("The oldest daughter of the Ruler of Heaven had married", "taken up into heaven and seated among the gods.")],
     ["mature-themes"]),  # he kills himself to spare his parents
    ("The Monkey King, Part 1: The Stone Ape", "chinese-monkey-1",
     "Wilhelm's tale of Sun Wu Kung, the Monkey King of the Journey to the West, in four parts here, with a "
     "fifth from Werner. The Lord of the Heavens is the Jade Emperor.",
     [("Far, far away to the East, in the midst of the Great Sea", "honored Sun Wu Kung as the Handsome Ape King.")],
     []),
    ("The Monkey King, Part 2: The Iron Rod", "chinese-monkey-2", None,
     [("Sun Wu Kung now gathered the apes about him", "And he was led into it with all possible honors.")], []),
    ("The Monkey King, Part 3: The Peaches of Heaven", "chinese-monkey-3", None,
     [("Now the Saint was in his element.", "Send for him quickly!\"")], []),
    ("The Monkey King, Part 4: The Buddha's Hand", "chinese-monkey-4", None,
     [("So Buddha came up out of the West", "always polite and well-mannered.")], []),
]


def section_run(paras, start, end):
    if not start.startswith("#"):
        return run(paras, start, end)
    i = next(i for i, (k, t) in enumerate(paras) if k == "heading" and t == start[1:])
    return [{"type": "heading", "text": paras[i][1]}] + run(paras[i + 1:], paras[i + 1][1][:40], end)


def build(collection, path, stories):
    paras = paragraphs(path.read_text(encoding="latin-1"), headings=True)
    out = []
    for order, (title, work_id, note, runs, flags) in enumerate(stories, 1):
        blocks = [b for start, end in runs for b in section_run(paras, start, end)]
        out.append(make_story(collection, order, title, blocks, work_id=work_id, note=note, flags=flags))
    return out


def main(src):
    src = Path(src)
    index = load_index()
    for collection, path, stories in ((WERNER, src / WERNER_FILE, WERNER_STORIES),
                                      (WILHELM, src / WILHELM_FILE, WILHELM_STORIES)):
        built = build(collection, path, stories)
        upsert_collection(index, collection, built)
        report(built)
    link_work(index, "japan-ozaki--the-stones-of-five-colors-and-the-empress-jokwa", "chinese-nuwa")
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
