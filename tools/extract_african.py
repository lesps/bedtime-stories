#!/usr/bin/env python3
"""African and Afro-Caribbean myths and tales from nine public-domain books.

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/jonnyg23/mahabrain.git src/mahabrain
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/afr sacred_obsidian_vault/chr/kn
    git clone --depth 1 https://github.com/GITenberg/Reynard-the-fox-in-South-Africa-b-or-Hottentot-Fables-and-Tales-chiefly-translated-from-origi__73413.git src/reynard
    git clone --depth 1 https://github.com/GITenberg/Jamaican-Song-and-StoryAnnancy-stories-digging-sings-ring-tunes-and-dancing-tunes_35410.git src/jekyll
    python3 tools/extract_african.py src

From sacred-texts.com (as mirrored in the mahabrain repository): Dayrell's Folk Stories from
Southern Nigeria (1910, Efik and Ibibio), Rattray's translation of Maalam Shaihua's Hausa Folk-Lore
(1913), Ellis's The Yoruba-Speaking Peoples (1894), Callaway's The Religious System of the
Amazulu (1868), Theal's Kaffir Folk-Lore (1886, Xhosa), Bleek and Lloyd's Specimens of Bushman
Folklore (1911, |xam San) and Budge's Kebra Nagast (1922). From Gutenberg: Bleek's Reynard the Fox
in South Africa (1864, Khoekhoe) and Jekyll's Jamaican Song and Story (1907).

Ellis's Shango myth is one paragraph of his account of the Yoruba gods; the rest of the chapter is
his commentary. His two Tortoise tales are the elephant ride and the rock of yams (his third and
sixth); his footnotes, which break into the text, are left out, and so are the tales of Adun and of
Buje (a rape). Callaway's narrator numbers his notes in the text ("slowly;8"); they are left out.
Hlakanyana stops after his first trick: in the rest of Theal's long tale he gets a boy killed and
boils an old woman. Bleek and Lloyd's footnotes break their paragraphs across pages; they are left
out and the paragraphs joined up again. The Kebra Nagast runs from the merchant Tamrin to Makeda
turning to the God of Israel (chapters 22–28, the first part of 28); the chapters after tell how
Solomon tricked her into his bed.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs as text_paragraphs, report  # noqa: E402
from sacred_texts import apply_fixes, paragraphs, run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}
ST = "https://sacred-texts.com/"


def book(cid, title, author, year, source, lang, contributor=None):
    return {"id": cid, "title": title, "author": author, "contributor": contributor, "firstPublished": year,
            "source": source, "originalLanguage": lang, **LICENSE}


DAYRELL = book("dayrell-nigeria", "Folk Stories from Southern Nigeria", "Elphinstone Dayrell", 1910,
               ST + "afr/fssn/index.htm", "efi")
HAUSA = book("rattray-hausa", "Hausa Folk-Lore", "Maalam Shaihua", 1913, ST + "afr/hausa/index.htm", "ha",
             "Translated by R. Sutherland Rattray")
ELLIS = book("ellis-yoruba", "The Yoruba-Speaking Peoples of the Slave Coast of West Africa", "A. B. Ellis", 1894,
             ST + "afr/yor/index.htm", "yo")
CALLAWAY = book("callaway-amazulu", "The Religious System of the Amazulu", "Henry Callaway", 1868,
                ST + "afr/rsa/index.htm", "zu")
THEAL = book("theal-xhosa", "Kaffir Folk-Lore", "George McCall Theal", 1886, ST + "afr/xft/index.htm", "xh")
BLEEK_LLOYD = book("bleek-lloyd-bushman", "Specimens of Bushman Folklore", "W. H. I. Bleek and L. C. Lloyd", 1911,
                   ST + "afr/sbf/index.htm", "xam")
REYNARD = book("bleek-reynard", "Reynard the Fox in South Africa", "W. H. I. Bleek", 1864,
               "https://www.gutenberg.org/ebooks/73413", "naq")
KEBRA = book("budge-kebra-nagast", "The Kebra Nagast", "The Kebra Nagast", 1922, ST + "chr/kn/index.htm", "gez",
             "Translated by E. A. Wallis Budge")
JEKYLL = book("jekyll-jamaica", "Jamaican Song and Story", "Walter Jekyll", 1907,
              "https://www.gutenberg.org/ebooks/35410", "jam")

AFR = "mahabrain/sacred_obsidian_vault/afr/"
DAYRELL_NOTE = ("Dayrell was a British officer in the Ikom district of southern Nigeria, where he wrote down "
                "these stories of the Efik and Ibibio peoples, who live around Calabar.")


def pages(src, items, fixes=()):
    """items: [(page, start, end)] -> blocks, with sacred_texts' fixes applied and small capitals undone."""
    blocks = decap([b for page, start, end in items for b in run(paragraphs(src / page), start, end)])
    blocks, used = apply_fixes(blocks, fixes, set())
    missing = [a for a, _ in fixes if a not in used]
    if missing:
        raise SystemExit(f"unused FIXES: {missing}")
    return blocks


