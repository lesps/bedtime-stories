#!/usr/bin/env python3
"""Māori, Hawaiian, Samoan and Rapa Nui myths from sacred-texts.com's editions (the mahabrain mirror).

    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/pac
    python3 tools/extract_polynesian.py src

Sir George Grey's Polynesian Mythology (1855): the children of Rangi and Papa, Tawhiri-ma-tea's war,
five episodes of the legend of Maui, and Hinemoa. Liliuokalani's translation of the Kumulipo (1897):
the first era. W. D. Westervelt's Legends of Maui (1910): the Hawaiian Maui snaring the sun, Hina in
the moon, and the Samoan Sina and the eel (after Turner); his Hawaiian Legends of Volcanoes (1916):
how Pele came to Hawaii, and Pele and the snow-goddess. Thomas G. Thrum's Hawaiian Folk Tales
(1907): Pi and the Menehunes. The Samoan story of creation, in George Pratt's translation of Thomas
Powell's manuscript, edited by John Fraser (Journal of the Polynesian Society, 1892). William J.
Thomson's Te Pito te Henua, or Easter Island (1891): Hotu Matu'a's coming.

Left out where they sit between the tales: Grey's chapter on the names and incantations of the gods
and the Maui episodes in which Maui kills (his first victim; his sister's husband, Irawaru, turned
into a dog); Westervelt's comparisons with other islands' versions and his asides; Thrum's
introduction; Fraser's commentary and notes, and the paragraph numbers of Pratt's translation; the
rest of Thomson's tradition (the wars on Hotu Matu'a's home island and on Rapa Nui).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, report  # noqa: E402
from sacred_texts import apply_fixes, paragraphs, run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}
ST = "https://sacred-texts.com/pac/"


def book(cid, title, author, year, source, lang, contributor=None):
    return {"id": cid, "title": title, "author": author, "contributor": contributor, "firstPublished": year,
            "source": ST + source, "originalLanguage": lang, **LICENSE}


GREY = book("grey-polynesian", "Polynesian Mythology", "Sir George Grey", 1855, "grey/index.htm", "mi")
KUMULIPO = book("liliuokalani-kumulipo", "The Kumulipo", "The Kumulipo", 1897, "lku/index.htm", "haw",
                "Translated by Liliuokalani")
WESTERVELT_MAUI = book("westervelt-maui", "Legends of Maui, a Demi-God of Polynesia", "W. D. Westervelt", 1910,
                       "maui/index.htm", "haw")
WESTERVELT_PELE = book("westervelt-volcanoes", "Hawaiian Legends of Volcanoes", "W. D. Westervelt", 1916,
                       "hlov/index.htm", "haw")
THRUM = book("thrum-hawaiian", "Hawaiian Folk Tales", "Thomas G. Thrum", 1907, "hft/index.htm", "haw")
SAMOAN = book("pratt-samoan-creation", "The Samoan Story of Creation", "The Samoan Story of Creation", 1892,
              "jpolys/ssc.htm", "sm", "Translated by George Pratt")
THOMSON = book("thomson-easter-island", "Te Pito te Henua, or Easter Island", "William J. Thomson", 1891,
               "ei/index.htm", "rap")

MAORI = ("Sir George Grey, governor of New Zealand, wrote these down from the Māori priests and chiefs "
         "and translated them from Māori. ")
LIVING_MAORI = {"living": "the Māori"}
LIVING_HAWAII = {"living": "Native Hawaiians"}


def pages(paras):
    """Westervelt's and Thomson's page numbers ("{p. 5}", "p. 455") split paragraphs; join them up."""
    out = []
    for kind, text in paras:
        if re.fullmatch(r"\{p\. \d+\}|p\. \d+|\[\d+\..*\]", text):
            out.append(None)
            continue
        if out and out[-1] is None:
            while out and out[-1] is None:
                out.pop()
            if out and out[-1][0] == "p" and not re.search(r"[.!?:\"'”’)]$", out[-1][1]):
                out[-1] = ("p", out[-1][1] + " " + text.removeprefix("[paragraph continues] "))
                continue
        out.append((kind, text))
    return [p for p in out if p]


# (title, workId, note, [(page, start, end), ...], options)
STORIES = [
    (GREY, "grey", [
        ("Rangi and Papa", "maori-rangi-papa", MAORI + "Rangi is the Sky and Papa (Papa-tu-a-nuku) the Earth. "
         "Tane-mahuta is the father of the forests, Tangaroa of the fish, Rongo-ma-tane of the sweet potato and "
         "the food that people grow, Haumia-tikitiki of the fern root and the food that grows wild, Tu-matauenga "
         "of people, and Tawhiri-ma-tea of the winds.",
         [("grey03.md", "MEN had but one pair of primitive ancestors",
           "who had hitherto lain concealed between the bodies of Rangi and Papa."),
          ("grey03.md", "Up to this time the vast Heaven has still ever remained separated",
           "and men seeing these, term them dew-drops.")], LIVING_MAORI),
        ("Tawhiri-ma-tea Makes War on His Brothers", "maori-tawhiri", MAORI + "It follows the parting of Rangi "
         "and Papa. Tawhiri-ma-tea is the god of the winds and storms; Tu-matauenga, the god of war, is the "
         "father of people. Grey's chapter goes on to the names and prayers of the gods, which are left out "
         "here.",
         [("grey03.md", "Then, also, there arose in the breast of Tawhiri-ma-tea",
           "endeavouring to destroy him alike by sea and land."),
          ("grey03.md", "The bursting forth of the wrathful fury of Tawhiri-ma-tea",
           "so that only a small portion of dry land projected above the sea.")], LIVING_MAORI),
        ("Maui Finds His Parents", "maori-maui-parents", MAORI + "Maui is the trickster hero of all Polynesia. "
         "Taranga is his mother and Makea-tu-tara his father.",
         [("grey04.md", "ONE day Maui asked his brothers",
           "to explain to them where they dwelt.")], {}),
        ("Maui and the Sun", "polynesian-maui-sun", MAORI + "Muri-ranga-whenua is Maui's grandmother, an old "
         "woman of great power; Tama-nui-te-Ra, the Great Son of the Sun, is the sun. Grey leaves out of this "
         "part a short passage in which Maui kills his first victim.",
         [("grey04.md", "He then again paid a visit to his parents",
           "went very slowly and feebly on his course.")], {}),
        ("Maui Fishes Up the Land", "polynesian-maui-fishing", MAORI + "The fish Maui caught is the North "
         "Island of New Zealand, which the Māori call Te Ika a Maui, the Fish of Maui.",
         [("grey04.md", "Maui-taha and his brothers after this feat",
           "now forms the southern extremity of Hawke's Bay.")], {}),
        ("Maui Brings Fire", "polynesian-maui-fire", MAORI + "Mahu-ika is the goddess of fire, Maui's ancestress.",
         [("grey04.md", "The hero now thought that he would extinguish",
           "when they require a light.")], {}),
        ("The Death of Maui", "maori-maui-death", MAORI + "Hine-nui-te-po, the Great Lady of the Night, is the "
         "goddess of death. Grey leaves out of this part how Maui turned his sister's husband, Irawaru, into a "
         "dog.",
         [("grey04.md", "Maui now felt it necessary to leave the village where Irawaru had lived",
           "'Men make heirs, but death carries them off.'")], {"flags": ["mature-themes"]}),
        ("Hinemoa", "maori-hinemoa", "Grey heard this from a Māori chief on the shore of Lake Rotorua, who is "
         "speaking here to Grey, the governor; the island of Mokoia is in the middle of the lake.",
         [("grey17.md", "AND the man said to him", "and this too is the burden of a song still current.'")], {}),
    ]),
    (KUMULIPO, "lku", [
        ("The Kumulipo: The First Era", "hawaiian-kumulipo", "The Kumulipo is the great Hawaiian chant of "
         "creation, sixteen eras long, which tells how the world was born out of the night and how living things "
         "came, one from another, down to the high chiefs. Queen Liliuokalani, the last queen of Hawaii, "
         "translated it while she was imprisoned after her overthrow. This is its first era, of the night and "
         "of the creatures of the sea and the plants that guard them.",
         [("lku02.md", "THE FIRST ERA, OR AGE. FIRST VERSE.", "On the wing of Time, the night is for Kumulipo "
           "(creation),\n’Tis night.")], LIVING_HAWAII),
    ]),
    (WESTERVELT_MAUI, "maui", [
        ("Maui Snares the Sun", "polynesian-maui-sun", "A Hawaiian story, from the island of Maui. Haleakala, the "
         "House of the Sun, is the great volcano on that island. Kapa is cloth beaten from bark, and a wiliwili is "
         "a tree.",
         [("maui07.md", "As Rev. A. O. Forbes, a missionary", "Many complaints were made against the thoughtless sun."),
          ("maui07.md", "Maui pitied his mother", "in which Maui probably planned to catch the sun."),
          ("maui07.md", "The Hawaiian legend says Maui was taunted", "he went more slowly.")], {}),
        ("Hina, the Woman in the Moon", "hawaiian-hina-moon", "A Hawaiian story. Hina is Maui's mother. Kauiki is "
         "a headland on the island of Maui; kapa is cloth beaten from bark, and the hala and kukui are trees.",
         [("maui18.md", "The Hawaiians say that Hina and her maidens", "her calabash by her side.")], {}),
        ("Sina and the Eel", "samoan-sina-eel", "A Samoan story, which Westervelt gives after George Turner's "
         "Samoa (1884). Sina is the Samoan name of Hina. Awa (kava) is a drink made from a root.",
         [("maui10.md", "The Samoans say that among their ancient ones", "continually look into the face of Sina.")],
         {}),
    ]),
    (WESTERVELT_PELE, "hlov", [
        ("How Pele Came to Hawaii", "hawaiian-pele-comes", "Pele is the Hawaiian goddess of the volcano, who lives "
         "in the crater of Kilauea on the island of Hawaii. Hiiaka is her youngest sister. Niihau and Kauai are "
         "the northernmost Hawaiian islands; Bola-bola is Bora Bora, in the Society Islands.",
         [("hlov07.md", "THE simplest, most beautiful legend", "married Lohiau and lived on Kauai.")], LIVING_HAWAII),
        ("Pele and the Snow-Goddess", "hawaiian-pele-poliahu", "Poliahu is the goddess of the snow on Mauna Kea, the "
         "highest mountain on the island of Hawaii; Pele is the goddess of the volcano. Holua-coasting is "
         "racing on long sleds down grassy hills.",
         [("hlov14.md", "Poliahu, the best-known among the maidens", "torrents of water which in various places fell "
           "into the sea."),
          ("hlov14.md", "Pele loved the holua-coasting", "the snow-maidens rule the territory to the north.")],
         LIVING_HAWAII),
    ]),
    (THRUM, "hft", [
        ("Pi and the Menehunes", "hawaiian-menehune", "The Menehunes are the little people of Hawaiian legend, "
         "who could build anything in one night. This is Moke Manu's account, translated for Thrum. Kauai is "
         "one of the Hawaiian islands; opae are shrimps.",
         [("hft13.md", "The Menehunes were supposed to have been a wonderful people", "to perform some wonderful works."),
          ("hft13.md", "Pi was an ordinary man living in Waimea", "has remained so to this day.")], {}),
    ]),
    (SAMOAN, "jpolys", [
        ("Tangaloa and the Rock", "samoan-tangaloa", "The Samoan story of creation, which the missionary Thomas "
         "Powell wrote down in Samoan and George Pratt translated (1891). Tangaloa is the creator; Manu'a, "
         "Savai'i and Upolu are islands of Samoa. Pratt's own bracketed words are kept.",
         [("ssc.md", "The god Tangaloa dwelt in the Expanse; he made all things", "which was given at Malae-lā.")], {}),
    ]),
    (THOMSON, "ei", [
        ("Hotu Matu'a Comes to Rapa Nui", "rapanui-hotu-matua", "Rapa Nui, or Easter Island, is the easternmost "
         "island of Polynesia, far out in the Pacific. Thomson, an American naval paymaster, heard this there in "
         "1886. He goes on to tell of the wars that drove Hotu Matu'a from his homeland, which are left out.",
         [("ei55.md", "The island was discovered by King Hotu-Matua", "His name was Hotu-iti."),
          ("ei55.md", "The tradition here goes back before the advent", "scorched and shriveled up by the burning sun.")],
         {}),
    ]),
]

FIXES = {
    "grey": [("men can these mists", "men call these mists"), ("MEN had but one pair", "Men had but one pair"),
             ("beneath us. according", "beneath us. According"), ("he tends them not apart", "he rends them not apart"),
             ("ONE day Maui asked", "One day Maui asked")],
    "jpolys": [("sea*;", "sea;"), ("as a couple,†", "as a couple,"), ("Stas;", "Stars;"), ("was was", "was")],
    "ei": [("gave birth to a boy, who was named The landing place was named Anekena in honor of the. month",
            "gave birth to a boy. The landing place was named Anekena in honor of the month"),
           ("first three mouths", "first three months")],
    "hlov": [("beautiful little girt", "beautiful little girl"), ("THE simplest", "The simplest")],
}


def tidy(blocks, key):
    out = []
    for b in blocks:
        t = b["text"]
        if key == "jpolys":
            t = re.sub(r"^\d+\. ", "", t)
            t = re.sub(r"^\(\d+\) ", "", t)
            if t.isupper():
                b = {**b, "type": "heading"}
                t = t.rstrip(".").title()
        if key == "lku" and re.fullmatch(r"[A-Z ,.]+VERSE\.", t):
            b = {**b, "type": "heading"}
            t = t.split(". ")[-1].rstrip(".").title()
        out.append({**b, "text": t})
    return out


def main(src):
    root = Path(src) / "mahabrain/sacred_obsidian_vault/pac"
    index = load_index()
    for collection, key, table in STORIES:
        stories = []
        for title, wid, note, spans, opts in table:
            blocks = []
            for page, start, end in spans:
                folder = "grey" if key == "grey" else key
                blocks += run(pages(paragraphs(root / folder / page)), start, end)
            blocks, used = apply_fixes(tidy(blocks, key), FIXES.get(key, []), set())
            stories.append(make_story(collection, len(stories) + 1, title, blocks, work_id=wid, note=note, **opts))
        upsert_collection(index, collection, stories)
        report(stories)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
