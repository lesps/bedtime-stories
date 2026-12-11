#!/usr/bin/env python3
"""Myths and tales of the peoples of North America, from public-domain books on Gutenberg and
sacred-texts.com.

    for r in Myths-of-the-Cherokeeof-American-Ethnology_45634 Old-Indian-Legends_338 \
             Wigwam-Evenings--Sioux-Folk-Tales-Retold_28099 \
             Blackfoot-Lodge-Tales--13-The-Story-of-a-Prairie-People_11547 \
             Algonquin-Legends-of-New-England_6803 Navaho-Legends_60165 \
             The-Myth-of-Hiawatha-and-Other-Oral-Legends-Mythologic-and-Allegoric-of-the-North-American-In__21620 \
             The-Central-EskimoGovernment-Printing-Office-Washington-1888-pages-399-670_42084; do
      git clone --depth 1 https://github.com/GITenberg/$r.git src/na-${r:0:22}; done
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/nam/iro/irc sacred_obsidian_vault/nam/hopi/toth
    python3 tools/extract_north_american.py src

Mooney's Myths of the Cherokee (1900); Zitkala-Ša's Old Indian Legends (1901, Dakota); Charles A.
and Elaine Goodale Eastman's Wigwam Evenings (1909, Dakota); Grinnell's Blackfoot Lodge Tales (1892);
Leland's Algonquin Legends of New England (1884, Wabanaki); Schoolcraft's The Myth of Hiawatha
(1856, Ojibwe); Matthews's Navaho Legends (1897); Boas's The Central Eskimo (1888, Inuit); and from
sacred-texts.com, Hewitt's Iroquoian Cosmology (1903, the Seneca version) and Voth's The Traditions
of the Hopi (1905).

Leland's and Mooney's own comments after a tale are left out, and so is Mooney's informant credit
("--Wafford."), which the note gives instead; Matthews's paragraph numbers are dropped. Hewitt's
Seneca version runs from the sky world to the birth of the twins (his paragraphs 1–10); the rest
is the twins' long contest. Matthews's Twins run from their setting out to the Sun's gifts
(paragraphs 305–320).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs as text_paragraphs, report  # noqa: E402
from sacred_texts import paragraphs, run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}
GUT = "https://www.gutenberg.org/ebooks/"


def book(cid, title, author, year, source, lang):
    return {"id": cid, "title": title, "author": author, "contributor": None, "firstPublished": year,
            "source": source, "originalLanguage": lang, **LICENSE}


MOONEY = book("mooney-cherokee", "Myths of the Cherokee", "James Mooney", 1900, GUT + "45634", "chr")
ZITKALA = book("zitkala-sa-legends", "Old Indian Legends", "Zitkala-Ša", 1901, GUT + "338", "dak")
EASTMAN = book("eastman-wigwam", "Wigwam Evenings", "Charles A. Eastman and Elaine Goodale Eastman", 1909,
               GUT + "28099", "dak")
GRINNELL = book("grinnell-blackfoot", "Blackfoot Lodge Tales", "George Bird Grinnell", 1892, GUT + "11547", "bla")
LELAND = book("leland-algonquin", "The Algonquin Legends of New England", "Charles G. Leland", 1884,
              GUT + "6803", "pqm")
SCHOOLCRAFT = book("schoolcraft-hiawatha", "The Myth of Hiawatha", "Henry Rowe Schoolcraft", 1856,
                   GUT + "21620", "oj")
MATTHEWS = book("matthews-navaho", "Navaho Legends", "Washington Matthews", 1897, GUT + "60165", "nv")
BOAS = book("boas-central-eskimo", "The Central Eskimo", "Franz Boas", 1888, GUT + "42084", "iu")
HEWITT = book("hewitt-iroquoian", "Iroquoian Cosmology", "J. N. B. Hewitt", 1903,
              "https://sacred-texts.com/nam/iro/irc/index.htm", "see")
VOTH = book("voth-hopi", "The Traditions of the Hopi", "H. R. Voth", 1905,
            "https://sacred-texts.com/nam/hopi/toth/index.htm", "hop")

WINTER = (" Many peoples of the Plains and the Woodlands tell their trickster stories only in winter, "
          "when the snow is on the ground.")


def text(src, folder, name, enc="latin-1", **kw):
    path = next((src).glob(folder + "*/" + name))
    return text_paragraphs(path.read_text(encoding=enc), **kw)


def stories(collection, paras, specs, clean=None):
    out = []
    for order, (title, work_id, note, start, end, *rest) in enumerate(specs, 1):
        blocks = run(paras, start, end)
        if clean:
            for b in blocks:
                b["text"] = clean(b["text"])
        out.append(make_story(collection, order, title, blocks, work_id=work_id, note=note,
                              **(rest[0] if rest else {})))
    return out


def main(src):
    src = Path(src)
    built = {}
    cherokee = "The Cherokee, of the southern Appalachian mountains, told these myths to Mooney in the 1880s. "
    built[MOONEY["id"]] = stories(MOONEY, text(src, "na-Myths-of-the-Cheroke", "45634-8.txt"), [
        ("How the World Was Made", "cherokee-world", cherokee + "Galûñ'lati is the world above the sky arch. "
         "The conjurers are the Cherokee medicine men.",
         "The earth is a great island floating in a sea of water", "and it has been so ever since."),
        ("The First Fire", "cherokee-first-fire", cherokee + "A tusti bowl is a little bowl.",
         "In the beginning there was no fire, and the world was cold", "Water Spider still keeps her tusti bowl."),
        ("The Milky Way", "cherokee-milky-way", cherokee.strip(),
         "Some people in the south had a corn mill", "\"Where the dog ran.\""),
        ("Why the Possum's Tail Is Bare", "cherokee-possum-tail", cherokee.strip(),
         "The Possum used to have a long, bushy tail", "as the Possum does to this day when taken by surprise."),
        ("The Rabbit and the Tar Wolf", "african-american-tar-baby",
         cherokee + "James Wafford told this one; the Cherokee tell many of the same rabbit stories as their "
         "African American neighbours did, and no one knows who first told them.",
         "Once there was such a long spell of dry weather", "he managed to get away.--Wafford."),
    ], clean=lambda t: t.removesuffix("--Wafford."))
    dakota = ("Zitkala-Ša (Gertrude Simmons Bonnin), a Yankton Dakota writer, wrote down the stories she had "
              "heard as a child. Iktomi, the spider, is the Dakota trickster." + WINTER)
    built[ZITKALA["id"]] = stories(ZITKALA, text(src, "na-Old-Indian-Legends", "338-0.txt", enc="utf-8"), [
        ("Iktomi and the Ducks", "dakota-iktomi-ducks", dakota, "IKTOMI is a spider fairy.", "he had no duck feast."),
        ("Iktomi's Blanket", "dakota-iktomi-blanket", dakota, "ALONE within his teepee sat Iktomi.",
         "The Great Spirit does not heed them ever."),
        ("Iktomi and the Muskrat", "dakota-iktomi-muskrat", dakota, "BESIDE a white lake, beneath a large grown",
         "Let me share with you my food.'”"),
    ], clean=lambda t: re.sub(r"^([A-Z]{2,})\b", lambda m: m.group(1).capitalize(), t))
    built[EASTMAN["id"]] = stories(EASTMAN, text(src, "na-Wigwam-Evenings", "28099.txt"), [
        ("The Buffalo and the Field-Mouse", "dakota-buffalo-mouse",
         "Charles A. Eastman (Ohiyesa), a Santee Dakota doctor and writer, and his wife Elaine Goodale Eastman "
         "retold the stories he heard as a boy, each told by an old storyteller on a winter evening; this is "
         "the first evening's story.",
         "Once upon a time, when the Field-Mouse was out gathering wild beans", "you will lose all in the end."),
    ], clean=lambda t: t.replace("_", ""))
    blackfoot = "The Blackfoot (Siksika, Kainai and Piikani) live in Alberta and Montana. "
    built[GRINNELL["id"]] = stories(GRINNELL, text(src, "na-Blackfoot-Lodge", "11547-8.txt"), [
        ("Old Man Makes the World", "blackfoot-old-man", blackfoot + "Old Man, Na'pi, is the Blackfoot "
         "creator and trickster." + WINTER,
         "All animals of the Plains at one time heard and knew him", "We, his children, have failed to obey his laws."),
        ("Scarface", "blackfoot-scarface", blackfoot + "This is the story of how the Blackfoot's Sun Dance, the "
         "Medicine Lodge, began. The Sun is a man, the Moon his wife, and Morning Star their son. The Sand Hills "
         "are where the shadows of the dead go.",
         "In the earliest times there was no war.", "their shadows had departed for the Sand Hills.",
         {"living": "the Blackfoot"}),
    ])
    wabanaki = ("Leland heard these stories from Passamaquoddy, Penobscot and Mi'kmaq storytellers in Maine and the "
                "Maritime provinces. Glooskap (Glooscap) is the culture hero of the Wabanaki peoples. ")
    built[LELAND["id"]] = stories(LELAND, text(src, "na-Algonquin-Legends", "6803.txt"), [
        ("Glooskap and the Great Bull-Frog", "wabanaki-glooskap-frog", wabanaki + "Leland calls the women "
         "\"squaws\", a word many Native people now find offensive.",
         "N'karnayoo, of old times, there was an Indian village", "to be washed into many lands over all the world.",
         {"flags": ["racial-slur"]}),
        ("Glooskap and the Baby", "wabanaki-glooskap-baby", wabanaki + "Wasis is the Penobscot word for a baby.",
         "Now it came to pass when Glooskap had conquered all his enemies",
         "Baby is alone the only invincible one."),
    ], clean=lambda t: t.replace("_", "").replace("N'karnayoo, of old times", "N'karnayoo, of old times"))
    ojibwe = ("Schoolcraft, an Indian agent at Sault Ste. Marie, learned these Ojibwe stories from the family of his "
              "wife, Jane Johnston Schoolcraft (Bamewawagezhikaquay), herself an Ojibwe writer.")
    built[SCHOOLCRAFT["id"]] = stories(SCHOOLCRAFT, text(src, "na-The-Myth-of-Hiawatha", "21620-8.txt"), [
        ("Mondawmin, or the Origin of Corn", "ojibwe-mondawmin", ojibwe + " A boy's first fast, alone in a lodge, "
         "was how an Ojibwe boy sought a guardian spirit.",
         "In times past, a poor Indian was living with his wife", "So corn came into the world."),
        ("The Boy Who Snared the Sun", "ojibwe-sun-catcher", ojibwe + " The dormouse may be a shrew or a vole.",
         "At the time when the animals reigned in the earth", "the blind woman."),
    ], clean=lambda t: t.replace("_", ""))
    navaho = text(src, "na-Navaho-Legends", "60165-8.txt")
    built[MATTHEWS["id"]] = stories(MATTHEWS, navaho, [
        ("The Twins Go to the House of the Sun", "dine-hero-twins",
         "The Diné (Navajo) live in the Southwest of the United States. Estsánatlehi, Changing Woman, and her "
         "sister Yolkaí Estsán, White Shell Woman, have each borne a son, and the boys set out to find their "
         "father, the Sun, Tsóhanoai, to ask for weapons against the giants who are killing the people. "
         "Spider Woman has taught them a prayer and given them a hoop of feathers from the living eagle. "
         "Washington Matthews, an army doctor, wrote this down from Diné singers in the 1880s.",
         "Next morning the boys got up before daybreak and stole away.",
         "streaks of lightning shot from every joint.", {"living": "the Diné"}),
    ], clean=lambda t: re.sub(r"^\d{3}\. ", "", t))
    eskimo = text(src, "na-The-Central-Eskimo", "42084-0.txt", enc="utf-8")
    built[BOAS["id"]] = stories(BOAS, eskimo, [
        ("Sedna and the Fulmar", "inuit-sedna",
         "Boas heard this from the Inuit of Baffin Island in 1883–84. Sedna lives at the bottom of the sea and "
         "rules over the sea animals; Adlivun is the land of the dead under the sea. An Inung is a person, and "
         "the Inuit are the people.",
         "Once upon a time there lived on a solitary shore an Inung", "of which Sedna is the mistress.",
         {"flags": ["mature-themes"], "living": "the Inuit"}),
    ], clean=lambda t: re.sub(r" \(_[^)]*_\)", "", t))
    hewitt = paragraphs(src / "mahabrain/sacred_obsidian_vault/nam/iro/irc/irc04.md")
    built[HEWITT["id"]] = [make_story(
        HEWITT, 1, "The Woman Who Fell from the Sky", run(hewitt, "There were, it seems, so it is said, man-beings",
                                                          "she customarily cared for the twins, the two children."),
        work_id="haudenosaunee-sky-woman", living="the Haudenosaunee",
        note="The Seneca version of the Haudenosaunee (Iroquois) creation, told to Hewitt by the Seneca chief John "
        "Armstrong in 1896 and translated word for word: man-beings are people, the Ancient-bodied is the sky "
        "woman's mother, and words in square brackets are Hewitt's. The story goes on with the long contest "
        "between the twins, the good Sapling and his brother Flint.")]
    voth = paragraphs(src / "mahabrain/sacred_obsidian_vault/nam/hopi/toth/toth002.md")
    built[VOTH["id"]] = [make_story(
        VOTH, 1, "The Origin Myth of the Hopi", run(voth, "A very long time ago there was nothing but water.",
                                                    "but they never did."),
        work_id="hopi-origin", living="the Hopi",
        note="The Hopi live on three mesas in northern Arizona. Voth, a Mennonite missionary, wrote down this "
        "story at Oraibi. Hurúing Wuhti is the deity of hard substances, such as shells and beads, and Kóhkang "
        "Wuhti is Spider Woman. A kiva is a room, partly underground, for ceremonies.")]
    index = load_index()
    for collection in (MOONEY, ZITKALA, EASTMAN, GRINNELL, LELAND, SCHOOLCRAFT, MATTHEWS, BOAS, HEWITT, VOTH):
        upsert_collection(index, collection, built[collection["id"]])
        report(built[collection["id"]])
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