def decap(blocks):
    """The printed books' small capitals (names, a story's first word) come through as capitals."""
    for b in blocks:
        b["text"] = re.sub(r"\b[A-ZÀ-Ý][A-ZÀ-ÝĔ]+\b", lambda m: m.group(0).capitalize(), b["text"])
    return blocks


def unbroken(blocks):
    """Bleek and Lloyd: drop the footnotes ("[1. ...]") and join paragraphs a page break split."""
    out = []
    for b in blocks:
        if b["text"].startswith("["):
            continue
        if out and b["text"][:1].islower():
            out[-1]["text"] += " " + b["text"]
        else:
            out.append(b)
    return out


def kebra(src):
    heads = {"022": "Concerning Tamrin, the Merchant", "023": "How the Merchant returned to Ethiopia",
             "024": "How the Queen made ready to set out on her Journey", "025": "How the Queen came to Solomon the King",
             "026": "How the King held converse with the Queen", "027": "Concerning the Labourer",
             "028": "How Solomon gave Commandments to the Queen"}
    blocks = []
    for n, head in heads.items():
        paras = paragraphs(src / f"mahabrain/sacred_obsidian_vault/chr/kn/kn{n}.md")
        body = [t for k, t in paras[2:] if not t.startswith("Next:")]
        body[0] = re.sub(r"^\d+\. .*?(?=And )", "", body[0]) if " And " in body[0] else ""
        body = [t for t in body if t]
        if n == "028":
            body = body[:2]
        blocks.append({"type": "heading", "text": f"{int(n)}. {head}"})
        blocks += [{"type": "p", "text": t} for t in body]
    return decap(blocks)


