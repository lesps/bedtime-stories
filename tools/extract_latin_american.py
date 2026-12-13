#!/usr/bin/env python3
"""Myths of Mexico, Central America, the Caribbean and the Andes.

    git clone --depth 1 https://github.com/GITenberg/The-Myths-of-Mexico-Peru_53080.git src/spence-mexico
    git clone --depth 1 https://github.com/GITenberg/Latin-American-Mythology-The-Mythology-of-All-Races-Vol-11_58359.git src/alexander-latam
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/nam/inca
    python3 tools/extract_latin_american.py src

Lewis Spence's The Myths of Mexico and Peru (1913): his retelling of the Popol Vuh (the people of
wood, Vukub-Cakix, the earth-giants, the ball game in Xibalba and the Twins there, and the people of
maize and the first sunrise), Quetzalcoatl's
departure from Tollan (after Sahagún), the founding of Mexico, Huitzilopochtli's birth and the
coming of Manco Ccapac. Hartley Burr Alexander's Latin-American Mythology (1920): the Taíno origins,
from Fray Ramón Pané; the Mexica Fifth Sun and the bones from the underworld, from Sahagún and
Mendieta; the Muisca's Bochica and the flood of Bogotá, from Simón and Piedrahíta; the Akawaio
tree of all fruits, from Brett; Mani, from Couto de Magalhães; and the Amazon's
sun and moon, from Barbosa Rodrigues. From sacred-texts.com (the mahabrain mirror), in Clements R.
Markham's translations: Francisco de Ávila's narrative of Huarochirí (1608; Narratives of the Rites
and Laws of the Yncas, 1873), for Coniraya and the llama who warned of the flood, and Pedro Sarmiento
de Gamboa's History of the Incas (1572; Markham 1907), for Viracocha.

Spence's, Ávila's and Sarmiento's own commentary is left out where it sits between the tales:
Spence's comparisons with other mythologies between the Popol Vuh's books (the people of maize come
from its third book), his comparison of the houses of Xibalba with other hells, his opening
generalisation about "the American Indian" in "The Fooling of the Brethren", and his Tezcatlipoca tales between
Quetzalcoatl's drinking and his departure (the god's slaughters of the Toltecs); Ávila's lament after
the Coniraya tale and his refutation after the flood; Sarmiento's Cañari flood fable and his asides
(Pizarro's golden bench, his verdict on the "absurd fable"), and his description of Viracocha as a
white man in a robe like a priest's. Alexander's picture captions between paragraphs are left out,
and so is the version of the Mani story he gives first (Whiffen's, a seduction).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs as text_paragraphs, report  # noqa: E402
from sacred_texts import paragraphs, run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}


def book(cid, title, author, year, source, lang, contributor=None):
    return {"id": cid, "title": title, "author": author, "contributor": contributor, "firstPublished": year,
            "source": source, "originalLanguage": lang, **LICENSE}


SPENCE = book("spence-mexico-peru", "The Myths of Mexico and Peru", "Lewis Spence", 1913,
              "https://www.gutenberg.org/ebooks/53080", "nah")
ALEXANDER = book("alexander-latin-american", "Latin-American Mythology", "Hartley Burr Alexander", 1920,
                 "https://www.gutenberg.org/ebooks/58359", "es")
AVILA = book("avila-huarochiri", "The Errors, False Gods and Superstitions of the Indians of Huarochirí",
             "Francisco de Ávila", 1873, "https://sacred-texts.com/nam/inca/rly/rly3.htm", "es",
             "Translated by Clements R. Markham")
SARMIENTO = book("sarmiento-incas", "History of the Incas", "Pedro Sarmiento de Gamboa", 1907,
                 "https://sacred-texts.com/nam/inca/inca01.htm", "es", "Translated by Clements R. Markham")

GRAVE = ("The American Indian is grave and taciturn. If there is one thing he fears and dislikes more than another "
         "it is ridicule. To his austere and haughty spirit it appears as something derogatory to his dignity, a "
         "slur upon his manhood. ")
KICHE = ("The Popol Vuh, the Council Book of the K'iche' Maya of Guatemala, was written down in the K'iche' "
         "language in the 1550s; this is Spence's retelling of it. ")
MEXICA = "The Mexica (Aztecs) built their capital, Tenochtitlan, where Mexico City is now. "
LIVING_MAYA = {"living": "the K'iche' Maya"}

# (title, workId, note, [(start, end), ...], options)
SPENCE_STORIES = [
    ("The People of Wood", "kiche-wooden-people", KICHE + "Hurakan is the god of the wind, and Gucumatz the "
     "feathered serpent; Xpiyacoc and Xmucane are the grandfather and grandmother of the gods.",
     [("The beginning of this interesting book is taken up", "the little monkeys which dwell in the woods.")],
     LIVING_MAYA),
    ("Vukub-Cakix, the Great Macaw", "kiche-seven-macaw", KICHE + "Vukub-Cakix means Seven Macaw; Hun-Apu and "
     "Xbalanque are the Hero Twins.",
     [("Ere the earth was quite recovered from the wrathful flood", "feeling that their mission had been accomplished.")],
     {}),
    ("The Earth-Giants", "kiche-earth-giants", KICHE + "Zipacna and Cabrakan are Vukub-Cakix's sons; Cabrakan "
     "means Earthquake.",
     [("But in reality it was only partially accomplished", "whom Hun-Apu and Xbalanque had been sent to destroy.")],
     {}),
    ("The Ball Game and the Princess of Xibalba", "kiche-xquiq", KICHE + "Xibalba is the underworld, and Hun-Came "
     "and Vukub-Came are its lords. Hunhun-Apu and Vukub-Hunapu will be the Hero Twins' father and uncle; the ball "
     "game was played with a heavy rubber ball, kept in the air with the hips.",
     [("On one occasion Hunhun-Apu and Vukub-Hunapu played a game of", "the central figures of the first book.")],
     {}),
    ("The Hero Twins in Xibalba", "kiche-xibalba", KICHE + "In Spence it is the Twins' father and uncle who "
     "become the sun and the moon; most readings of the Popol Vuh today give that honour to the Twins themselves.",
     [("But the divine children were both noisy and mischievous.", "and with this apotheosis the second book ends.")],
     LIVING_MAYA),
    ("The People of Maize and the First Sunrise", "kiche-maize-people", KICHE + "Spence tells this from the "
     "Popol Vuh's third book, after the Hero Twins. Tulan-Zuiva means the Seven Caves; Tohil, Avilix and Hacavitz "
     "are the gods of the first K'iche' families.",
     [("The opening of the third book finds the gods", "Then arose the first Kiche town, or permanent dwelling-place.")],
     LIVING_MAYA),
    ("Quetzalcoatl Leaves Tollan", "mexica-quetzalcoatl-tollan", "Quetzalcoatl, the feathered serpent, was the "
     "god-king of the Toltecs in their city of Tollan (Tula), long before the Mexica came, and Tezcatlipoca, the "
     "smoking mirror, was his rival. Spence follows the Spanish friar Bernardino de Sahagún, who wrote down what "
     "the Mexica told him; the other tricks Tezcatlipoca played on the Toltecs, which come in between, are left "
     "out. Pulque is a drink made from the maguey plant.",
     [("In the days of Quetzalcoatl there was abundance", "was as wax in the hands of his adversary."),
      ("The Toltecs were so tormented by the enchantments", "was wafted away toward the land of Tlapallan.")], {}),
    ("The Founding of Mexico", "mexica-tenochtitlan", MEXICA + "Huitzilopochtli was their god of war and of the "
     "sun, and the eagle on the cactus is on the flag of Mexico today.",
     [("At the period of the conquest of Mexico by Cortés", "the metropolis of Mexico-Tenochtitlan.")], {}),
    ("The Birth of Huitzilopochtli", "mexica-huitzilopochtli", MEXICA + "Coatepec, the Serpent Mountain, is where "
     "the Mexica said their god was born; the Centzonuitznaua, the Four Hundred Southerners, are his brothers, and "
     "Coyolxauhqui is his sister.",
     [("Huitzilopochtli occupied in the Aztec pantheon a place similar",
       "where they surrendered to Huitzilopochtli and gave up their arms.")], {"flags": ["mature-themes"]}),
    ("The Coming of Manco Ccapac", "inca-manco-capac", "The Inca ruled the Andes from their capital, Cuzco, in "
     "Peru, and Manco Ccapac (Manco Cápac) was the first Inca. Lake Titicaca is high in the Andes, between Peru "
     "and Bolivia.",
     [("Peruvian myth has its Quetzalcoatl in Manco Ccapac", "like the Eden of Genesis.")], {}),
]

ALEXANDER_STORIES = [
    ("The Caves, the Gourd and the Sea", "taino-origins", "The Taíno lived on the islands of the Caribbean when "
     "Columbus came. Fray Ramón Pané lived among them on Hispaniola, the island of Haiti and the Dominican "
     "Republic, and wrote down their beliefs in 1498; Alexander gives his account. Zemis are sacred figures, a "
     "calabash is a gourd, and cassava bread is made from manioc.",
     [("The earliest Indians appeared, according to the legend", "and bred up the tortoise.\"")],
     {"flags": ["mature-themes"]}),
    ("The Fifth Sun", "mexica-fifth-sun", MEXICA + "Teotihuacan, the City of the Gods, is the great ruined city of "
     "pyramids near Mexico City. Quetzalcoatl is the feathered serpent, here the god of the wind; the Mexica said "
     "that the world had had four suns before this one. Alexander follows the friar Bernardino de Sahagún.",
     [("According to Sahagun's fragmentary accounts", "first, the sun, and afterward the moon.")], {}),
    ("The Bones from the Underworld", "mexica-bones", MEXICA + "Mictlantecutli is the lord of Mictlan, the land of "
     "the dead, and Xolotl is the dog-headed god. The friar Gerónimo de Mendieta wrote this down in the 1590s.",
     [("A complete version of the same myth is given by Mendieta",
       "they were assigned as servants to the several gods.")], {}),
    ("Bochica and the Flood of Bogotá", "muisca-bochica", "The Muisca, whom the Spanish called the Chibcha, "
     "lived in the high valleys around Bogotá, in what is now Colombia. Alexander follows the friar Pedro Simón "
     "(1620s) and the bishop Lucas Fernández de Piedrahíta (1688). Chiminizagagua, the Messenger of "
     "Chiminigagua (the creator, the giver of light), is another name for Bochica; Chibchachum is the god who looked after the people of Bogotá, and Chuchaviva is the rainbow. The "
     "Tequendama Falls are where the Bogotá River drops off the high plain. Alexander's comments between the "
     "parts of the story are left out.",
     [("Like the other civilized American nations the Chibcha preserved", "the victims of snake-bite"),
      ("A curious episode follows the departure of the culture hero.", "changed his wife Chia into the Moon"),
      ("Chibchachum, the tutelary of the natives of Bogotá", "\"one of the wonders of the world.\"")], {}),
    ("Sigu and the Tree of All Fruits", "akawaio-tree", "The Akawaio live in the forests of Guyana, Venezuela and "
     "Brazil, and Alexander quotes the missionary William Henry Brett, who heard this from them. The acouri is an "
     "agouti, a forest rodent; the arauta is the howler monkey. The Danaïdes, in Greek myth, were made to fill a "
     "jar with holes in it.",
     [("The Ackawoi make their Makonaima the creator", "Thus the world became what it is.")], {}),
    ("Mani and the Manioc", "tupi-mani", "The Tupi lived along the coast and rivers of Brazil, and José Vieira "
     "Couto de Magalhães wrote this down in 1876. Manioc, or cassava, is a root that much of South America "
     "lives on.",
     [("The more elaborate version of Couto de Magalhães", "thence called Mani-oka, \"House of Mani.\"")], {}),
    ("The Sun, the Moon and the Amazon", "tupi-sun-moon-amazon", "João Barbosa Rodrigues heard this along the "
     "Amazon, in Nheengatu, the Tupi language spoken there; the Amazon's tide runs far upriver from the sea.",
     [("Many years ago the Moon would become the bride", "half a year outward, half a year inward.")], {}),
]

AVILA_STORIES = [
    ("Coniraya and Cavillaca", "huarochiri-coniraya", "Francisco de Ávila, a Spanish priest sent to stamp out the "
     "old religion of Huarochirí, in the mountains above Lima, had the people's sacred stories written down in "
     "Quechua; Markham translated his Spanish account of them (1608). Huacas are holy beings, places and things; "
     "Coniraya Viracocha is the creator, Cavillaca a goddess, and Pachacamac a great god whose shrine is on the "
     "coast near Lima. A lucma (lúcuma) is a fruit.",
     [("They say that in most ancient times the Coniraya", "The end of this huaca will be related presently.")],
     {"flags": ["mature-themes"]}),
    ("The Llama Who Warned of the Flood", "huarochiri-flood", "From Francisco de Ávila's account of the sacred "
     "stories of Huarochirí, in the mountains above Lima (1608), in Markham's translation. A choclo is an ear of "
     "maize.",
     [("They relate that there was nearly an end to the world", "descend all the people who now exist.")], {}),
]

SARMIENTO_STORIES = [
    ("Viracocha Makes the World", "inca-viracocha", "Pedro Sarmiento de Gamboa wrote his history in Cuzco in 1572, "
     "from what the Inca nobles told him. Viracocha is the creator; Titicaca is the great lake high in the Andes, "
     "and Tiahuanacu (Tiwanaku) the ruined city near it. His asides are left out.",
     [("THE NATIVES OF THIS LAND affirm that in the beginning", "which are 60 leagues from Cuzco."),
      ("IT IS RELATED that everything was destroyed", "multiplying to form the nations which are to-day in Peru."),
      ("Besides this they tell of a strange event", "It is in the Collao."),
      ("Returning to the subject of the fable, Viracocha continued", "finally saw that it was false, and ridiculed them.")],
     {}),
]


def drop(blocks, *starts):
    return [b for b in blocks if not b["text"].startswith(starts)]


def build(collection, paras, table, fixes=()):
    stories = []
    for title, wid, note, spans, opts in table:
        blocks = drop([b for a, z in spans for b in run(paras, a, z)], "These various houses in which the brothers",
                      "Antillean stone ring")
        for b in blocks:
            b["text"] = b["text"].replace(GRAVE, "")
            for old, new in fixes:
                b["text"] = b["text"].replace(old, new)
        stories.append(make_story(collection, len(stories) + 1, title, blocks, work_id=wid, note=note, **opts))
    return stories


def main(src):
    src = Path(src)
    spence = text_paragraphs((src / "spence-mexico/53080-8.txt").read_text(encoding="latin-1"), headings=True)
    alexander = text_paragraphs((src / "alexander-latam/58359-0.txt").read_text(encoding="utf-8"))
    inca = src / "mahabrain/sacred_obsidian_vault/nam/inca"
    avila = paragraphs(inca / "rly/rly3.md")
    sarmiento = paragraphs(inca / "inca01.md")
    books = [
        (SPENCE, build(SPENCE, spence, SPENCE_STORIES, [(" (See Mictlan, pp. 95, 96.)", "")])),
        # Two Bochica passages are cut where Alexander's own comment begins mid-sentence.
        (ALEXANDER, build(ALEXANDER, alexander, ALEXANDER_STORIES, [("victims of snake-bite", "victims of snake-bite."),
                                                                    ("Chia into the Moon", "Chia into the Moon.")])),
        # Markham's footnote numbers sit in the running text.
        (AVILA, build(AVILA, avila, AVILA_STORIES, [("filthy.\"1", "filthy.\""), ("alquenti,2", "alquenti,"),
                                                     ("Spanish),3", "Spanish),"), ("Urxayhuachac.4", "Urxayhuachac."),
                                                     ("parish6", "parish"), ("supporl", "support"), ("thns", "thus"),
                                                     ("Caviliaca", "Cavillaca"), ("splendour illuminated the whole "
                                                      "country, Yet", "splendour illuminated the whole country. Yet")])),
        (SARMIENTO, build(SARMIENTO, sarmiento, SARMIENTO_STORIES, [("THE NATIVES OF THIS LAND", "The natives of this land"),
                                                                    ("IT IS RELATED", "It is related"),
                                                                    ("on returning to their but", "on returning to their hut")])),
    ]
    index = load_index()
    for collection, stories in books:
        upsert_collection(index, collection, stories)
        report(stories)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