def main(src):
    src = Path(src)
    index = load_index()
    built = {}
    built[DAYRELL["id"]] = [make_story(DAYRELL, i, title, pages(src, [(AFR + page, start, end)]),
                                       work_id=wid, note=DAYRELL_NOTE)
                            for i, (title, wid, page, start, end) in enumerate([
        ("Why the Sun and the Moon Live in the Sky", "efik-sun-moon-water", "fssn/fsn18.md",
         "MANY years ago the sun and water", "where they have remained ever since."),
        ("The Story of the Lightning and the Thunder", "efik-lightning-thunder", "fssn/fsn21.md",
         "IN the olden days the thunder and lightning", "but his mother's voice cannot be heard."),
        ("Why the Moon Waxes and Wanes", "efik-moon-waxes", "fssn/fsn28.md",
         "THERE was once an old woman who was very poor", "carving her meat from her."),
    ], 1)]
    built[HAUSA["id"]] = [make_story(HAUSA, 1, "The Giant of the Forest and the Cause of Thunder",
                                     pages(src, [(AFR + "hausa/hau16.md", "This story is about a forest giant",
                                                  "Off with the rat's head.")],
                                           [("(and) went into the bush (and) hid,\nbut that one",
                                             "(and) went into the bush (and) hid, but that one")]),
                                     work_id="hausa-giant-thunder",
                                     note="Maalam Shaihua, a Hausa scholar of northern Nigeria, wrote these stories down in "
                                     "Hausa, in Arabic script; Rattray translated them word for word, putting in brackets "
                                     "the words that English needs and Hausa does not. Allah is the Muslim name for God.")]
    for b in built[HAUSA["id"]][0]["blocks"]:
        if b["type"] == "verse":
            b["type"] = "p"
    built[ELLIS["id"]] = [make_story(ELLIS, 1, "Shango and the Fire Charm",
                                     pages(src, [(AFR + "yor/yor03.md", "Another myth makes Shango the son of Obatala",
                                                  "left protruding from the ground.")],
                                           [("to scold ber women", "to scold her women")]),
                                     work_id="yoruba-shango", living="followers of the Yoruba religion",
                                     note="One of the myths of Shango, the Yoruba god of thunder and lightning, from Ellis's "
                                     "account of the Yoruba gods. Obatala is the chief of the gods, and Oya, Oshun and Oba are "
                                     "goddesses of rivers. Oyo was the capital of the old Yoruba kingdom, in what is now Nigeria.")]
    tortoise_note = ("One of the alo, or folk tales, that Ellis heard among the Yoruba of what is now south-west "
                     "Nigeria. Tortoise, Awon, is the great trickster of Yoruba stories, and \"the bald-headed elf\" "
                     "is one of his nicknames. ")
    for title, wid, start, end, note, fixes in [
        ("Tortoise Rides the Elephant to Town", "yoruba-tortoise-elephant", "My alo is about Tortoise and the elephant.",
         "Since then the elephant has not come to town any more.",
         "\"Broken-back\", another, is for the notches on his shell. He calls the elephant \"my father\" to flatter him.",
         [("Ile said: \"The animals", "He said: \"The animals"), ("allow me to get, on your back", "allow me to get on your back"),
          ("Tortoise climbed -up on his back", "Tortoise climbed up on his back"),
          ("That will be all right. 'Then I shall not die", "That will be all right. Then I shall not die")]),
        ("Tortoise and the Rock of Yams", "yoruba-tortoise-yams", "My alo is about Tortoise.",
         "those parts of Tortoise which are rough.",
         "A plantation is a farm, and yams are big roots, like potatoes, that are the Yoruba's daily food.",
         [("Where did yoti get", "Where did you get"), ("The cock lias crowed", "The cock has crowed"),
          ("As soon as they arrived at the. place", "As soon as they arrived at the place"),
          ("\"Wait a mimite,\"", "\"Wait a minute,\""), ("The baldheaded elf", "The bald-headed elf"),
          ("You call see for yourself", "You can see for yourself")]),
    ]:
        blocks = [b for b in pages(src, [(AFR + "yor/yor12.md", start, end)], fixes) if not b["text"].startswith("[1.")]
        built[ELLIS["id"]].append(make_story(ELLIS, len(built[ELLIS["id"]]) + 1, title, blocks, work_id=wid,
                                             note=tortoise_note + note))
    zulu = pages(src, [(AFR + "rsa/rsa01.md", "UNKULUNKULU is no longer known.", "men will die.\"")])
    for b in zulu:
        b["text"] = re.sub(r"(?<=[a-z.;,\"!])\d{1,2}(?=[\s\"]|$)", "", b["text"])
    built[CALLAWAY["id"]] = [make_story(CALLAWAY, 1, "Unkulunkulu, the Chameleon and the Lizard", zulu,
                                        work_id="zulu-chameleon",
                                        note="Told to Callaway, a missionary in Natal, by a Zulu man, in Zulu; Callaway "
                                        "translated it. Unkulunkulu, \"the Very Old One\", is the first being, who came out "
                                        "of uthlanga, the bed of reeds, and brought the peoples out of it after him.")]
    built[THEAL["id"]] = [make_story(THEAL, 1, "The Birth of Hlakanyana",
                                     pages(src, [(AFR + "xft/xft11.md", "ONCE upon a time there was a village",
                                                  "Surely the dogs have eaten it.\"")]),
                                     work_id="xhosa-hlakanyana",
                                     note="The opening of Theal's long tale of Hlakanyana, the little trickster of the Xhosa "
                                     "and the Zulu, who is born talking. A kraal is a cattle pen, and an ox is killed for a "
                                     "feast when a child is wanted. The tale goes on with many more of his tricks, some of "
                                     "them cruel.")]
    built[BLEEK_LLOYD["id"]] = [make_story(BLEEK_LLOYD, 1, "The Children Throw the Sleeping Sun into the Sky",
                                           unbroken(pages(src, [(AFR + "sbf/sbf06.md",
                                                                 "The children were those who approached",
                                                                 "while the springbok come.")],
                                                               [("approached geutly", "approached gently")])),
                                           work_id="san-sun-thrown-up",
                                           note="Told in the |xam language by |han‡kass'o and written down, word by word, by "
                                           "Lucy Lloyd, in Cape Town in the 1870s. The |xam were San people of the northern "
                                           "Cape. The Sun was once a man of the early race, who gave light only from his "
                                           "armpit. Bushman rice is ants' eggs, which the San ate.")]
    reynard = text_paragraphs((src / "reynard/73413-0.txt").read_text(encoding="utf-8"))
    built[REYNARD["id"]] = [make_story(REYNARD, i, title, run(reynard, start, end), work_id=wid, note=note)
                            for i, (title, wid, start, end, note) in enumerate([
        ("The Origin of Death", "khoekhoe-moon-hare", "The Moon, it is said, sent once an Insect to Men",
         "Since that day the Hare\u2019s nose is slit.",
         "A Nama (Khoekhoe) fable, from the Rev. G. Krönlein's manuscript, translated by Bleek. The Khoekhoe, "
         "whom Europeans called Hottentots, are herding people of Namibia and South Africa."),
        ("Why the Jackal Has a Black Stripe on His Back", "khoekhoe-jackal-stripe",
         "The Sun, it is said, was one day on earth", "burnt the Jackal\u2019s back black from that day.",
         "A Nama (Khoekhoe) fable, from the Rev. G. Krönlein's manuscript, translated by Bleek. An awa-skin is a "
         "skin bag carried on the back."),
    ], 1)]
    built[KEBRA["id"]] = [make_story(KEBRA, 1, "Makeda, Queen of Sheba, Visits Solomon", kebra(src),
                                     work_id="ethiopian-makeda",
                                     living="Ethiopian Orthodox Christians and Rastafarians",
                                     note="The Kebra Nagast, the Glory of the Kings, was written in Ge'ez in the fourteenth "
                                     "century, and tells how the kings of Ethiopia came from Solomon and the Queen of Sheba, "
                                     "Makeda, through their son Menelik. The Ethiopian Orthodox Church holds it sacred, and so "
                                     "do Rastafarians. These chapters tell of Makeda's visit and how she came to worship the "
                                     "God of Israel; the book goes on to tell how Menelik was born.")]
    jekyll = text_paragraphs((src / "jekyll/35410-8.txt").read_text(encoding="latin-1"), verse_indent=4)
    tiger = [b for b in run(jekyll, "One day Annancy an' Bro'er Tiger go a river", "Jack Mantora me no choose any.")
             if b["text"] != "[Music:"]
    built[JEKYLL["id"]] = [make_story(JEKYLL, 1, "Annancy and Brother Tiger", tiger, work_id="jamaican-annancy-tiger",
                                      note="Told in Jamaican Creole and written down by Walter Jekyll in the 1900s. Annancy "
                                      "is Anansi the spider, the trickster of the Akan stories of Ghana, who came to Jamaica "
                                      "with the people brought there in slavery. \"Fe\" means \"to\" or \"for\", \"nyam\" "
                                      "means \"eat\", and \"yerry\" means \"hear\". \"Jack Mantora me no choose any\" is how "
                                      "Jamaican storytellers end a story.")]
    for collection in (DAYRELL, HAUSA, ELLIS, CALLAWAY, THEAL, BLEEK_LLOYD, REYNARD, KEBRA, JEKYLL):
        upsert_collection(index, collection, built[collection["id"]])
        report(built[collection["id"]])
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
