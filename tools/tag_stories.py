#!/usr/bin/env python3
"""Generates public/compendium/tags.json: culture and theme tags for every story.

Cultures come from the collection, refined by each story's `origin` (Lang's Blue Fairy Book mixes
French, Norwegian, German, Arabian Nights and other sources) or set per story in STORY_CULTURE.
Cultures are grouped into REGIONS.

Themes are one list in two groups: kinds of story (how the world began, tricksters, love
stories…) and what the stories are about (animals, magic, family…). Most themes come from
vocabulary scoring over the full text and title, collection rules, and the OVERRIDES table below,
which records hand-review decisions. The kinds that vocabulary can't judge (HAND_ONLY) come only
from the hand tables HAND_THEMES and STORY_THEMES, and every listed myth must be in one of them.
Like the content flags, this is an editorial first pass.

Run from the repo root: python3 tools/tag_stories.py
"""
import json
import re
from pathlib import Path

ROOT = Path("public/compendium")
W = r"\b(?:{})\b"

CULTURES = [
    ("greek", "Ancient Greek"),
    ("roman", "Ancient Roman"),
    ("etruscan", "Etruscan"),
    ("norse", "Old Norse"),
    ("german", "German"),
    ("swiss", "Swiss"),
    ("danish", "Danish"),
    ("french", "French"),
    ("norwegian", "Norwegian"),
    ("english", "English"),
    ("scottish", "Scottish"),
    ("irish", "Irish"),
    ("welsh", "Welsh"),
    ("manx", "Manx"),
    ("breton", "Breton"),
    ("arthurian", "Arthurian"),
    ("arabian", "Arabian Nights"),
    ("turkish", "Turkish"),
    ("finnish", "Finnish"),
    ("estonian", "Estonian"),
    ("sami", "Sámi"),
    ("lithuanian", "Lithuanian"),
    ("russian", "Russian"),
    ("polish", "Polish"),
    ("czech", "Czech"),
    ("serbian", "Serbian"),
    ("romanian", "Romanian"),
    ("albanian", "Albanian"),
    ("hungarian", "Hungarian"),
    ("circassian", "Circassian"),
    ("georgian", "Georgian"),
    ("basque", "Basque"),
    ("egyptian", "Ancient Egyptian"),
    ("mesopotamian", "Mesopotamian"),
    ("hittite", "Hittite and Hurrian"),
    ("canaanite", "Canaanite"),
    ("hebrew", "Hebrew Bible"),
    ("jewish", "Jewish"),
    ("christian", "Christian"),
    ("islamic", "Islamic"),
    ("persian", "Persian"),
    ("armenian", "Armenian"),
    ("hindu", "Hindu"),
    ("tamil", "Tamil"),
    ("buddhist", "Buddhist"),
    ("jain", "Jain"),
    ("sikh", "Sikh"),
    ("japanese", "Japanese"),
    ("sinhalese", "Sinhalese"),
    ("nepalese", "Nepalese"),
    ("tibetan", "Tibetan"),
    ("turkic", "Turkic"),
    ("kyrgyz", "Kyrgyz"),
    ("mongol", "Mongol"),
    ("altai", "Altai"),
    ("chinese", "Chinese"),
    ("ainu", "Ainu"),
    ("ryukyuan", "Ryukyuan"),
    ("korean", "Korean"),
    ("chukchi", "Chukchi"),
    ("vietnamese", "Vietnamese"),
    ("filipino", "Filipino"),
    ("indonesian", "Indonesian"),
    ("malay", "Malay"),
    ("thai", "Thai"),
    ("lao", "Lao"),
    ("khmer", "Khmer"),
    ("efik", "Efik and Ibibio"),
    ("hausa", "Hausa"),
    ("yoruba", "Yoruba"),
    ("akan", "Akan"),
    ("fon", "Fon"),
    ("mande", "Mande"),
    ("kikuyu", "Kikuyu"),
    ("maasai", "Maasai"),
    ("ganda", "Ganda"),
    ("nyanga", "Nyanga"),
    ("swahili", "Swahili"),
    ("ethiopian", "Ethiopian"),
    ("malagasy", "Malagasy"),
    ("zulu", "Zulu"),
    ("xhosa", "Xhosa"),
    ("sotho", "Sotho"),
    ("san", "San"),
    ("khoekhoe", "Khoekhoe"),
    ("jamaican", "Jamaican"),
    ("african-american", "African American"),
    ("haitian", "Haitian"),
    ("afro-brazilian", "Afro-Brazilian"),
    ("cherokee", "Cherokee"),
    ("dakota", "Dakota"),
    ("blackfoot", "Blackfoot"),
    ("wabanaki", "Wabanaki"),
    ("ojibwe", "Ojibwe"),
    ("dine", "Diné (Navajo)"),
    ("inuit", "Inuit"),
    ("haudenosaunee", "Haudenosaunee"),
    ("hopi", "Hopi"),
    ("haida", "Haida"),
    ("karuk", "Karuk"),
    ("quileute", "Quileute"),
    ("pawnee", "Pawnee"),
    ("kiowa", "Kiowa"),
    ("zuni", "Zuni"),
    ("kiche", "K'iche' Maya"),
    ("mexica", "Mexica (Aztec)"),
    ("mexican", "Mexican"),
    ("taino", "Taíno"),
    ("inca", "Inca"),
    ("huarochiri", "Huarochirí"),
    ("quechua-aymara", "Quechua and Aymara"),
    ("akawaio", "Akawaio"),
    ("tupi", "Tupi"),
    ("satere-mawe", "Sateré-Mawé"),
    ("mapuche", "Mapuche"),
    ("muisca", "Muisca"),
    ("maori", "Māori"),
    ("hawaiian", "Hawaiian"),
    ("samoan", "Samoan"),
    ("tahitian", "Tahitian"),
    ("rapanui", "Rapa Nui"),
    ("yuwaalaraay", "Yuwaalaraay (Euahlayi)"),
    ("gunai", "Gunai (Kurnai)"),
    ("banks-islands", "Banks Islands (Vanuatu)"),
    ("tolai", "Tolai"),
    ("fijian", "Fijian"),
    ("kiribati", "I-Kiribati"),
    ("carolinian", "Carolinian"),
]

# Regions group the cultures for browsing. Every culture is in exactly one (integrity test).
REGIONS = [
    ("greece-rome", "Greece and Rome", "greek roman etruscan"),
    ("britain-ireland", "Britain, Ireland and Brittany", "english scottish irish welsh manx breton arthurian"),
    ("northern-europe", "Northern Europe and the Baltic", "norse danish norwegian finnish estonian sami lithuanian"),
    ("western-central-europe", "Western and Central Europe", "german swiss french basque polish czech hungarian"),
    ("eastern-europe", "Eastern Europe and the Caucasus",
     "russian serbian romanian albanian circassian georgian armenian"),
    ("egypt-near-east", "Ancient Egypt and the Near East", "egyptian mesopotamian hittite canaanite"),
    ("bible-quran", "Bible and Qur'an stories", "hebrew jewish christian islamic"),
    ("persia-central-asia", "Persia, Arabia and Central Asia", "persian arabian turkish turkic kyrgyz mongol altai"),
    ("south-asia", "South Asia and the Himalaya", "hindu tamil buddhist jain sikh sinhalese nepalese tibetan"),
    ("east-asia", "East Asia", "chinese japanese ainu ryukyuan korean chukchi"),
    ("southeast-asia", "Southeast Asia", "vietnamese filipino indonesian malay thai lao khmer"),
    ("africa", "Africa and the diaspora",
     "efik hausa yoruba akan fon mande kikuyu maasai ganda nyanga swahili ethiopian malagasy zulu xhosa "
     "sotho san khoekhoe jamaican african-american haitian afro-brazilian"),
    ("north-america", "North America",
     "cherokee dakota blackfoot wabanaki ojibwe dine inuit haudenosaunee hopi haida karuk quileute pawnee kiowa zuni"),
    ("latin-america", "Mexico, Central and South America",
     "kiche mexica mexican taino inca huarochiri quechua-aymara akawaio tupi satere-mawe mapuche muisca"),
    ("pacific", "Pacific and Australia",
     "maori hawaiian samoan tahitian rapanui yuwaalaraay gunai banks-islands tolai fijian kiribati carolinian"),
]
REGION_OF = {c: r for r, _, cs in REGIONS for c in cs.split()}

# The fairy-tale and fable books the app started with; every other collection is the mythology
# shelf, whose stories a region page lists first.
TALE_COLLECTIONS = {
    "aesop", "grimm", "andersen", "andersen-27200", "lang-blue", "jacobs-english", "kipling-justso",
    "potter", "grimm-hunt", "japan-ozaki", "japan-james", "busch-max-maurice",
}

# One list of themes, in two groups. The kinds of story come first, in this order; the browse page
# and the reader keep it, and sort the other group by size.
THEME_GROUPS = [("kinds", "Kinds of story"), ("about", "What they’re about")]
THEMES = [
    ("creation", "How the world began", "kinds"),
    ("why", "Why things are as they are", "kinds"),
    ("sky", "Sun, moon and stars", "kinds"),
    ("gifts", "Fire, food and gifts", "kinds"),
    ("heroes", "Heroes and great deeds", "kinds"),
    ("tricksters", "Tricksters & clever escapes", "kinds"),
    ("quests", "Journeys & quests", "kinds"),
    ("land-of-the-dead", "Journeys to the land of the dead", "kinds"),
    ("transformations", "Transformations", "kinds"),
    ("founders", "Founders and first kings", "kinds"),
    ("love", "Love stories", "kinds"),
    ("legends", "Faith & sacred stories", "kinds"),
    ("fables", "Fables with a moral", "kinds"),
    ("wishes", "Wishes & bargains", "kinds"),
    ("kindness", "Kindness rewarded", "kinds"),
    ("greed-pride", "Greed & pride punished", "kinds"),
    ("fools", "Fools & silly folk", "kinds"),
    ("animals", "Animals", "about"),
    ("royalty", "Kings, queens & castles", "about"),
    ("magic", "Magic & enchantment", "about"),
    ("monsters", "Giants, witches & monsters", "about"),
    ("family", "Brothers, sisters & family", "about"),
    ("underdogs", "Youngest & underdogs", "about"),
    ("ghosts", "Ghosts & spirits", "about"),
    ("gentle", "Gentle & cosy", "about"),
]
THEME_ORDER = [t for t, _, _ in THEMES]

COLLECTION_CULTURE = {
    "aesop": "greek",
    "grimm": "german",
    "grimm-hunt": "german",
    "busch-max-maurice": "german",
    "andersen": "danish",
    "andersen-27200": "danish",
    "jacobs-english": "english",
    "potter": "english",
    "kipling-justso": "english",
    "japan-ozaki": "japanese",
    "japan-james": "japanese",
    "hawthorne-tanglewood": "greek",
    "myths-greek": "greek",
    "bulfinch-fable": "greek",
    "kingsley-heroes": "greek",
    "hesiod-hymns": "greek",
    "church-virgil": "roman",
    "church-livy": "roman",
    "macaulay-lays": "roman",
    "myths-roman": "roman",
    "greek-sources": "greek",
    "latin-sources": "roman",
    "thorpe-elder-edda": "norse",
    "blackwell-prose-edda": "norse",
    "lang-red": "norse",
    "norse-sources": "norse",
    "myths-norse": "norse",
    "baldwin-siegfried": "german",
    "browning-pied-piper": "german",
    "german-sources": "german",
    "myths-german": "german",
    "baldwin-fifty-famous": "english",
    "bulfinch-chivalry": "english",
    "pyle-robin-hood": "english",
    "marshall-english-literature": "english",
    "quiller-couch-cornwall": "english",
    "myths-english": "english",
    "joyce-celtic-romances": "irish",
    "stephens-irish-fairy-tales": "irish",
    "hull-cuchulain": "irish",
    "yeats-irish-folk": "irish",
    "myths-irish": "irish",
    "guest-mabinogion": "welsh",
    "jacobs-celtic": "welsh",
    "myths-welsh": "welsh",
    "grierson-scottish": "scottish",
    "morrison-manx": "manx",
    "myths-celtic": "scottish",
    # Only the Arthurian tales are taken from Lang's Book of Romance and Geoffrey so far.
    "lang-romance": "arthurian",
    "geoffrey-british-history": "arthurian",
    "myths-arthurian": "arthurian",
    "eivind-finnish": "finnish",
    "kirby-esthonia": "estonian",
    "myths-finnic": "finnish",
    "myths-baltic": "lithuanian",
    "ralston-russian": "russian",
    "curtin-russian": "russian",
    "magnus-russian": "russian",
    "myths-russian": "russian",
    "lutzow-prague": "czech",
    "petrovitch-serbian": "serbian",
    "myths-west-slavic": "polish",
    "myths-balkan": "serbian",
    "hungarian-sources": "hungarian",
    "myths-hungarian": "hungarian",
    "myths-caucasus": "circassian",
    "webster-basque": "basque",
    "myths-basque": "basque",
    "budge-legends": "egyptian",
    "budge-book-of-the-dead": "egyptian",
    "spence-egypt": "egyptian",
    "petrie-egyptian": "egyptian",
    "macaulay-herodotus": "egyptian",
    "myths-egyptian": "egyptian",
    "budge-babylonian-creation": "mesopotamian",
    "budge-gilgamish": "mesopotamian",
    "mackenzie-babylonia": "mesopotamian",
    "jastrow-babylonia": "mesopotamian",
    "myths-mesopotamian": "mesopotamian",
    "myths-hittite-canaanite": "hittite",
    "smith-achilles-tatius": "canaanite",
    "jps-1917": "hebrew",
    "hebrew-bible": "hebrew",
    "ginzberg-legends": "jewish",
    "friedlander-jewish": "jewish",
    "landa-jewish": "jewish",
    "jewish-legends": "jewish",
    "asv-1901": "christian",
    "baring-gould-myths": "christian",
    "christian-stories": "christian",
    "pickthall-koran": "islamic",
    "quran-stories": "islamic",
    "zimmern-kings": "persian",
    "darmesteter-avesta": "persian",
    "myths-persian": "persian",
    "myths-armenian": "armenian",
    "ganguli-mahabharata": "hindu",
    "dutt-vishnu-purana": "hindu",
    "dutt-ramayana": "hindu",
    "bharati-krishna": "hindu",
    "rc-dutt-ramayana": "hindu",
    "myths-hindu": "hindu",
    "myths-tamil": "tamil",
    "cowell-jataka": "buddhist",
    "rhys-davids-birth-stories": "buddhist",
    "carus-gospel-of-buddha": "buddhist",
    "myths-buddhist": "buddhist",
    "jacobi-jaina-sutras": "jain",
    "myths-jain": "jain",
    "macauliffe-sikh-religion": "sikh",
    "myths-sikh": "sikh",
    "hamilton-nepal": "nepalese",
    "myths-sri-lanka": "sinhalese",
    "myths-tibet-nepal": "tibetan",
    "myths-turkic-mongol": "turkic",
    "werner-china": "chinese",
    "wilhelm-chinese": "chinese",
    "chinese-sources": "chinese",
    "myths-chinese": "chinese",
    "chamberlain-kojiki": "japanese",
    "bogoras-chukchee": "chukchi",
    "myths-japanese": "japanese",
    "ainu-sources": "ainu",
    "ryukyuan-sources": "ryukyuan",
    "korean-sources": "korean",
    "myths-korean": "korean",
    "vietnamese-sources": "vietnamese",
    "myths-vietnamese": "vietnamese",
    "fansler-filipino": "filipino",
    "myths-filipino": "filipino",
    "fleeson-laos": "thai",
    "myths-southeast-asia": "thai",
    "myths-indonesian-malay": "indonesian",
    "dayrell-nigeria": "efik",
    "rattray-hausa": "hausa",
    "ellis-yoruba": "yoruba",
    "callaway-amazulu": "zulu",
    "theal-xhosa": "xhosa",
    "bleek-lloyd-bushman": "san",
    "bleek-reynard": "khoekhoe",
    "budge-kebra-nagast": "ethiopian",
    "jekyll-jamaica": "jamaican",
    "myths-african": "akan",
    "myths-african-diaspora": "jamaican",
    "mooney-cherokee": "cherokee",
    "zitkala-sa-legends": "dakota",
    "eastman-wigwam": "dakota",
    "grinnell-blackfoot": "blackfoot",
    "leland-algonquin": "wabanaki",
    "schoolcraft-hiawatha": "ojibwe",
    "matthews-navaho": "dine",
    "boas-central-eskimo": "inuit",
    "hewitt-iroquoian": "haudenosaunee",
    "voth-hopi": "hopi",
    "cushing-zuni": "zuni",
    "myths-north-american": "cherokee",
    "spence-mexico-peru": "kiche",
    "alexander-latin-american": "mexica",
    "avila-huarochiri": "huarochiri",
    "sarmiento-incas": "inca",
    "myths-mesoamerican": "kiche",
    "myths-andean": "inca",
    "myths-south-american": "tupi",
    "grey-polynesian": "maori",
    "liliuokalani-kumulipo": "hawaiian",
    "westervelt-maui": "hawaiian",
    "westervelt-volcanoes": "hawaiian",
    "thrum-hawaiian": "hawaiian",
    "pratt-samoan-creation": "samoan",
    "thomson-easter-island": "rapanui",
    "myths-polynesian": "maori",
    "parker-australian": "yuwaalaraay",
    "myths-australian": "yuwaalaraay",
    "myths-melanesian-micronesian": "banks-islands",
}

# Stories whose culture differs from their collection's: Bulfinch's Roman sections, the
# Etruscan Tages, known only from Roman writers, the Manx and Breton retellings in `myths-celtic`,
# the Estonian and Sámi ones in `myths-finnic`, the Czech one in `myths-west-slavic`, and the
# Romanian and Albanian ones in `myths-balkan`, and the Georgian one in `myths-caucasus`.
STORY_CULTURE = {
    "myths-hittite-canaanite--baal-and-the-sea": "canaanite",
    "myths-hittite-canaanite--the-dog-who-found-the-purple-dye": "canaanite",
    "latin-sources--tages": "etruscan",
    "myths-roman--tages-the-child-from-the-furrow": "etruscan",
    "bulfinch-fable--the-roman-gods": "roman",
    "bulfinch-fable--vertumnus-and-pomona": "roman",
    "bulfinch-fable--cupid-and-psyche": "roman",
    "bulfinch-fable--the-sibyl": "roman",
    "baldwin-fifty-famous--the-story-of-william-tell": "swiss",
    "baldwin-fifty-famous--arnold-winkelried": "swiss",
    "latin-sources--saint-george-and-the-dragon": "english",
    "thorpe-elder-edda--the-lay-of-volund": "norse",
    "myths-celtic--the-making-of-mann": "manx",
    "myths-celtic--saint-patrick-and-manannans-mist": "manx",
    "myths-celtic--the-drowned-city-of-ys": "breton",
    "myths-finnic--linda-and-the-hill-of-tallinn": "estonian",
    "myths-west-slavic--libuse-and-the-founding-of-prague": "czech",
    "myths-balkan--master-manole": "romanian",
    "myths-balkan--mujo-and-the-mountain-fairies": "albanian",
    "myths-caucasus--amirani": "georgian",
    "myths-finnic--how-kalevipoeg-became-king": "estonian",
    "myths-finnic--kalevipoeg-at-the-gates": "estonian",
    "myths-finnic--the-son-of-the-sun": "sami",
    "myths-tibet-nepal--manjushri-and-the-lake-of-nepal": "nepalese",
    "myths-turkic-mongol--young-manas": "kyrgyz",
    "myths-turkic-mongol--the-blue-wolf-and-the-fallow-doe": "mongol",
    "myths-turkic-mongol--the-horse-head-fiddle": "mongol",
    "myths-turkic-mongol--ulgen-and-erlik": "altai",
    "myths-southeast-asia--khun-borom-and-the-great-gourd": "lao",
    "myths-southeast-asia--preah-thong-and-the-naga-princess": "khmer",
    "myths-indonesian-malay--sang-kancil-and-the-crocodiles": "malay",
    "myths-indonesian-malay--the-princess-of-mount-ledang": "malay",
    "myths-african--why-the-sun-and-moon-live-in-the-sky": "efik",
    "myths-african--the-lightning-and-the-thunder": "efik",
    "myths-african--why-the-moon-grows-and-shrinks": "efik",
    "myths-african--a-man-among-men": "hausa",
    "myths-african--shango-and-the-fire-charm": "yoruba",
    "myths-african--the-children-who-threw-the-sun-into-the-sky": "san",
    "myths-african--the-moon-and-the-hare": "khoekhoe",
    "myths-african--why-the-jackal-has-a-black-back": "khoekhoe",
    "myths-african--makeda-queen-of-sheba": "ethiopian",
    "myths-african--obatala-makes-the-earth": "yoruba",
    "myths-african--eshus-hat": "yoruba",
    "myths-african--mawu-lisa-and-the-rainbow-serpent": "fon",
    "myths-african--bayajidda-and-the-snake-of-daura": "hausa",
    "myths-african--sundiata-the-lion-king": "mande",
    "myths-african--gikuyu-and-mumbi": "kikuyu",
    "myths-african--enkai-and-the-cattle": "maasai",
    "myths-african--kintu-and-nambi": "ganda",
    "myths-african--mwindo": "nyanga",
    "myths-african--liongo-the-poet-warrior": "swahili",
    "myths-african--the-banana-and-the-moon": "malagasy",
    "myths-african--litaolane-and-the-monster": "sotho",
    "myths-african-diaspora--brer-rabbit-and-the-tar-baby": "african-american",
    "myths-african-diaspora--bouki-and-malice": "haitian",
    "myths-african-diaspora--yemanja-mother-of-the-sea": "afro-brazilian",
    "myths-north-american--glooskap-and-the-great-bull-frog": "wabanaki",
    "myths-north-american--mondawmin": "ojibwe",
    "myths-north-american--the-boy-who-snared-the-sun": "ojibwe",
    "myths-north-american--sedna-mother-of-the-sea": "inuit",
    "myths-north-american--spider-woman-and-the-first-people": "hopi",
    "myths-north-american--sky-woman": "haudenosaunee",
    "myths-north-american--the-peacemaker": "haudenosaunee",
    "myths-north-american--raven-steals-the-light": "haida",
    "myths-north-american--coyote-steals-fire": "karuk",
    "myths-north-american--thunderbird-and-whale": "quileute",
    "myths-north-american--morning-star-and-evening-star": "pawnee",
    "myths-north-american--the-seven-sisters-and-the-rock-tower": "kiowa",
    "spence-mexico-peru--quetzalcoatl-leaves-tollan": "mexica",
    "spence-mexico-peru--the-founding-of-mexico": "mexica",
    "spence-mexico-peru--the-birth-of-huitzilopochtli": "mexica",
    "spence-mexico-peru--the-coming-of-manco-ccapac": "inca",
    "alexander-latin-american--the-caves-the-gourd-and-the-sea": "taino",
    "alexander-latin-american--sigu-and-the-tree-of-all-fruits": "akawaio",
    "alexander-latin-american--mani-and-the-manioc": "tupi",
    "alexander-latin-american--the-sun-the-moon-and-the-amazon": "tupi",
    "myths-mesoamerican--the-fifth-sun": "mexica",
    "myths-mesoamerican--the-bones-from-the-underworld": "mexica",
    "myths-mesoamerican--quetzalcoatl-and-the-mountain-of-food": "mexica",
    "myths-mesoamerican--quetzalcoatl-leaves-tollan": "mexica",
    "myths-mesoamerican--the-birth-of-huitzilopochtli": "mexica",
    "myths-mesoamerican--the-eagle-on-the-cactus": "mexica",
    "myths-mesoamerican--the-volcanoes": "mexican",
    "myths-andean--coniraya-and-cavillaca": "huarochiri",
    "myths-andean--the-llama-who-warned-of-the-flood": "huarochiri",
    "myths-andean--pachamama": "quechua-aymara",
    "myths-andean--bochica-and-the-flood": "muisca",
    "alexander-latin-american--bochica-and-the-flood-of-bogota": "muisca",
    "myths-south-american--the-caves-the-gourd-and-the-sea": "taino",
    "myths-south-american--sigu-and-the-tree-of-all-fruits": "akawaio",
    "myths-south-american--the-guarana-eyes": "satere-mawe",
    "myths-south-american--trentren-and-caicai": "mapuche",
    "myths-north-american--the-zuni-emergence": "zuni",
    "westervelt-maui--sina-and-the-eel": "samoan",
    "myths-polynesian--tangaloa-and-the-rock": "samoan",
    "myths-polynesian--the-kumulipo": "hawaiian",
    "myths-polynesian--how-pele-came-to-hawaii": "hawaiian",
    "myths-polynesian--pele-and-the-snow-goddess": "hawaiian",
    "myths-polynesian--hina-the-woman-in-the-moon": "hawaiian",
    "myths-polynesian--pi-and-the-menehunes": "hawaiian",
    "myths-polynesian--hotu-matua": "rapanui",
    "myths-polynesian--the-birdman-race": "rapanui",
    "myths-polynesian--taaroa": "tahitian",
    "myths-australian--tiddalik": "gunai",
    "myths-melanesian-micronesian--to-kabinana-and-to-karvuvu": "tolai",
    "myths-melanesian-micronesian--ndengei": "fijian",
    "myths-melanesian-micronesian--nareau-the-spider": "kiribati",
    "myths-melanesian-micronesian--olofat-brings-fire": "carolinian",
}

# Kinds of story that vocabulary rules can't judge (they put Phaethon in the land of the dead and
# "Hero and Leander" among the monsters): these come only from HAND_THEMES and STORY_THEMES.
# `legends` (Faith & sacred stories) is also every story with a `livingTradition`. `tricksters`
# comes only from the hand tables on the mythology shelf, and from the rules elsewhere. The hand
# tables may add any other theme too (Journeys & quests for the voyages, Kindness rewarded…).
HAND_ONLY = {"creation", "why", "sky", "gifts", "heroes", "land-of-the-dead", "transformations",
             "founders", "love", "legends"}
# By hand: theme -> listed stories (a retelling, or an original with none). An original takes its
# retelling's hand themes. Every listed myth is in this table or STORY_THEMES.
HAND_THEMES = {
    "creation": """
        myths-greek--prometheus-pandora-and-the-flood myths-greek--zeus-and-the-titans
        myths-norse--the-beginning-of-the-world myths-norse--what-the-wise-woman-saw
        myths-celtic--the-making-of-mann myths-finnic--how-the-world-was-made
        myths-egyptian--khepera-rises-from-the-waters myths-mesopotamian--marduk-and-tiamat
        myths-mesopotamian--how-people-were-made-from-clay
        myths-mesopotamian--the-great-flood-and-the-plant-of-youth
        hebrew-bible--the-creation hebrew-bible--the-garden-of-eden hebrew-bible--noah-and-the-flood
        hebrew-bible--the-tower-of-babel quran-stories--nuh-and-the-ark
        myths-persian--how-ahura-mazda-made-the-world myths-hindu--brahma-on-the-lotus
        myths-hindu--manu-and-the-fish myths-hindu--markandeya-and-the-child
        myths-tibet-nepal--manjushri-and-the-lake-of-nepal myths-turkic-mongol--ulgen-and-erlik
        myths-chinese--pangu-makes-the-world myths-chinese--nuwa-mends-the-sky
        myths-chinese--yu-tames-the-flood fansler-filipino--why-the-sky-is-high
        myths-filipino--malakas-and-maganda myths-southeast-asia--khun-borom-and-the-great-gourd
        callaway-amazulu--unkulunkulu-the-chameleon-and-the-lizard myths-african--obatala-makes-the-earth
        myths-african--mawu-lisa-and-the-rainbow-serpent myths-african--the-banana-and-the-moon
        grinnell-blackfoot--old-man-makes-the-world myths-north-american--how-the-world-was-made
        myths-north-american--spider-woman-and-the-first-people myths-north-american--sky-woman
        myths-north-american--sedna-mother-of-the-sea myths-mesoamerican--the-people-of-wood
        myths-mesoamerican--the-people-of-maize myths-mesoamerican--the-fifth-sun
        myths-mesoamerican--the-bones-from-the-underworld myths-andean--viracocha-makes-the-world
        myths-andean--the-llama-who-warned-of-the-flood myths-south-american--the-caves-the-gourd-and-the-sea
        myths-south-american--sigu-and-the-tree-of-all-fruits myths-south-american--how-night-came
        myths-south-american--trentren-and-caicai myths-polynesian--rangi-and-papa
        myths-polynesian--tawhiri-ma-tea myths-polynesian--maui-fishes-up-the-land
        myths-polynesian--tangaloa-and-the-rock myths-polynesian--the-kumulipo
        myths-polynesian--how-pele-came-to-hawaii myths-polynesian--tane-and-the-first-woman
        myths-polynesian--taaroa myths-melanesian-micronesian--qat-buys-the-night
        myths-melanesian-micronesian--to-kabinana-and-to-karvuvu myths-melanesian-micronesian--ndengei
        myths-melanesian-micronesian--nareau-the-spider myths-japanese--izanagi-and-izanami
        myths-north-american--the-zuni-emergence myths-andean--bochica-and-the-flood
        bogoras-chukchee--raven-makes-the-world
    """,
    "sky": """
        myths-greek--callisto-and-the-great-bear myths-greek--phaethon-and-the-sun-chariot
        myths-greek--castor-and-pollux myths-norse--the-sun-and-moon-chased-by-wolves
        myths-finnic--the-stolen-sun-and-moon myths-finnic--the-son-of-the-sun
        myths-baltic--the-sun-and-the-moon myths-egyptian--thoth-and-the-five-extra-days
        myths-egyptian--the-sun-boat-and-the-serpent-apep myths-hindu--dhruva-the-pole-star
        myths-hindu--hanuman-and-the-sun myths-buddhist--the-hare-in-the-moon
        wilhelm-chinese--the-herd-boy-and-the-weaving-maiden chinese-sources--kuafu-chases-the-sun
        myths-chinese--the-archer-and-the-lady-of-the-moon myths-japanese--the-moon-god-and-the-food-goddess
        myths-korean--the-sun-and-the-moon fleeson-laos--the-man-in-the-moon
        myths-filipino--the-bakunawa-and-the-moons myths-filipino--why-the-sun-is-brighter-than-the-moon
        myths-african--why-the-sun-and-moon-live-in-the-sky myths-african--why-the-moon-grows-and-shrinks
        myths-african--the-children-who-threw-the-sun-into-the-sky myths-african--the-moon-and-the-hare
        myths-african--the-banana-and-the-moon grinnell-blackfoot--scarface
        matthews-navaho--the-twins-go-to-the-house-of-the-sun myths-north-american--where-the-dog-ran
        myths-north-american--the-boy-who-snared-the-sun myths-north-american--raven-steals-the-light
        myths-north-american--morning-star-and-evening-star
        myths-north-american--the-seven-sisters-and-the-rock-tower myths-mesoamerican--the-people-of-maize
        myths-mesoamerican--the-fifth-sun myths-mesoamerican--the-birth-of-huitzilopochtli
        myths-andean--viracocha-makes-the-world myths-south-american--the-sun-the-moon-and-the-amazon
        westervelt-maui--maui-snares-the-sun myths-polynesian--maui-and-the-sun
        myths-polynesian--hina-the-woman-in-the-moon myths-australian--bahloo-the-moon
        myths-japanese--amaterasu-and-the-cave
    """,
    "gifts": """
        myths-greek--prometheus-pandora-and-the-flood myths-norse--how-odin-won-the-runes
        myths-norse--the-mead-of-poetry myths-finnic--the-first-kantele
        myths-basque--martin-txiki-and-the-basajauns myths-egyptian--khnum-and-the-river-nile
        myths-mesopotamian--inanna-and-the-gifts-of-wisdom
        myths-hittite-canaanite--the-dog-who-found-the-purple-dye myths-persian--the-first-kings-of-persia
        myths-hindu--the-churning-of-the-ocean myths-hindu--the-descent-of-the-ganga
        myths-turkic-mongol--the-horse-head-fiddle myths-chinese--fuxi-and-the-eight-trigrams
        myths-chinese--shennong-tastes-a-hundred-herbs myths-chinese--cangjie-invents-writing
        ainu-sources--little-okikirmui-and-the-salmon ryukyuan-sources--amamikyu-and-the-first-seeds
        myths-japanese--the-moon-god-and-the-food-goddess
        vietnamese-sources--the-square-cake-and-the-round-cake
        vietnamese-sources--mai-an-tiem-and-the-watermelon myths-indonesian-malay--dewi-sri
        myths-southeast-asia--why-rice-grains-are-small myths-african--anansi-and-the-sky-gods-stories
        myths-african--enkai-and-the-cattle myths-north-american--the-first-fire
        myths-north-american--mondawmin myths-north-american--coyote-steals-fire
        myths-mesoamerican--quetzalcoatl-and-the-mountain-of-food myths-andean--pachamama
        myths-south-american--sigu-and-the-tree-of-all-fruits myths-south-american--mani-and-the-manioc
        myths-south-american--the-guarana-eyes westervelt-maui--sina-and-the-eel
        myths-polynesian--maui-brings-fire myths-australian--the-fire-makers
        myths-melanesian-micronesian--olofat-brings-fire myths-african--anansi-and-the-pot-of-wisdom
    """,
    "tricksters": """
        myths-greek--the-wooden-horse myths-greek--odysseus-and-the-cyclops
        myths-greek--baby-hermes-and-the-stolen-cattle myths-greek--hephaestus-and-the-golden-throne
        myths-greek--sisyphus-and-tantalus myths-norse--the-mead-of-poetry
        myths-norse--the-giant-who-built-the-wall myths-norse--sif-s-golden-hair
        myths-norse--thor-gets-his-hammer-back myths-norse--thor-in-the-land-of-the-giants
        myths-norse--thor-and-the-clever-dwarf myths-norse--idun-s-golden-apples
        myths-norse--freyja-s-necklace myths-norse--the-death-of-baldur
        myths-german--rubezahl-spirit-of-the-mountains myths-irish--fin-mccool-and-the-giant
        myths-west-slavic--the-wawel-dragon myths-basque--the-tartaro myths-basque--martin-txiki-and-the-basajauns
        myths-egyptian--sekhmet-and-the-red-beer myths-egyptian--isis-and-the-secret-name-of-ra
        myths-egyptian--thoth-and-the-five-extra-days myths-egyptian--osiris-and-the-wonderful-chest
        myths-hittite-canaanite--the-storm-god-and-the-dragon-illuyanka myths-hindu--the-dwarfs-three-steps
        myths-hindu--krishna-the-butter-thief myths-hindu--ganesha-and-kartikeya-race-around-the-world
        cowell-jataka--the-monkey-and-the-crocodile wilhelm-chinese--the-monkey-king-part-1-the-stone-ape
        myths-chinese--the-monkey-king-part-2-the-iron-rod
        wilhelm-chinese--the-monkey-king-part-3-the-peaches-of-heaven
        wilhelm-chinese--the-monkey-king-part-4-the-buddhas-hand
        myths-chinese--the-monkey-king-part-5-the-journey-to-the-west myths-chinese--the-kitchen-god
        myths-chinese--the-great-race fansler-filipino--the-monkey-and-the-turtle
        myths-indonesian-malay--sang-kancil-and-the-crocodiles theal-xhosa--the-birth-of-hlakanyana
        myths-african--anansi-and-the-sky-gods-stories myths-african--eshus-hat
        myths-african-diaspora--anansi-and-brother-tiger myths-african-diaspora--brer-rabbit-and-the-tar-baby
        myths-african-diaspora--bouki-and-malice zitkala-sa-legends--iktomi-and-the-ducks
        zitkala-sa-legends--iktomis-blanket zitkala-sa-legends--iktomi-and-the-muskrat
        eastman-wigwam--the-buffalo-and-the-field-mouse grinnell-blackfoot--old-man-makes-the-world
        myths-north-american--why-the-possums-tail-is-bare myths-north-american--the-rabbit-and-the-tar-wolf
        myths-north-american--raven-steals-the-light myths-north-american--coyote-steals-fire
        spence-mexico-peru--the-earth-giants myths-mesoamerican--vukub-cakix-the-proud-macaw
        myths-mesoamerican--the-hero-twins-in-xibalba myths-mesoamerican--quetzalcoatl-leaves-tollan
        myths-andean--coniraya-and-cavillaca westervelt-maui--maui-snares-the-sun
        myths-polynesian--maui-finds-his-parents myths-polynesian--maui-and-the-sun
        myths-polynesian--maui-fishes-up-the-land myths-polynesian--maui-brings-fire
        myths-polynesian--the-death-of-maui parker-australian--dinewan-the-emu-and-goomblegubbon-the-bustard
        myths-australian--the-fire-makers myths-melanesian-micronesian--olofat-brings-fire
        myths-african--anansi-and-the-pot-of-wisdom myths-african--why-anansi-hides-in-the-corners
        ellis-yoruba--tortoise-rides-the-elephant-to-town ellis-yoruba--tortoise-and-the-rock-of-yams
        parker-australian--goolahwilleel-the-topknot-pigeons
    """,
    "heroes": """
        myths-greek--theseus-and-the-minotaur myths-greek--heracles-and-the-pygmies
        myths-greek--cadmus-and-the-dragon-s-teeth myths-greek--odysseus-and-circe
        myths-greek--jason-and-the-golden-fleece myths-greek--perseus-and-medusa
        myths-greek--oedipus-and-the-sphinx myths-greek--bellerophon-and-pegasus
        myths-greek--meleager-and-the-great-boar myths-greek--heracles-and-his-labours
        myths-greek--odysseus-and-the-cyclops myths-greek--odysseus-the-sirens-and-the-sea-monsters
        myths-norse--thor-in-the-land-of-the-giants myths-norse--thor-goes-fishing
        myths-norse--thor-and-the-giant-s-cauldron myths-norse--thor-and-the-stone-giant
        myths-norse--the-binding-of-fenrir myths-norse--sigurd-and-the-dragon
        myths-german--siegfried-and-the-dragon-fafnir marshall-english-literature--the-story-of-beowulf
        myths-english--corineus-and-the-giant-gogmagog myths-english--saint-george-and-the-dragon
        myths-irish--how-cuchulain-got-his-name myths-irish--cuchulain-and-the-beheading-game
        myths-irish--fin-mccool-and-the-giant myths-welsh--culhwch-and-olwen
        myths-celtic--assipattle-and-the-stoorworm myths-arthurian--gareth-the-kitchen-knight
        myths-arthurian--gawain-and-the-green-knight myths-baltic--perkunas-and-the-devil
        myths-russian--koshchei-the-deathless myths-russian--marya-morevna
        myths-russian--ilya-muromets-and-the-nightingale-robber myths-russian--dobrynya-and-the-dragon
        myths-west-slavic--the-wawel-dragon myths-caucasus--sosruko-the-child-of-the-stone
        myths-caucasus--amirani myths-basque--the-tartaro myths-egyptian--the-sun-boat-and-the-serpent-apep
        myths-mesopotamian--marduk-and-tiamat myths-mesopotamian--gilgamesh-and-the-cedar-forest
        myths-mesopotamian--gilgamesh-and-the-bull-of-heaven
        myths-hittite-canaanite--the-storm-god-and-the-dragon-illuyanka
        myths-hittite-canaanite--ullikummi-the-stone-giant myths-hittite-canaanite--baal-and-the-sea
        hebrew-bible--samson hebrew-bible--david-and-goliath myths-persian--zahhak-the-serpent-king
        myths-persian--the-seven-labours-of-rostam myths-armenian--vahagn-the-dragon-slayer
        myths-armenian--david-of-sassoun myths-hindu--prahlada myths-hindu--durga-and-the-buffalo-demon
        myths-hindu--krishna-and-the-serpent-kaliya myths-hindu--the-ramayana-part-2-sita-is-stolen
        myths-hindu--the-ramayana-part-3-hanuman-finds-sita myths-hindu--the-ramayana-part-5-the-battle
        myths-turkic-mongol--basat-and-tepegoz myths-turkic-mongol--young-manas
        myths-chinese--the-monkey-king-part-5-the-journey-to-the-west myths-chinese--nezha
        myths-chinese--nian-the-new-year-monster vietnamese-sources--saint-giong
        myths-filipino--the-bakunawa-and-the-moons myths-african--a-man-among-men
        myths-african--bayajidda-and-the-snake-of-daura myths-african--sundiata-the-lion-king
        myths-african--mwindo myths-african--liongo-the-poet-warrior myths-african--litaolane-and-the-monster
        matthews-navaho--the-twins-go-to-the-house-of-the-sun
        myths-north-american--glooskap-and-the-great-bull-frog myths-north-american--thunderbird-and-whale
        spence-mexico-peru--the-earth-giants myths-mesoamerican--vukub-cakix-the-proud-macaw
        myths-mesoamerican--the-hero-twins-in-xibalba myths-polynesian--kupe-and-the-octopus
    """,
    "land-of-the-dead": """
        myths-greek--persephone-and-the-pomegranate-seeds myths-greek--orpheus-and-eurydice
        myths-greek--heracles-and-his-labours myths-greek--sisyphus-and-tantalus
        myths-roman--aeneas-visits-the-underworld myths-roman--cupid-and-psyche
        myths-norse--odin-rides-to-the-land-of-the-dead myths-norse--the-death-of-baldur
        myths-finnic--lemminkainen-and-his-mother myths-egyptian--the-weighing-of-the-heart
        myths-mesopotamian--ishtar-goes-down-to-the-land-of-the-dead myths-hindu--savitri-and-satyavan
        myths-japanese--okuninushi-and-his-brothers myths-korean--princess-bari myths-african--mwindo
        myths-mesoamerican--the-princess-of-xibalba myths-mesoamerican--the-hero-twins-in-xibalba
        myths-mesoamerican--the-bones-from-the-underworld myths-polynesian--the-death-of-maui
        myths-japanese--izanagi-and-izanami
    """,
    "founders": """
        myths-greek--cadmus-and-the-dragon-s-teeth myths-roman--aeneas-comes-to-italy
        myths-roman--romulus-and-remus myths-roman--numa-and-the-nymph-egeria
        myths-english--brutus-comes-to-albion myths-english--corineus-and-the-giant-gogmagog
        myths-irish--tuan-the-oldest-man-in-ireland myths-arthurian--the-sword-in-the-stone
        myths-finnic--how-kalevipoeg-became-king myths-west-slavic--lech-czech-and-rus
        myths-west-slavic--libuse-and-the-founding-of-prague myths-hungarian--hunor-and-magor
        myths-hungarian--emese-and-the-turul myths-mesopotamian--etana-and-the-eagle
        myths-persian--yima-the-good-shepherd myths-persian--the-first-kings-of-persia
        myths-armenian--hayk-the-archer myths-sri-lanka--prince-vijaya-and-kuveni
        myths-tibet-nepal--manjushri-and-the-lake-of-nepal myths-tibet-nepal--the-monkey-and-the-rock-ogress
        myths-turkic-mongol--asena-the-grey-wolf myths-turkic-mongol--ergenekon
        myths-turkic-mongol--the-blue-wolf-and-the-fallow-doe myths-chinese--yu-tames-the-flood
        myths-japanese--ninigi-and-the-two-princesses korean-sources--dangun korean-sources--bak-hyeokgeose
        korean-sources--jumong vietnamese-sources--the-dragon-lord-and-the-fairy
        myths-vietnamese--the-turtle-and-the-sword myths-southeast-asia--khun-borom-and-the-great-gourd
        myths-southeast-asia--preah-thong-and-the-naga-princess myths-african--the-golden-stool
        myths-african--bayajidda-and-the-snake-of-daura myths-african--sundiata-the-lion-king
        myths-african--gikuyu-and-mumbi myths-african--kintu-and-nambi myths-north-american--the-peacemaker
        myths-mesoamerican--the-eagle-on-the-cactus myths-andean--manco-capac-and-the-golden-wedge
        myths-polynesian--hotu-matua myths-polynesian--kupe-and-the-octopus
    """,
    "love": """
        myths-greek--apollo-and-daphne myths-greek--pyramus-and-thisbe myths-greek--pygmalion-and-the-statue
        myths-greek--ceyx-and-alcyone myths-greek--echo-and-narcissus myths-greek--clytie-and-the-sunflower
        myths-greek--hero-and-leander myths-greek--orpheus-and-eurydice myths-greek--eos-and-tithonus
        bulfinch-fable--atalanta myths-roman--dido-queen-of-carthage myths-roman--pomona-and-vertumnus
        myths-roman--cupid-and-psyche myths-norse--skadi-chooses-a-husband myths-norse--frey-gives-away-his-sword
        myths-german--siegfried-wakes-brunhild myths-english--robin-hood-and-allan-a-dale
        myths-english--robin-hood-and-the-wedding myths-irish--midir-and-etain myths-irish--deirdre
        myths-irish--dermat-and-grania myths-irish--oisin-in-the-land-of-youth myths-welsh--pwyll-and-rhiannon
        myths-welsh--lleu-and-the-woman-made-of-flowers myths-welsh--culhwch-and-olwen
        myths-welsh--the-lady-of-the-lake myths-finnic--the-forging-of-the-sampo myths-finnic--the-son-of-the-sun
        myths-baltic--egle-queen-of-serpents myths-baltic--jurate-and-kastytis myths-russian--marya-morevna
        myths-persian--bijan-and-manizheh myths-armenian--ara-the-beautiful
        myths-hindu--the-ramayana-part-1-the-bow-and-the-exile myths-hindu--nala-and-damayanti
        myths-hindu--savitri-and-satyavan wilhelm-chinese--the-herd-boy-and-the-weaving-maiden
        myths-chinese--lady-white-snake myths-chinese--lady-meng-jiang myths-chinese--the-butterfly-lovers
        myths-japanese--okuninushi-and-his-brothers myths-japanese--ninigi-and-the-two-princesses
        vietnamese-sources--the-mountain-spirit-and-the-water-spirit
        myths-indonesian-malay--the-princess-of-mount-ledang
        myths-southeast-asia--preah-thong-and-the-naga-princess myths-african--kintu-and-nambi
        grinnell-blackfoot--scarface myths-north-american--morning-star-and-evening-star
        myths-mesoamerican--the-volcanoes myths-polynesian--hinemoa myths-polynesian--pania-of-the-reef
    """,
}

# By hand, story by story: the myths the kinds of story first left out, and the themes added to
# stories already in HAND_THEMES or on the tale shelf. Story id -> space-separated themes.
STORY_THEMES = {
    # Greek and Roman
    "myths-greek--io-and-the-hundred-eyed-giant": "transformations why",
    "myths-greek--artemis-and-actaeon": "transformations",
    "myths-greek--leto-and-the-frogs": "transformations why",
    "myths-greek--king-midas": "wishes",
    "myths-greek--baucis-and-philemon": "transformations kindness",
    "myths-greek--athena-and-arachne": "transformations why",
    "myths-greek--niobe": "transformations greed-pride",
    "myths-greek--daedalus-and-icarus": "tricksters",
    "myths-greek--the-golden-apple-and-the-trojan-war": "heroes",
    "myths-greek--odysseus-and-nausicaa": "quests",
    "myths-greek--odysseus-comes-home": "heroes",
    "myths-greek--apollo-is-born": "heroes",
    "myths-greek--dionysus-and-the-pirates": "transformations",
    "bulfinch-fable--arion": "quests",
    "church-virgil--nisus-and-euryalus": "heroes",
    "myths-roman--janus-and-the-gods-of-rome": "why",
    "myths-roman--aeneas-escapes-from-troy": "heroes quests",
    "myths-roman--the-wanderings-of-aeneas": "quests",
    "myths-roman--the-great-boat-race": "heroes",
    "myths-roman--the-sibyl-s-books": "founders wishes",
    "myths-roman--king-evander-and-the-shield-of-aeneas": "heroes founders",
    "myths-roman--aeneas-and-turnus": "heroes",
    "myths-roman--horatius-at-the-bridge": "heroes",
    "myths-roman--the-geese-that-saved-rome": "heroes",
    "myths-roman--tages-the-child-from-the-furrow": "gifts",
    "myths-greek--apollo-and-daphne": "transformations why",
    "myths-greek--callisto-and-the-great-bear": "transformations",
    "myths-greek--pygmalion-and-the-statue": "transformations",
    "myths-greek--ceyx-and-alcyone": "transformations",
    "myths-greek--echo-and-narcissus": "transformations why",
    "myths-greek--clytie-and-the-sunflower": "transformations why",
    "myths-greek--odysseus-and-circe": "tricksters transformations",
    "myths-greek--oedipus-and-the-sphinx": "tricksters",
    "myths-greek--zeus-and-the-titans": "tricksters",
    # Norse, German, Swiss
    "myths-norse--yggdrasil-and-odin-s-eye": "creation gifts",
    "myths-norse--loki-is-punished": "tricksters why",
    "myths-norse--ragnarok-and-the-green-world-after": "creation",
    "myths-norse--the-binding-of-fenrir": "tricksters",
    "myths-norse--skadi-chooses-a-husband": "tricksters",
    "baldwin-fifty-famous--the-story-of-william-tell": "heroes",
    "baldwin-fifty-famous--arnold-winkelried": "heroes",
    "myths-german--siegfried-forges-a-sword": "heroes",
    "myths-german--siegfried-and-the-horse-greyfell": "heroes",
    "myths-german--the-curse-of-the-dwarf-s-gold": "heroes",
    "myths-german--siegfried-and-the-nibelung-treasure": "heroes",
    "myths-german--siegfried-helps-king-gunther": "heroes tricksters",
    "myths-german--the-death-of-siegfried": "heroes",
    "myths-german--the-treasure-in-the-rhine": "heroes greed-pride",
    "myths-german--the-lorelei": "love",
    "myths-german--the-wild-huntsman": "why",
    "myths-german--the-pied-piper-of-hamelin": "wishes",
    # Britain, Ireland, Brittany
    "myths-english--king-leir-and-his-three-daughters": "founders",
    "myths-english--wayland-the-smith": "tricksters",
    "myths-english--the-green-children-of-woolpit": "transformations",
    "myths-english--how-robin-hood-became-an-outlaw": "heroes",
    "myths-english--robin-hood-and-the-golden-arrow": "heroes tricksters",
    "myths-english--robin-hood-and-friar-tuck": "heroes tricksters",
    "myths-english--robin-hood-and-king-richard": "heroes tricksters",
    "myths-english--robin-hood-and-the-wedding": "tricksters",
    "myths-english--the-last-arrow-of-robin-hood": "heroes",
    "myths-irish--lugh-of-all-the-skills": "heroes",
    "myths-irish--the-dagdas-harp": "tricksters",
    "myths-irish--the-sons-of-turenn": "quests",
    "myths-irish--the-children-of-lir": "transformations",
    "myths-irish--boann-and-the-river-boyne": "why",
    "myths-irish--the-voyage-of-bran": "quests",
    "myths-irish--the-cattle-raid-of-cooley": "heroes",
    "myths-irish--fionn-and-the-salmon-of-knowledge": "heroes gifts",
    "myths-irish--the-voyage-of-maildun": "quests",
    "myths-irish--saint-brendans-voyage": "quests legends",
    "myths-irish--midir-and-etain": "transformations",
    "myths-irish--tuan-the-oldest-man-in-ireland": "transformations",
    "myths-welsh--branwen-and-bran-the-blessed": "heroes",
    "myths-welsh--manawydan-and-the-enchanted-land": "tricksters",
    "myths-welsh--lludd-and-llefelys": "heroes",
    "myths-welsh--the-birth-of-taliesin": "transformations gifts tricksters",
    "myths-welsh--gelert-the-faithful-hound": "why",
    "myths-welsh--the-drowned-land": "why",
    "myths-welsh--pwyll-and-rhiannon": "tricksters",
    "myths-welsh--lleu-and-the-woman-made-of-flowers": "transformations why tricksters",
    "myths-celtic--the-cailleach-queen-of-winter": "why",
    "myths-celtic--thomas-the-rhymer": "quests",
    "myths-celtic--the-seal-catcher-and-the-merman": "transformations",
    "myths-celtic--saint-patrick-and-manannans-mist": "legends",
    "myths-celtic--the-drowned-city-of-ys": "why",
    "myths-celtic--assipattle-and-the-stoorworm": "tricksters",
    "myths-arthurian--merlin-and-the-two-dragons": "why",
    "myths-arthurian--excalibur-and-the-lady-of-the-lake": "heroes",
    "myths-arthurian--the-round-table": "heroes",
    "myths-arthurian--galahad-and-the-holy-grail": "quests legends",
    "myths-arthurian--the-passing-of-arthur": "heroes",
    # Finnic, Baltic, Slavic, Balkan, Basque
    "myths-finnic--the-singing-contest": "heroes",
    "myths-finnic--the-capture-of-the-sampo": "quests",
    "myths-finnic--linda-and-the-hill-of-tallinn": "why",
    "myths-finnic--kalevipoeg-at-the-gates": "heroes",
    "myths-finnic--the-forging-of-the-sampo": "tricksters",
    "myths-finnic--the-stolen-sun-and-moon": "tricksters",
    "myths-finnic--the-first-kantele": "why",
    "myths-baltic--egle-queen-of-serpents": "transformations why",
    "myths-baltic--perkunas-and-the-devil": "tricksters why",
    "ralston-russian--vasilissa-the-fair": "quests",
    "ralston-russian--frost": "kindness",
    "myths-russian--the-firebird-and-the-grey-wolf": "quests",
    "myths-russian--sadko": "quests",
    "myths-russian--the-snow-maiden": "transformations",
    "myths-balkan--prince-marko-and-sharatz": "heroes",
    "myths-balkan--prince-marko-tells-the-truth": "heroes",
    "myths-balkan--prince-marko-and-the-veela": "heroes",
    "myths-balkan--master-manole": "why",
    "myths-balkan--mujo-and-the-mountain-fairies": "gifts",
    "myths-basque--mari-of-anboto": "kindness why",
    "myths-caucasus--sosruko-the-child-of-the-stone": "tricksters",
    # Egypt, Mesopotamia, Anatolia
    "myths-egyptian--isis-and-the-seven-scorpions": "kindness",
    "myths-egyptian--the-shipwrecked-sailor": "quests",
    "myths-egyptian--the-phoenix": "sky",
    "myths-mesopotamian--adapa-and-the-south-wind": "why tricksters",
    "myths-mesopotamian--lugalbanda-and-the-anzu-bird": "heroes",
    "myths-mesopotamian--gilgamesh-and-enkidu": "heroes",
    "myths-mesopotamian--gilgamesh-loses-his-friend": "heroes",
    "myths-mesopotamian--gilgamesh-goes-to-the-end-of-the-world": "quests",
    "myths-mesopotamian--inanna-and-the-gifts-of-wisdom": "tricksters",
    "myths-hittite-canaanite--telipinu-the-god-who-went-away": "why",
    # Jewish, Christian and Islamic scripture and legend (sacred today: `legends` from the data)
    "jps-1917--cain-and-abel": "legends",
    "jps-1917--jacob-wrestles-with-the-angel": "legends",
    "hebrew-bible--jacobs-ladder": "legends",
    "hebrew-bible--joseph-and-his-coat": "legends",
    "hebrew-bible--joseph-in-egypt": "legends",
    "hebrew-bible--joseph-and-his-brothers": "legends",
    "hebrew-bible--the-baby-in-the-bulrushes": "legends tricksters",
    "hebrew-bible--the-burning-bush": "legends",
    "hebrew-bible--the-ten-plagues": "legends",
    "hebrew-bible--crossing-the-red-sea": "legends",
    "hebrew-bible--the-wisdom-of-solomon": "legends",
    "hebrew-bible--elijah-and-the-chariot-of-fire": "legends",
    "hebrew-bible--jonah": "legends",
    "hebrew-bible--daniel-in-the-lions-den": "legends",
    "hebrew-bible--the-garden-of-eden": "tricksters",
    "hebrew-bible--the-tower-of-babel": "why",
    "landa-jewish--the-sleep-of-one-hundred-years": "legends",
    "jewish-legends--abraham-and-the-idols": "legends tricksters",
    "jewish-legends--king-solomon-and-the-worm": "legends",
    "jewish-legends--the-golem-of-prague": "legends",
    "jewish-legends--honi-the-circle-maker": "legends",
    "christian-stories--the-birth-of-jesus": "legends",
    "christian-stories--the-good-samaritan": "legends kindness",
    "christian-stories--the-prodigal-son": "legends",
    "christian-stories--the-seven-sleepers-of-ephesus": "legends",
    "quran-stories--the-sleepers-of-the-cave": "legends",
    "quran-stories--sulayman-the-ants-and-the-hoopoe": "legends",
    "quran-stories--yunus-and-the-fish": "legends",
    "myths-english--saint-george-and-the-dragon": "legends",
    # Persia, India, the Himalaya
    "myths-persian--kaveh-the-blacksmith": "heroes",
    "myths-persian--zal-and-the-simurgh": "heroes",
    "myths-persian--rostam-and-rakhsh": "heroes",
    "myths-persian--rostam-and-sohrab": "heroes",
    "myths-persian--siyavash-and-the-fire": "heroes",
    "myths-hindu--how-ganesha-got-his-elephant-head": "why transformations",
    "myths-hindu--ganesha-writes-down-the-mahabharata": "gifts",
    "myths-hindu--the-birth-of-krishna": "heroes",
    "myths-hindu--krishna-lifts-the-mountain": "heroes",
    "myths-hindu--the-ramayana-part-4-the-bridge-to-lanka": "heroes",
    "myths-hindu--the-ramayana-part-6-rama-comes-home": "heroes",
    "myths-hindu--arjuna-sees-only-the-bird": "heroes",
    "myths-hindu--ekalavya-the-archer-who-taught-himself": "heroes",
    "myths-hindu--bhima-meets-hanuman": "heroes",
    "myths-hindu--yudhishthira-and-the-yaksha": "heroes",
    "myths-hindu--the-churning-of-the-ocean": "tricksters why",
    "myths-hindu--the-ramayana-part-2-sita-is-stolen": "tricksters",
    "myths-tamil--murugan-and-the-fruit-of-wisdom": "tricksters",
    "myths-tamil--kannagi-and-the-anklet": "heroes",
    "cowell-jataka--the-hare-who-thought-the-world-was-ending": "fables fools",
    "carus-gospel-of-buddha--the-mustard-seed": "legends",
    "myths-buddhist--prince-siddhartha-leaves-home": "legends",
    "myths-buddhist--the-buddha-under-the-bodhi-tree": "legends",
    "myths-buddhist--the-banyan-deer": "fables kindness",
    "myths-buddhist--the-quails-and-the-net": "fables tricksters",
    "myths-buddhist--the-tortoise-who-talked-too-much": "fables fools",
    "myths-buddhist--the-monkey-kings-bridge": "fables kindness",
    "myths-jain--queen-trishalas-fourteen-dreams": "legends",
    "myths-jain--arishtanemis-wedding-day": "legends",
    "myths-sikh--the-call-at-the-river-bein": "legends",
    "myths-sikh--lalos-bread-and-malik-bhagos-feast": "legends",
    "myths-sikh--the-hand-on-the-rock": "legends",
    "myths-tibet-nepal--avalokiteshvaras-thousand-arms": "legends",
    "myths-tibet-nepal--joru-wins-the-horse-race": "heroes",
    # East and Southeast Asia
    "chinese-sources--jingwei-fills-the-sea": "transformations why",
    "myths-chinese--the-carp-leaps-the-dragon-gate": "transformations why",
    "myths-chinese--the-eight-immortals-cross-the-sea": "quests",
    "myths-chinese--lady-white-snake": "transformations",
    "myths-chinese--the-great-race": "why",
    "ainu-sources--the-owl-gods-song": "kindness",
    "ainu-sources--the-hares-song": "tricksters why",
    "ainu-sources--the-wolf-cubs-song": "tricksters",
    "ainu-sources--the-frogs-song": "tricksters",
    "ainu-sources--the-otters-song": "tricksters",
    "ainu-sources--the-marsh-shells-song": "kindness",
    "myths-japanese--amaterasu-and-the-cave": "tricksters",
    "myths-korean--heungbu-and-nolbu": "kindness greed-pride",
    "myths-korean--the-sun-and-the-moon": "tricksters",
    "fansler-filipino--why-the-ocean-is-salty": "why",
    "fansler-filipino--why-the-sky-is-high": "why",
    "myths-indonesian-malay--malin-kundang": "transformations greed-pride",
    "myths-indonesian-malay--nyai-roro-kidul": "transformations",
    "myths-southeast-asia--the-origin-of-lightning": "why",
    "myths-southeast-asia--the-mountain-spirits-and-the-stone-mortars": "why",
    "myths-southeast-asia--mekhala-and-ramasoon": "why",
    "myths-southeast-asia--why-rice-grains-are-small": "why",
    # Africa and the diaspora
    "myths-african--the-lightning-and-the-thunder": "why",
    "myths-african--shango-and-the-fire-charm": "why",
    "myths-african--why-the-jackal-has-a-black-back": "why",
    "myths-african--makeda-queen-of-sheba": "founders",
    "myths-african--the-moon-and-the-hare": "tricksters why",
    "myths-african--why-anansi-hides-in-the-corners": "why",
    "myths-african--anansi-and-the-pot-of-wisdom": "why",
    "myths-african--kintu-and-nambi": "why",
    "myths-african--the-banana-and-the-moon": "why",
    "callaway-amazulu--unkulunkulu-the-chameleon-and-the-lizard": "why",
    "myths-african-diaspora--yemanja-mother-of-the-sea": "legends",
    # The Americas
    "leland-algonquin--glooskap-and-the-baby": "why",
    "myths-north-american--glooskap-and-the-great-bull-frog": "why",
    "myths-north-american--why-the-possums-tail-is-bare": "why",
    "myths-north-american--raven-steals-the-light": "why",
    "myths-mesoamerican--the-princess-of-xibalba": "tricksters",
    "myths-andean--the-llama-who-warned-of-the-flood": "why",
    "myths-andean--viracocha-makes-the-world": "why",
    "myths-south-american--sigu-and-the-tree-of-all-fruits": "why",
    "myths-south-american--the-sun-the-moon-and-the-amazon": "why",
    "myths-south-american--trentren-and-caicai": "why",
    "myths-south-american--the-curupira": "tricksters",
    "myths-south-american--the-iara": "love",
    # Pacific and Australia
    "myths-polynesian--pele-and-the-snow-goddess": "why",
    "myths-polynesian--pi-and-the-menehunes": "why",
    "myths-polynesian--the-birdman-race": "gifts",
    "myths-polynesian--maui-fishes-up-the-land": "why",
    "myths-polynesian--tane-and-the-first-woman": "why",
    "myths-australian--mayrah": "why",
    "myths-australian--tiddalik": "why",
    "myths-australian--the-galah-and-the-lizard": "why",
    "parker-australian--dinewan-the-emu-and-goomblegubbon-the-bustard": "why",
    "myths-melanesian-micronesian--to-kabinana-and-to-karvuvu": "why",
    # The tale shelf: Kipling's Just So Stories ("The Butterfly That Stamped" explains nothing),
    # other why-stories, and Grimm's legends of saints and of God walking the earth (KHM 201-210 and
    # the pious tales), Andersen's two, and James's Kwannon and karma.
    "kipling-justso--how-the-whale-got-his-throat": "why",
    "kipling-justso--how-the-camel-got-his-hump": "why",
    "kipling-justso--how-the-rhinoceros-got-his-skin": "why",
    "kipling-justso--how-the-leopard-got-his-spots": "why",
    "kipling-justso--the-elephants-child": "why",
    "kipling-justso--the-sing-song-of-old-man-kangaroo": "why",
    "kipling-justso--the-beginning-of-the-armadillos": "why",
    "kipling-justso--how-the-first-letter-was-written": "why",
    "kipling-justso--how-the-alphabet-was-made": "why gifts",
    "kipling-justso--the-crab-that-played-with-the-sea": "why",
    "kipling-justso--the-cat-that-walked-by-himself": "why",
    "lang-blue--why-the-sea-is-salt": "why",
    "grimm--the-straw-the-coal-and-the-bean": "why",
    "grimm-hunt--the-straw-the-coal-and-the-bean": "why",
    "grimm-hunt--the-willow-wren": "why",
    "grimm-hunt--the-sole": "why",
    "grimm-hunt--the-bittern-and-the-hoopoe": "why",
    "grimm-hunt--the-moon": "why",
    "grimm-hunt--the-duration-of-life": "why legends",
    "grimm-hunt--the-lord-s-animals-and-the-devil-s": "why legends",
    "grimm-hunt--eve-s-various-children": "why legends",
    "grimm--the-three-languages": "legends",
    "grimm-hunt--the-three-languages": "legends",
    "grimm-hunt--our-lady-s-child": "legends",
    "grimm-hunt--the-girl-without-hands": "legends",
    "grimm-hunt--the-tailor-in-heaven": "legends",
    "grimm-hunt--brother-lustig": "legends",
    "grimm-hunt--gambling-hansel": "legends",
    "grimm-hunt--the-poor-man-and-the-rich-man": "legends",
    "grimm-hunt--the-old-man-made-young-again": "legends",
    "grimm-hunt--the-star-money": "legends",
    "grimm-hunt--the-peasant-in-heaven": "legends",
    "grimm-hunt--the-ear-of-corn": "legends",
    "grimm-hunt--st-joseph-in-the-forest": "legends",
    "grimm-hunt--the-twelve-apostles": "legends",
    "grimm-hunt--the-rose": "legends",
    "grimm-hunt--poverty-and-humility-lead-to-heaven": "legends",
    "grimm-hunt--god-s-food": "legends",
    "grimm-hunt--the-three-green-twigs": "legends",
    "grimm-hunt--our-lady-s-little-glass": "legends",
    "grimm-hunt--the-aged-mother": "legends",
    "grimm-hunt--the-heavenly-wedding": "legends",
    "grimm-hunt--the-hazel-branch": "legends",
    "andersen--the-red-shoes": "legends",
    "andersen--the-bell": "legends",
    "japan-james--a-legend-of-kwannon": "legends",
    "japan-james--karma": "legends",
}

ORIGIN_CULTURE = [
    (r"perrault|aulnoy|villeneuve|beaumont|cabinet des fees", "french"),
    (r"asbjornsen", "norwegian"),
    (r"grimm", "german"),
    (r"arabian nights", "arabian"),
    (r"scotland", "scottish"),
    (r"asie mineure", "turkish"),
    (r"swift", "irish"),
    (r"chapbook", "english"),
]

# Blue Fairy Book tales whose `origin` is empty, attributed from the tales themselves.
LANG_NO_ORIGIN = {
    "lang-blue--little-red-riding-hood": "french",  # Perrault
    "lang-blue--the-sleeping-beauty-in-the-wood": "french",  # Perrault
    "lang-blue--the-brave-little-tailor": "german",  # Grimm KHM 20
    "lang-blue--the-history-of-whittington": "english",
    "lang-blue--the-terrible-head": "greek",  # Perseus
    "lang-blue--the-water-lily-the-gold-spinners": "estonian",  # Kreutzwald
}

VOCAB = {
    "animals": W.format(
        "fox|foxes|wolf|wolves|bear|bears|cat|cats|kitten|dog|dogs|mouse|mice|bird|birds|rabbit|"
        "rabbits|hare|frog|frogs|lion|lions|goose|geese|duck|ducks|horse|horses|donkey|ass|pig|pigs|"
        "sheep|lamb|goat|goats|crow|raven|eagle|monkey|elephant|kangaroo|whale|tortoise|badger|"
        "squirrel|owl|sparrow|crab|snake|serpent|ant|ants|bee|bees|cock|hen|crane|stag|deer|mole|"
        "rat|rats|toad|jackal|ox|oxen|cow|calf|bull|fish|beaver|weasel|hedgehog|camel|ape|"
        "badger|ermine|tit|lark|dove|pigeon|swan|stork|heron|nightingale|mice|puppy|hound|"
        "tanuki|badgers|crane|carp|jellyfish|turtle|pheasant|spider|grasshopper|beetle|fly|"
        "cockerel|chicken|chickens|kid|bat|leopard|zebra|giraffe|rhinoceros|armadillo|butterfly"
    ),
    "tricksters": W.format(
        "trick|tricks|tricked|cunning|clever|cleverly|outwit|outwitted|sly|slyly|cheat|cheated|"
        "deceive|deceived|fooled|wily|crafty|artful|ruse|shrewd"
    ),
    "kindness": W.format(
        "kind|kindly|kindness|pity|pitied|compassion|grateful|gratitude|reward|rewarded|"
        "good-hearted|gentle|generous|charity|helped"
    ),
    "greed-pride": W.format(
        "greedy|greed|vain|vanity|proud|pride|envy|envious|boast|boasted|boasting|covet|"
        "coveted|avarice|miser|miserly|haughty|arrogant|selfish"
    ),
    "royalty": W.format("king|kings|queen|queens|prince|princes|princess|princesses|palace|throne|castle|court"),
    "magic": W.format(
        "magic|magical|enchant|enchanted|enchantment|enchanter|spell|spells|fairy|fairies|wand|"
        "transformed|bewitched|charm|charmed|sorcery|sorcerer|talisman|ring|invisible"
    ),
    "monsters": W.format(
        "giant|giants|ogre|ogres|ogress|troll|trolls|dragon|dragons|witch|witches|devil|devils|"
        "monster|monsters|demon|demons|oni|goblin|goblins|sorceress|wizard|man-eater|"
        "cannibal|beast|hag"
    ),
    "family": W.format(
        "brother|brothers|sister|sisters|stepmother|step-mother|stepdaughter|stepsister|"
        "stepsisters|twins|siblings|grandmother|grandfather|mother|father"
    ),
    "fools": W.format(
        "fool|fools|foolish|silly|sillies|simpleton|stupid|numskull|noodle|blockhead|dunce|idiot|"
        "dummling|nonsense|absurd|witless|clever elsie"
    ),
    "quests": W.format(
        "journey|journeyed|travel|travelled|traveled|wandered|wandering|seek|sought|quest|"
        "fortune|far away|set out|set off|world"
    ),
    "wishes": W.format(
        "wish|wishes|wished|bargain|bargained|promise|promised|pact|agreement|granted"
    ),
    "underdogs": W.format(
        "youngest|dummling|simpleton|third son|poor lad|cinder|cinders|despised|scorned|ragged"
    ),
    "legends": W.format(
        "god|angel|angels|saint|heaven|heavenly|virgin|christ|jesus|church|apostle|apostles|"
        "paradise|prayed|prayer|prayers|holy|our lady|st\\. peter|saint peter|the lord|buddha|"
        "kwannon|temple|priest|priests|shrine|karma|gods|goddess"
    ),
    "ghosts": W.format(
        "ghost|ghosts|phantom|phantoms|haunted|haunts|apparition|spectre|specter|wraith|"
        "spirit|goblin|demon|shroud"
    ),
}
SCARY = W.format(
    "kill|killed|killing|murder|murdered|blood|bloody|dead|death|died|devour|devoured|eat him|"
    "ate him|cut off|chopped|burned|burnt|hanged|wicked|witch|giant|ogre|devil|troll|dragon|"
    "beheaded|poison|poisoned|slay|slew|slain|corpse|grave"
)

# Per-1000-word density needed to count a theme (title hits count separately).
THRESHOLD = {
    "animals": 12,
    "tricksters": 1.2,
    "kindness": 2.2,
    "greed-pride": 1.6,
    "royalty": 9,
    "magic": 3.0,
    "monsters": 2.5,
    "family": 9,
    "fools": 1.6,
    "quests": 3.2,
    "wishes": 3.5,
    "underdogs": 0.9,
    "legends": 4,
    "ghosts": 1.5,
}

# Hand-review decisions: story id -> {"add": [...], "remove": [...]}.
OVERRIDES: dict[str, dict[str, list[str]]] = {
    # Persephone is carried off and the world starves: not "gentle", whatever the word counts say.
    "hawthorne-tanglewood--the-pomegranate-seeds": {"remove": ["gentle"]},
    "myths-greek--persephone-and-the-pomegranate-seeds": {"remove": ["gentle"]},
    # A death at the heart of the story is not "gentle", even when few violent words appear.
    "myths-greek--phaethon-and-the-sun-chariot": {"remove": ["gentle"]},
    "myths-greek--daedalus-and-icarus": {"remove": ["gentle"]},
    "bulfinch-fable--io": {"remove": ["gentle"]},
    "myths-greek--oedipus-and-the-sphinx": {"remove": ["gentle"]},  # a riddle with deadly stakes
    # Greek gods (part 4): creation myths, and corrections to the word counts.
    "hesiod-hymns--the-theogony": {"add": ["monsters"]},
    "myths-greek--zeus-and-the-titans": {"add": ["monsters"], "remove": ["gentle"]},
    "myths-greek--odysseus-comes-home": {"add": ["royalty"]},  # king and queen of Ithaca; sits at the threshold
    "hesiod-hymns--hymn-to-dionysus": {"add": ["magic", "animals"], "remove": ["quests"]},
    "myths-greek--dionysus-and-the-pirates": {"add": ["magic", "animals"], "remove": ["fools"]},
    # Roman (part 4).
    "bulfinch-fable--the-roman-gods": {"remove": ["ghosts"]},
    "myths-roman--janus-and-the-gods-of-rome": {"remove": ["kindness"]},
    "bulfinch-fable--cupid-and-psyche": {"add": ["magic"]},
    "myths-roman--cupid-and-psyche": {"add": ["magic"], "remove": ["monsters"]},
    "macaulay-lays--horatius": {"remove": ["greed-pride"]},
    "myths-roman--romulus-and-remus": {"add": ["animals"]},
    "myths-roman--aeneas-and-turnus": {"remove": ["wishes"]},
    # Claude's translations (part 4): Sisyphus is the craftiest of men; Tages begins Etruscan
    # divination, and Cicero's scoffing ("foolish") is not a fools tale.
    "greek-sources--sisyphus-and-tantalus": {"add": ["tricksters"]},
    "myths-greek--sisyphus-and-tantalus": {"add": ["tricksters"]},
    "latin-sources--tages": {"remove": ["tricksters", "fools"]},
    # Norse (part 5): creation myths, tricksters, and corrections to the word counts.
    "blackwell-prose-edda--the-beginning-of-the-world": {"remove": ["quests"]},
    "myths-norse--the-beginning-of-the-world": {"remove": ["quests"]},
    "myths-norse--yggdrasil-and-odin-s-eye": {"remove": ["quests"]},
    "myths-norse--the-sun-and-moon-chased-by-wolves": {"remove": ["quests"]},
    "myths-norse--the-giant-who-built-the-wall": {"add": ["tricksters"], "remove": ["quests"]},
    "blackwell-prose-edda--the-horse-sleipnir": {"add": ["tricksters"], "remove": ["kindness", "wishes"]},
    "norse-sources--sif-s-golden-hair": {"add": ["tricksters", "magic"]},
    "myths-norse--sif-s-golden-hair": {"add": ["tricksters"], "remove": ["gentle"]},
    "thorpe-elder-edda--the-lay-of-alvis": {"add": ["tricksters"], "remove": ["quests"]},
    "myths-norse--thor-and-the-clever-dwarf": {"remove": ["quests", "wishes"]},
    "myths-norse--skadi-chooses-a-husband": {"remove": ["fools"]},
    "blackwell-prose-edda--frey-and-gerda": {"remove": ["wishes"]},
    "myths-norse--the-death-of-baldur": {"remove": ["wishes"]},
    "blackwell-prose-edda--the-punishment-of-loki": {"add": ["tricksters"]},
    "thorpe-elder-edda--the-vala-s-prophecy": {"remove": ["ghosts"]},
    "myths-norse--what-the-wise-woman-saw": {"remove": ["quests"]},
    # German shelf.
    "myths-german--siegfried-helps-king-gunther": {"remove": ["gentle"]},
    "myths-german--the-treasure-in-the-rhine": {"add": ["greed-pride"]},
    "baldwin-siegfried--how-the-hoard-was-brought-to-burgundy": {"add": ["greed-pride"]},
    "german-sources--the-wild-huntsman": {"add": ["ghosts", "greed-pride"], "remove": ["fools"]},
    "myths-german--the-wild-huntsman": {"add": ["ghosts", "greed-pride"], "remove": ["gentle", "quests"]},
    "myths-german--rubezahl-spirit-of-the-mountains": {"remove": ["monsters", "quests"]},
    "browning-pied-piper--the-pied-piper-of-hamelin": {"add": ["magic", "greed-pride"]},
    "myths-german--the-pied-piper-of-hamelin": {"add": ["magic", "greed-pride"], "remove": ["gentle"]},
    "baldwin-fifty-famous--the-story-of-william-tell": {"add": ["underdogs"]},
    "baldwin-fifty-famous--arnold-winkelried": {"add": ["underdogs"], "remove": ["gentle", "greed-pride"]},
    # English shelf.
    "myths-english--king-leir-and-his-three-daughters": {"remove": ["quests"]},
    "bulfinch-chivalry--king-leir-and-his-daughters": {"remove": ["quests"]},
    "thorpe-elder-edda--the-lay-of-volund": {"add": ["magic", "greed-pride"]},
    "myths-english--wayland-the-smith": {"add": ["magic", "greed-pride"], "remove": ["gentle"]},
    "myths-english--the-green-children-of-woolpit": {"add": ["magic", "family"], "remove": ["animals"]},
    "pyle-robin-hood--how-robin-hood-came-to-be-an-outlaw": {"add": ["underdogs"]},
    "myths-english--how-robin-hood-became-an-outlaw": {"add": ["underdogs"]},
    "pyle-robin-hood--the-shooting-match-at-nottingham-town": {"add": ["tricksters"]},
    "myths-english--robin-hood-and-the-golden-arrow": {"add": ["tricksters"]},
    "pyle-robin-hood--robin-hood-and-allan-a-dale": {"add": ["kindness"]},
    "myths-english--robin-hood-and-allan-a-dale": {"remove": ["legends"]},
    "pyle-robin-hood--robin-hood-seeks-the-curtal-friar": {"add": ["tricksters"], "remove": ["gentle"]},
    "myths-english--robin-hood-and-friar-tuck": {"remove": ["gentle"]},
    "pyle-robin-hood--robin-hood-compasses-a-marriage": {"add": ["kindness", "tricksters"], "remove": ["legends"]},
    "myths-english--robin-hood-and-the-wedding": {"add": ["kindness", "tricksters"], "remove": ["legends"]},
    "pyle-robin-hood--king-richard-comes-to-sherwood-forest": {"add": ["tricksters"]},
    "myths-english--robin-hood-and-king-richard": {"add": ["tricksters"]},
    "pyle-robin-hood--epilogue-the-death-of-robin-hood": {"add": ["kindness"], "remove": ["quests"]},
    "myths-english--the-last-arrow-of-robin-hood": {"add": ["kindness"]},
    # Irish shelf.
    "joyce-celtic-romances--the-fate-of-the-children-of-lir": {"add": ["family"]},
    "myths-irish--the-children-of-lir": {"add": ["family"], "remove": ["royalty"]},
    "joyce-celtic-romances--the-fate-of-the-children-of-turenn": {"add": ["magic"]},
    "myths-irish--the-sons-of-turenn": {"add": ["quests"]},
    "joyce-celtic-romances--the-voyage-of-maildun": {"add": ["quests", "magic", "monsters"]},
    "myths-irish--the-voyage-of-maildun": {"add": ["quests", "magic"], "remove": ["family"]},
    "joyce-celtic-romances--the-pursuit-of-dermat-and-grania": {"add": ["magic", "monsters"]},
    "joyce-celtic-romances--oisin-in-tirnanoge": {"add": ["magic"], "remove": ["kindness"]},
    "myths-irish--oisin-in-the-land-of-youth": {"add": ["magic", "quests"]},
    "joyce-celtic-romances--the-fate-of-the-sons-of-usna": {"add": ["royalty"]},
    "myths-irish--deirdre": {"remove": ["kindness"]},
    "stephens-irish-fairy-tales--the-story-of-tuan-mac-cairill": {"add": ["magic", "animals"]},
    "myths-irish--tuan-the-oldest-man-in-ireland": {"add": ["magic", "animals", "legends"]},
    "stephens-irish-fairy-tales--the-boyhood-of-fionn": {"add": ["magic", "quests", "monsters"]},
    "myths-irish--fionn-and-the-salmon-of-knowledge": {"add": ["magic", "monsters"]},
    "hull-cuchulain--how-cuchulain-got-his-name": {"add": ["animals"], "remove": ["royalty"]},
    "myths-irish--how-cuchulain-got-his-name": {"remove": ["royalty", "quests"]},
    "hull-cuchulain--the-cattle-raid-of-cooley": {"add": ["animals", "greed-pride"]},
    "yeats-irish-folk--a-legend-of-knockmany": {"add": ["tricksters"]},
    "myths-irish--fin-mccool-and-the-giant": {"add": ["tricksters"], "remove": ["kindness"]},
    "myths-irish--lugh-of-all-the-skills": {"add": ["magic"], "remove": ["gentle"]},
    "myths-irish--boann-and-the-river-boyne": {"remove": ["gentle"]},
    "myths-irish--the-voyage-of-bran": {"add": ["quests", "magic"]},
    "myths-irish--cuchulain-and-the-beheading-game": {"add": ["wishes"]},
    "myths-irish--saint-brendans-voyage": {"add": ["quests", "animals"]},
    # Welsh shelf.
    "guest-mabinogion--pwyll-prince-of-dyved": {"add": ["magic", "tricksters"]},
    "myths-welsh--pwyll-and-rhiannon": {"add": ["royalty", "magic", "tricksters"]},
    "guest-mabinogion--branwen-the-daughter-of-llyr": {"add": ["royalty", "magic", "family"]},
    "myths-welsh--branwen-and-bran-the-blessed": {"add": ["royalty", "magic", "family"]},
    "guest-mabinogion--manawyddan-the-son-of-llyr": {"add": ["magic", "tricksters"], "remove": ["legends"]},
    "myths-welsh--manawydan-and-the-enchanted-land": {"add": ["tricksters", "animals"]},
    "guest-mabinogion--math-the-son-of-mathonwy": {"add": ["animals"], "remove": ["quests"]},
    "myths-welsh--lleu-and-the-woman-made-of-flowers": {"add": ["animals", "tricksters"]},
    "guest-mabinogion--the-story-of-lludd-and-llevelys": {"add": ["magic"]},
    "myths-welsh--lludd-and-llefelys": {"add": ["magic"], "remove": ["ghosts"]},
    "guest-mabinogion--taliesin": {"add": ["magic", "animals", "tricksters"]},
    "myths-welsh--the-birth-of-taliesin": {"add": ["animals", "tricksters"]},
    "guest-mabinogion--kilhwch-and-olwen": {"add": ["monsters", "magic", "animals"]},
    "myths-welsh--culhwch-and-olwen": {"add": ["quests", "animals"]},
    "jacobs-celtic--the-shepherd-of-myddvai": {"add": ["magic", "wishes"]},
    "myths-welsh--the-lady-of-the-lake": {"add": ["magic", "wishes"]},
    "jacobs-celtic--beth-gellert": {"add": ["legends"], "remove": ["greed-pride"]},
    "myths-welsh--gelert-the-faithful-hound": {"add": ["legends"], "remove": ["magic"]},
    "myths-welsh--the-drowned-land": {"add": ["legends"], "remove": ["gentle"]},
    # Scottish, Manx and Breton shelf.
    "grierson-scottish--thomas-the-rhymer": {"add": ["magic", "legends"]},
    "myths-celtic--thomas-the-rhymer": {"add": ["magic", "legends"]},
    "grierson-scottish--the-seal-catcher-and-the-merman": {"add": ["animals", "kindness", "wishes"]},
    "myths-celtic--the-seal-catcher-and-the-merman": {"add": ["animals", "kindness", "wishes"], "remove": ["gentle"]},
    "grierson-scottish--assipattle-and-the-mester-stoorworm": {"add": ["underdogs", "monsters", "tricksters"]},
    "myths-celtic--assipattle-and-the-stoorworm": {"add": ["underdogs", "monsters", "tricksters"]},
    "morrison-manx--the-making-of-mann": {"add": ["monsters"], "remove": ["tricksters"]},
    "myths-celtic--the-making-of-mann": {"add": ["monsters"], "remove": ["tricksters"]},
    "morrison-manx--the-coming-of-saint-patrick": {"add": ["magic", "legends"]},
    "myths-celtic--saint-patrick-and-manannans-mist": {"add": ["magic", "legends"]},
    "myths-celtic--the-cailleach-queen-of-winter": {"add": ["magic"], "remove": ["royalty"]},
    "myths-celtic--the-drowned-city-of-ys": {"add": ["legends", "royalty", "greed-pride"], "remove": ["gentle"]},
    # Arthurian shelf.
    "lang-romance--the-drawing-of-the-sword": {"add": ["royalty", "magic", "underdogs"]},
    "myths-arthurian--the-sword-in-the-stone": {"add": ["magic", "underdogs"], "remove": ["legends"]},
    "lang-romance--the-sword-excalibur": {"add": ["magic", "wishes"]},
    "myths-arthurian--excalibur-and-the-lady-of-the-lake": {"add": ["magic", "royalty"]},
    "lang-romance--what-beaumains-asked-of-the-king": {"add": ["underdogs", "quests"]},
    "myths-arthurian--gareth-the-kitchen-knight": {"add": ["underdogs", "quests"]},
    "lang-romance--the-quest-of-the-holy-graal": {"add": ["magic"]},
    "myths-arthurian--galahad-and-the-holy-grail": {"add": ["magic"], "remove": ["underdogs"]},
    "lang-romance--the-end-of-it-all": {"add": ["magic"]},
    "myths-arthurian--the-passing-of-arthur": {"add": ["magic"], "remove": ["tricksters"]},
    "geoffrey-british-history--merlin-and-vortigern-s-tower": {"add": ["magic"], "remove": ["ghosts"]},
    "myths-arthurian--merlin-and-the-two-dragons": {"add": ["magic"], "remove": ["family"]},
    "myths-arthurian--gawain-and-the-green-knight": {"add": ["magic", "monsters"], "remove": ["legends"]},
    # Finnish and Estonian shelf.
    "eivind-finnish--the-world-s-creation": {"remove": ["quests"]},
    "myths-finnic--how-the-world-was-made": {"remove": ["quests"]},
    "eivind-finnish--wainamoinen-and-youkahainen": {"remove": ["gentle"]},
    "myths-finnic--the-singing-contest": {"remove": ["gentle", "family", "quests"]},
    "eivind-finnish--ilmarinen-forges-the-sampo": {"add": ["tricksters"]},
    "myths-finnic--the-forging-of-the-sampo": {"add": ["tricksters", "wishes"]},
    "eivind-finnish--lemminkainen-s-death-and-restoration": {"add": ["family", "quests"]},
    "myths-finnic--lemminkainen-and-his-mother": {"remove": ["legends"]},
    "eivind-finnish--the-birth-of-the-kantele": {"add": ["animals"]},
    "myths-finnic--the-first-kantele": {"add": ["animals"], "remove": ["gentle"]},
    "eivind-finnish--the-capture-of-the-sampo": {"add": ["quests", "monsters"]},
    "myths-finnic--the-capture-of-the-sampo": {"add": ["quests"], "remove": ["legends"]},
    "eivind-finnish--louhi-steals-the-sun-and-moon": {"add": ["tricksters"]},
    "myths-finnic--the-stolen-sun-and-moon": {"add": ["tricksters", "quests"], "remove": ["legends"]},
    "kirby-esthonia--the-death-of-kalev": {"add": ["family"], "remove": ["quests", "underdogs"]},
    "myths-finnic--linda-and-the-hill-of-tallinn": {"add": ["family"], "remove": ["quests", "underdogs"]},
    "kirby-esthonia--the-contest-and-parting-of-the-brothers": {"add": ["royalty"], "remove": ["quests"]},
    "myths-finnic--how-kalevipoeg-became-king": {"remove": ["legends", "quests"]},
    "kirby-esthonia--armageddon": {"add": ["magic", "monsters"]},
    # Sámi and Baltic retellings (no originals in the app). Eglė is a folk tale, not a myth.
    "myths-finnic--the-son-of-the-sun": {"add": ["magic", "quests"]},
    "myths-baltic--egle-queen-of-serpents": {"add": ["magic", "family", "animals"], "remove": ["underdogs"]},
    "myths-baltic--jurate-and-kastytis": {"add": ["magic"], "remove": ["gentle"]},
    "myths-baltic--the-sun-and-the-moon": {"add": ["family"], "remove": ["quests"]},
    "myths-baltic--perkunas-and-the-devil": {"add": ["tricksters"]},
    # Russian tales and their retellings
    "ralston-russian--vasilissa-the-fair": {"add": ["magic", "monsters", "underdogs"]},
    "ralston-russian--frost": {"add": ["kindness", "magic", "greed-pride"], "remove": ["fools"]},
    "curtin-russian--ivan-tsarevich-the-fire-bird-and-the-gray-wolf": {"add": ["magic", "quests", "royalty", "underdogs", "family"]},
    "curtin-russian--koshchei-without-death": {"add": ["magic", "monsters", "quests", "royalty", "animals"], "remove": ["family", "legends"]},
    "magnus-russian--marya-moryevna": {"add": ["magic", "monsters", "family", "animals", "royalty"]},
    "magnus-russian--ilya-muromets-and-the-nightingale-robber": {"add": ["monsters"], "remove": ["animals", "family"]},
    "myths-russian--the-firebird-and-the-grey-wolf": {"add": ["magic", "royalty", "underdogs", "family"]},
    "myths-russian--koshchei-the-deathless": {"add": ["magic", "monsters", "royalty"], "remove": ["fools"]},
    "myths-russian--marya-morevna": {"add": ["magic", "monsters", "family", "royalty"]},
    "myths-russian--ilya-muromets-and-the-nightingale-robber": {"add": ["monsters", "legends"], "remove": ["animals", "gentle"]},
    "myths-russian--dobrynya-and-the-dragon": {"add": ["quests", "royalty"]},
    "myths-russian--sadko": {"add": ["magic", "wishes", "quests"]},
    "myths-russian--the-snow-maiden": {"add": ["magic", "family"], "remove": ["tricksters", "kindness"]},
    # West Slavic and Balkan legends
    "lutzow-prague--libussa-and-the-founding-of-prague": {"add": ["royalty"]},
    "myths-west-slavic--libuse-and-the-founding-of-prague": {"add": ["royalty", "gentle"], "remove": ["quests"]},
    "myths-west-slavic--lech-czech-and-rus": {"add": ["family"]},
    "myths-west-slavic--the-wawel-dragon": {"add": ["tricksters", "underdogs"], "remove": ["kindness"]},
    "petrovitch-serbian--prince-marko-and-sharatz": {"add": ["magic"]},
    "petrovitch-serbian--prince-marko-tells-whose-the-empire-shall-be": {"add": ["family"]},
    "petrovitch-serbian--prince-marko-and-the-veela": {"add": ["magic"], "remove": ["gentle"]},
    # Hungarian, Caucasus and Basque legends
    "hungarian-sources--the-wondrous-stag": {"add": ["quests", "family"]},
    "myths-hungarian--emese-and-the-turul": {"add": ["magic"]},
    "myths-caucasus--sosruko-the-child-of-the-stone": {"add": ["magic"]},
    "myths-basque--martin-txiki-and-the-basajauns": {"add": ["underdogs"]},
    "myths-basque--mari-of-anboto": {"add": ["magic", "ghosts", "kindness"], "remove": ["gentle"]},
    # Egyptian myths
    "budge-legends--the-creation": {"add": ["magic"]},
    "myths-egyptian--khepera-rises-from-the-waters": {"add": ["magic", "family"], "remove": ["kindness"]},
    "budge-legends--the-destruction-of-mankind": {"add": ["royalty", "monsters"]},
    "myths-egyptian--sekhmet-and-the-red-beer": {"add": ["royalty", "monsters", "tricksters"]},
    "budge-legends--the-legend-of-ra-and-isis": {"add": ["magic", "tricksters", "royalty", "animals"]},
    "myths-egyptian--isis-and-the-secret-name-of-ra": {"add": ["royalty"]},
    "budge-legends--isis-and-horus-in-the-marshes": {"add": ["animals", "kindness", "greed-pride", "magic"]},
    "myths-egyptian--isis-and-the-seven-scorpions": {"add": ["animals", "kindness", "greed-pride"]},
    "budge-legends--the-five-added-days": {"add": ["tricksters", "family"], "remove": ["quests"]},
    "myths-egyptian--thoth-and-the-five-extra-days": {"add": ["tricksters", "family"], "remove": ["quests"]},
    "budge-legends--the-history-of-isis-and-osiris": {"add": ["royalty", "family", "magic", "quests"]},
    "myths-egyptian--osiris-and-the-wonderful-chest": {"add": ["family", "magic"], "remove": ["gentle"]},
    "budge-book-of-the-dead--the-weighing-of-the-heart": {"add": ["ghosts", "monsters"]},
    "myths-egyptian--the-weighing-of-the-heart": {"add": ["ghosts"], "remove": ["tricksters"]},
    "spence-egypt--the-journey-of-the-sun-through-the-night": {"add": ["monsters", "magic"]},
    "myths-egyptian--the-sun-boat-and-the-serpent-apep": {"add": ["monsters", "magic"], "remove": ["animals"]},
    "spence-egypt--khnemu-and-the-source-of-the-nile": {"add": ["magic"]},
    "myths-egyptian--khnum-and-the-river-nile": {"add": ["magic"]},
    "petrie-egyptian--the-shipwrecked-sailor": {"add": ["animals", "magic", "quests", "kindness"]},
    "myths-egyptian--the-shipwrecked-sailor": {"add": ["animals", "magic", "quests", "kindness"]},
    "macaulay-herodotus--the-phoenix": {"add": ["magic"]},
    "myths-egyptian--the-phoenix": {"add": ["animals", "magic"], "remove": ["quests"]},
    # Mesopotamian myths
    "budge-babylonian-creation--the-seven-tablets-of-creation": {"add": ["magic"]},
    "myths-mesopotamian--marduk-and-tiamat": {"remove": ["tricksters"]},
    "myths-mesopotamian--how-people-were-made-from-clay": {"add": ["magic"], "remove": ["tricksters", "ghosts"]},
    "jastrow-babylonia--the-legend-of-adapa": {"add": ["tricksters", "magic"]},
    "myths-mesopotamian--adapa-and-the-south-wind": {"add": ["magic"]},
    "mackenzie-babylonia--etana-and-the-eagle": {"add": ["quests", "magic"], "remove": ["gentle"]},
    "myths-mesopotamian--etana-and-the-eagle": {"add": ["quests", "magic"], "remove": ["gentle"]},
    "myths-mesopotamian--inanna-and-the-gifts-of-wisdom": {"add": ["magic", "tricksters"]},
    "mackenzie-babylonia--the-descent-of-ishtar": {"add": ["ghosts", "quests", "magic"]},
    "myths-mesopotamian--ishtar-goes-down-to-the-land-of-the-dead": {"add": ["ghosts", "quests", "greed-pride"]},
    "myths-mesopotamian--lugalbanda-and-the-anzu-bird": {"add": ["quests", "kindness", "wishes", "magic"]},
    "budge-gilgamish--gilgamish-and-enkidu": {"add": ["royalty", "animals"]},
    "myths-mesopotamian--gilgamesh-and-enkidu": {"add": ["royalty", "animals"], "remove": ["gentle"]},
    "budge-gilgamish--the-forest-of-khumbaba": {"add": ["monsters", "quests", "ghosts"], "remove": ["gentle"]},
    "myths-mesopotamian--gilgamesh-and-the-cedar-forest": {"add": ["monsters", "ghosts"]},
    "budge-gilgamish--ishtar-and-the-bull-of-heaven": {"add": ["monsters", "greed-pride"]},
    "myths-mesopotamian--gilgamesh-and-the-bull-of-heaven": {"add": ["monsters", "greed-pride"]},
    "budge-gilgamish--the-death-of-enkidu": {"remove": ["kindness"]},
    "myths-mesopotamian--gilgamesh-loses-his-friend": {"remove": ["animals", "kindness"]},
    "budge-gilgamish--the-journey-to-uta-napishtim": {"add": ["monsters"], "remove": ["underdogs"]},
    "myths-mesopotamian--gilgamesh-goes-to-the-end-of-the-world": {"add": ["monsters"], "remove": ["underdogs"]},
    "budge-gilgamish--the-deluge-and-the-plant-of-youth": {"add": ["quests", "animals", "magic"]},
    "myths-mesopotamian--the-great-flood-and-the-plant-of-youth": {"add": ["quests", "animals", "magic"]},
    # Hittite, Hurrian and Canaanite myths
    "myths-hittite-canaanite--telipinu-the-god-who-went-away": {"add": ["quests", "magic"]},
    "myths-hittite-canaanite--the-storm-god-and-the-dragon-illuyanka": {"add": ["tricksters"]},
    "myths-hittite-canaanite--ullikummi-the-stone-giant": {"add": ["magic", "royalty"]},
    "myths-hittite-canaanite--baal-and-the-sea": {"add": ["magic"], "remove": ["animals", "tricksters", "gentle"]},
    "smith-achilles-tatius--the-shepherds-dog-and-the-purple-dye": {"remove": ["kindness"]},
    # Jewish legends
    "ginzberg-legends--abraham-and-the-idols": {"add": ["family", "tricksters"], "remove": ["ghosts"]},
    "jewish-legends--abraham-and-the-idols": {"add": ["family", "tricksters"]},
    "friedlander-jewish--king-solomon-and-the-worm": {"add": ["magic", "animals"], "remove": ["ghosts"]},
    "jewish-legends--king-solomon-and-the-worm": {"add": ["animals"], "remove": ["ghosts"]},
    "landa-jewish--the-rabbis-bogey-man": {"add": ["royalty", "magic", "legends"]},
    "jewish-legends--the-golem-of-prague": {"add": ["magic"]},
    "landa-jewish--the-sleep-of-one-hundred-years": {"remove": ["gentle"]},
    "jewish-legends--honi-the-circle-maker": {"remove": ["quests"]},
    # Christian stories
    "asv-1901--the-good-samaritan": {"remove": ["monsters", "quests"]},
    # Armenian myths
    "myths-armenian--hayk-the-archer": {"add": ["underdogs"], "remove": ["gentle"]},
    "myths-armenian--ara-the-beautiful": {"add": ["legends"]},
    "myths-armenian--david-of-sassoun": {"add": ["underdogs", "animals", "royalty"]},
    # Battles and monsters are not "gentle", whatever the word counts say.
    "myths-roman--king-evander-and-the-shield-of-aeneas": {"add": ["monsters"], "remove": ["gentle"]},
    "myths-roman--horatius-at-the-bridge": {"remove": ["gentle"]},
    "myths-roman--the-geese-that-saved-rome": {"remove": ["gentle"]},
    "aesop--the-lion-the-bear-and-the-fox": {
        "remove": [
            "ghosts"
        ]
    },
    "grimm--cat-and-mouse-in-partnership": {
        "remove": [
            "legends"
        ]
    },
    "grimm--doctor-knowall": {
        "remove": [
            "legends"
        ]
    },
    "grimm--iron-hans": {
        "remove": [
            "gentle"
        ]
    },
    "grimm-hunt--cat-and-mouse-in-partnership": {
        "remove": [
            "legends"
        ]
    },
    "grimm-hunt--doctor-knowall": {
        "remove": [
            "legends"
        ]
    },
    "grimm-hunt--iron-john": {
        "remove": [
            "gentle"
        ]
    },
    "grimm-hunt--knoist-and-his-three-sons": {
        "remove": [
            "legends"
        ]
    },
    "grimm-hunt--one-eye-two-eyes-and-three-eyes": {
        "remove": [
            "gentle"
        ]
    },
    "grimm-hunt--the-ditmarsch-tale-of-wonders": {
        "remove": [
            "legends"
        ]
    },
    "grimm-hunt--the-fox-and-the-geese": {
        "remove": [
            "legends"
        ]
    },
    "grimm-hunt--the-iron-stove": {
        "remove": [
            "gentle"
        ]
    },
    "grimm-hunt--the-ungrateful-son": {
        "remove": [
            "gentle"
        ]
    },
    "grimm-hunt--wise-folks": {
        "remove": [
            "legends"
        ]
    },
    "japan-james--the-peony-lantern": {
        "add": [
            "ghosts"
        ]
    },
    "lang-blue--east-of-the-sun-and-west-of-the-moon": {
        "remove": [
            "gentle"
        ]
    },
    "lang-blue--rumpelstiltzkin": {
        "remove": [
            "ghosts"
        ]
    }
}

# Hebrew Bible: the JPS passage and its retelling share their themes. Never "magic" (these are
# miracles in a living faith) or "ghosts" (the spirit of God trips the vocabulary rule).
HEBREW_BIBLE = {
    "the-creation": {"add": ["legends"], "remove": ["kindness", "ghosts", "monsters"]},
    "the-garden-of-eden": {"add": ["tricksters", "animals", "legends"]},
    "noah-and-the-flood": {"add": ["animals", "legends"], "remove": ["monsters", "wishes"]},
    "the-tower-of-babel": {"add": ["legends"], "remove": ["quests"]},
    "jacobs-ladder": {"add": ["quests", "legends"], "remove": ["wishes"]},
    "joseph-and-his-coat": {"add": ["family", "legends"]},
    "joseph-in-egypt": {"add": ["royalty", "underdogs", "legends"]},
    "joseph-and-his-brothers": {"add": ["family", "kindness", "legends"]},
    "the-baby-in-the-bulrushes": {"add": ["family", "kindness", "legends"]},
    "the-burning-bush": {"add": ["legends"]},
    "the-ten-plagues": {"add": ["royalty", "animals", "legends"]},
    "crossing-the-red-sea": {"add": ["royalty", "underdogs", "legends"], "remove": ["gentle"]},
    "samson": {"add": ["animals", "legends"], "remove": ["ghosts"]},
    "david-and-goliath": {"add": ["underdogs", "royalty", "legends"], "remove": ["animals"]},
    "the-wisdom-of-solomon": {"add": ["royalty", "legends"]},
    "elijah-and-the-chariot-of-fire": {"add": ["legends"], "remove": ["ghosts"]},
    "jonah": {"add": ["animals", "quests", "legends"]},
    "daniel-in-the-lions-den": {"add": ["animals", "royalty", "legends"], "remove": ["gentle"]},
}
for _slug, _o in HEBREW_BIBLE.items():
    OVERRIDES[f"jps-1917--{_slug}"] = _o
    OVERRIDES[f"hebrew-bible--{_slug}"] = _o
# Qur'an: Pickthall's passage and its retelling share their themes, with the same rule as the
# Hebrew Bible (never "magic" or "ghosts").
QURAN = {
    ("the-people-of-the-cave", "the-sleepers-of-the-cave"): {"add": ["legends"]},
    ("solomon-the-ants-and-the-hoopoe", "sulayman-the-ants-and-the-hoopoe"):
        {"add": ["animals", "royalty", "legends", "gentle"], "remove": ["kindness"]},
    ("noah-and-the-ship", "nuh-and-the-ark"): {"add": ["animals", "legends"], "remove": ["kindness", "gentle"]},
    ("jonah-and-the-fish", "yunus-and-the-fish"): {"add": ["animals", "quests", "legends"]},
}
for (_orig, _retold), _o in QURAN.items():
    OVERRIDES[f"pickthall-koran--{_orig}"] = _o
    OVERRIDES[f"quran-stories--{_retold}"] = _o
# Persian: Zimmern's story (or the Avesta's) and its retelling share their themes. The two Zoroastrian
# stories follow the Hebrew Bible's rule (never "magic" or "ghosts").
PERSIAN = {
    ("zimmern-kings--the-first-shahs", "the-first-kings-of-persia"):
        {"add": ["greed-pride", "royalty", "monsters"], "remove": ["quests", "ghosts"]},
    ("zimmern-kings--zohak-the-serpent-king", "zahhak-the-serpent-king"):
        {"add": ["royalty", "monsters", "magic", "greed-pride"],
         "remove": ["animals", "kindness", "quests", "ghosts"]},
    ("zimmern-kings--kawah-the-blacksmith", "kaveh-the-blacksmith"):
        {"add": ["royalty", "monsters", "underdogs"], "remove": ["quests"]},
    ("zimmern-kings--zal-and-the-simurgh", "zal-and-the-simurgh"):
        {"add": ["family", "animals", "kindness"], "remove": ["quests"]},
    ("zimmern-kings--rustem-and-rakush", "rostam-and-rakhsh"): {"add": ["animals"], "remove": ["monsters"]},
    ("zimmern-kings--the-seven-labours-of-rustem", "the-seven-labours-of-rostam"):
        {"add": ["monsters", "quests", "animals", "magic"], "remove": ["legends"]},
    ("zimmern-kings--rustem-and-sohrab", "rostam-and-sohrab"): {"add": ["family", "royalty"]},
    ("zimmern-kings--saiawush-and-the-fire", "siyavash-and-the-fire"): {"add": ["family", "royalty"]},
    ("zimmern-kings--byzun-and-manijeh", "bijan-and-manizheh"): {"add": ["royalty", "quests", "animals"]},
    ("darmesteter-avesta--yima-the-good-shepherd", "yima-the-good-shepherd"):
        {"add": ["animals", "royalty", "legends"],
         "remove": ["kindness", "quests", "wishes", "ghosts"]},
}
for (_orig, _retold), _o in PERSIAN.items():
    OVERRIDES[_orig] = _o
    OVERRIDES[f"myths-persian--{_retold}"] = _o
OVERRIDES["myths-persian--how-ahura-mazda-made-the-world"] = {
    "add": ["legends"], "remove": ["greed-pride", "quests", "ghosts", "monsters"]}
# Hindu: the scripture passage and its retelling share their themes, with the Hebrew Bible's rule
# (never "magic" or "ghosts").
HINDU = {
    ("ganguli-mahabharata--the-lotus-from-vishnus-navel", "brahma-on-the-lotus"):
        {"add": ["monsters", "legends"], "remove": ["quests", "greed-pride", "wishes"]},
    ("ganguli-mahabharata--manu-and-the-fish", "manu-and-the-fish"):
        {"add": ["animals", "legends"], "remove": ["quests"]},
    ("ganguli-mahabharata--the-churning-of-the-ocean", "the-churning-of-the-ocean"):
        {"add": ["monsters", "tricksters", "legends"]},
    ("dutt-ramayana--the-dwarfs-three-steps", "the-dwarfs-three-steps"):
        {"add": ["tricksters", "underdogs", "royalty", "legends"], "remove": ["magic"]},
    ("dutt-vishnu-purana--the-legend-of-prahlada", "prahlada"):
        {"add": ["family", "kindness", "monsters", "legends"], "remove": ["ghosts", "quests"]},
    ("dutt-vishnu-purana--dhruva-the-pole-star", "dhruva-the-pole-star"):
        {"add": ["family", "underdogs", "quests", "legends"]},
    ("dutt-ramayana--the-descent-of-the-ganga", "the-descent-of-the-ganga"):
        {"add": ["quests", "legends"]},
    ("ganguli-mahabharata--markandeya-and-the-child-on-the-banyan-tree", "markandeya-and-the-child"):
        {"add": ["legends"], "remove": ["royalty", "monsters"]},
    ("ganguli-mahabharata--ganesha-writes-down-the-mahabharata", "ganesha-writes-down-the-mahabharata"):
        {"add": ["legends", "gentle"], "remove": ["quests"]},
    ("dutt-vishnu-purana--the-birth-of-krishna", "the-birth-of-krishna"):
        {"add": ["family", "royalty", "legends"], "remove": ["gentle"]},
    ("bharati-krishna--krishna-the-butter-thief", "krishna-the-butter-thief"):
        {"add": ["tricksters", "family", "legends"],
         "remove": ["monsters", "ghosts", "greed-pride", "quests", "gentle"]},
    ("dutt-vishnu-purana--krishna-and-the-serpent-kaliya", "krishna-and-the-serpent-kaliya"):
        {"add": ["animals", "monsters", "legends"], "remove": ["kindness", "ghosts", "gentle"]},
    ("dutt-vishnu-purana--krishna-lifts-the-mountain", "krishna-lifts-the-mountain"):
        {"add": ["animals", "legends"], "remove": ["gentle"]},
    ("dutt-ramayana--hanuman-and-the-sun", "hanuman-and-the-sun"):
        {"add": ["animals", "family", "monsters", "legends"], "remove": ["ghosts", "quests"]},
    ("rc-dutt-ramayana--the-ramayana-part-1-the-bow-and-the-exile", "the-ramayana-part-1-the-bow-and-the-exile"):
        {"add": ["royalty", "family", "legends"],
         "remove": ["kindness", "greed-pride", "quests", "wishes", "gentle"]},
    ("rc-dutt-ramayana--the-ramayana-part-2-sita-is-stolen", "the-ramayana-part-2-sita-is-stolen"):
        {"add": ["monsters", "tricksters", "family", "legends"], "remove": ["greed-pride"]},
    ("rc-dutt-ramayana--the-ramayana-part-3-hanuman-finds-sita", "the-ramayana-part-3-hanuman-finds-sita"):
        {"add": ["animals", "quests", "legends"], "remove": ["magic", "underdogs", "kindness"]},
    ("dutt-ramayana--the-ramayana-part-4-the-bridge-to-lanka", "the-ramayana-part-4-the-bridge-to-lanka"):
        {"add": ["animals", "legends"], "remove": ["tricksters"]},
    ("rc-dutt-ramayana--the-ramayana-part-5-the-battle", "the-ramayana-part-5-the-battle"):
        {"add": ["monsters", "legends"], "remove": ["greed-pride", "quests"]},
    ("rc-dutt-ramayana--the-ramayana-part-6-rama-comes-home", "the-ramayana-part-6-rama-comes-home"):
        {"add": ["royalty", "family", "legends"], "remove": ["kindness", "greed-pride"]},
    ("ganguli-mahabharata--arjuna-sees-only-the-bird", "arjuna-sees-only-the-bird"):
        {"add": ["legends"], "remove": ["animals"]},
    ("ganguli-mahabharata--ekalavya-the-archer-who-taught-himself", "ekalavya-the-archer-who-taught-himself"):
        {"add": ["underdogs", "legends"], "remove": ["quests", "wishes"]},
    ("ganguli-mahabharata--nala-and-damayanti", "nala-and-damayanti"):
        {"add": ["animals", "legends"], "remove": ["gentle"]},
    ("ganguli-mahabharata--bhima-meets-hanuman", "bhima-meets-hanuman"):
        {"add": ["animals", "family", "legends"], "remove": ["kindness"]},
    ("ganguli-mahabharata--savitri-and-satyavan", "savitri-and-satyavan"):
        {"add": ["family", "legends"], "remove": ["kindness", "quests"]},
    ("ganguli-mahabharata--yudhishthira-and-the-yaksha", "yudhishthira-and-the-yaksha"):
        {"add": ["family", "legends"], "remove": ["kindness", "greed-pride"]},
}
for (_orig, _retold), _o in HINDU.items():
    OVERRIDES[_orig] = _o
    OVERRIDES[f"myths-hindu--{_retold}"] = _o
OVERRIDES["myths-hindu--how-ganesha-got-his-elephant-head"] = {"add": ["family", "legends"]}
OVERRIDES["myths-hindu--ganesha-and-kartikeya-race-around-the-world"] = {
    "add": ["family", "tricksters", "legends"], "remove": ["quests"]}
OVERRIDES["myths-hindu--durga-and-the-buffalo-demon"] = {"add": ["monsters", "legends"], "remove": ["ghosts"]}
# Tamil (both ‡): Murugan is sacred to Hindus, so no magic or ghosts.
OVERRIDES["myths-tamil--murugan-and-the-fruit-of-wisdom"] = {
    "add": ["family", "animals", "legends", "gentle"], "remove": ["magic", "ghosts", "quests"]}
OVERRIDES["myths-tamil--kannagi-and-the-anklet"] = {"add": ["royalty", "legends"]}
# Buddhist: the passage and its retelling share their themes, with the Hebrew Bible's rule (never
# "magic" or "ghosts"), and, as for the Bible and the Qur'an, no . The Jātaka tales
# are fables. A tale with no retelling has None in place of the retelling's slug.
BUDDHIST = {
    ("cowell-jataka--the-banyan-deer", "the-banyan-deer"):
        {"add": ["fables", "kindness"], "remove": ["wishes", "gentle"]},
    ("cowell-jataka--the-quails-and-the-net", "the-quails-and-the-net"):
        {"add": ["animals", "fables", "tricksters", "legends"], "remove": ["gentle"]},
    ("cowell-jataka--the-monkey-and-the-crocodile", None): {"add": ["fables"]},
    ("cowell-jataka--the-tortoise-who-talked-too-much", "the-tortoise-who-talked-too-much"):
        {"add": ["fables", "fools"]},
    ("cowell-jataka--the-hare-in-the-moon", "the-hare-in-the-moon"):
        {"add": ["fables", "kindness"]},
    ("cowell-jataka--the-hare-who-thought-the-world-was-ending", None):
        {"add": ["fables", "fools", "legends"], "remove": ["quests"]},
    ("cowell-jataka--the-monkey-kings-bridge", "the-monkey-kings-bridge"): {"add": ["fables", "kindness"]},
    ("rhys-davids-birth-stories--the-four-omens-and-the-great-renunciation", "prince-siddhartha-leaves-home"):
        {"add": ["royalty", "family"]},
    ("rhys-davids-birth-stories--the-victory-under-the-bo-tree", "the-buddha-under-the-bodhi-tree"):
        {"add": ["monsters"], "remove": ["gentle"]},
    ("carus-gospel-of-buddha--the-mustard-seed", None): {"add": ["family"]},
}
for (_orig, _retold), _o in BUDDHIST.items():
    OVERRIDES[_orig] = _o
    if _retold:
        OVERRIDES[f"myths-buddhist--{_retold}"] = _o
# Jain and Sikh: the same rules as BUDDHIST (no "magic", "ghosts" or ).
JAIN = {
    ("jacobi-jaina-sutras--the-fourteen-dreams", "queen-trishalas-fourteen-dreams"):
        {"add": ["royalty", "family", "legends", "gentle"], "remove": ["kindness", "quests"]},
    ("jacobi-jaina-sutras--arishtanemis-wedding-day", "arishtanemis-wedding-day"):
        {"add": ["animals", "kindness", "royalty", "legends"], "remove": ["quests"]},
}
SIKH = {
    ("macauliffe-sikh-religion--the-call-at-the-river-bein", "the-call-at-the-river-bein"):
        {"add": ["legends", "gentle"], "remove": ["ghosts", "quests", "kindness"]},
    ("macauliffe-sikh-religion--lalos-bread-and-malik-bhagos-feast", "lalos-bread-and-malik-bhagos-feast"):
        {"add": ["greed-pride", "legends"], "remove": ["quests"]},
    ("macauliffe-sikh-religion--the-hand-on-the-rock", "the-hand-on-the-rock"):
        {"add": ["greed-pride", "legends"], "remove": ["quests", "gentle"]},
}
for _prefix, _table in (("myths-jain", JAIN), ("myths-sikh", SIKH)):
    for (_orig, _retold), _o in _table.items():
        OVERRIDES[_orig] = OVERRIDES[f"{_prefix}--{_retold}"] = _o
# Sri Lanka, Nepal and Tibet. The lake of Nepal and Avalokiteshvara are sacred to Buddhists: no
# "magic", "ghosts" or .
OVERRIDES["hamilton-nepal--the-lake-of-nepal"] = OVERRIDES["myths-tibet-nepal--manjushri-and-the-lake-of-nepal"] = {
    "add": ["legends", "gentle"], "remove": ["ghosts"]}
OVERRIDES["myths-tibet-nepal--the-monkey-and-the-rock-ogress"] = {
    "add": ["legends"], "remove": ["ghosts"]}
OVERRIDES["myths-tibet-nepal--avalokiteshvaras-thousand-arms"] = {"add": ["kindness", "legends"], "remove": ["quests", "wishes"]}
OVERRIDES["myths-tibet-nepal--joru-wins-the-horse-race"] = {"add": ["legends"], "remove": ["gentle"]}
OVERRIDES["myths-sri-lanka--prince-vijaya-and-kuveni"] = {"add": ["monsters"]}
# Turkic, Mongol and Altai (all ‡ retellings in myths-turkic-mongol).
OVERRIDES["myths-turkic-mongol--asena-the-grey-wolf"] = {"add": ["legends"]}
OVERRIDES["myths-turkic-mongol--ergenekon"] = {"add": ["legends", "quests"]}
OVERRIDES["myths-turkic-mongol--basat-and-tepegoz"] = {"add": ["legends"], "remove": ["tricksters"]}
OVERRIDES["myths-turkic-mongol--young-manas"] = {"add": ["royalty", "legends"]}
OVERRIDES["myths-turkic-mongol--the-blue-wolf-and-the-fallow-doe"] = {"add": ["family", "legends"], "remove": ["underdogs"]}
OVERRIDES["myths-turkic-mongol--the-horse-head-fiddle"] = {"add": ["legends"]}
OVERRIDES["myths-turkic-mongol--ulgen-and-erlik"] = {"remove": ["quests"]}
# Chinese. Werner's and Wilhelm's originals share their retellings' themes (CHINESE pairs).
CHINESE = {
    ("werner-china--pan-ku-makes-the-world", "pangu-makes-the-world"):
        {"add": ["legends"], "remove": ["monsters", "quests", "magic"]},
    ("werner-china--nu-kua-repairs-the-heavens", "nuwa-mends-the-sky"):
        {"add": ["legends"], "remove": ["greed-pride", "quests"]},
    ("werner-china--the-divine-archer", "the-archer-and-the-lady-of-the-moon"):
        {"add": ["monsters", "quests", "legends"], "remove": ["ghosts", "royalty"]},
    ("werner-china--the-kitchen-god", "the-kitchen-god"): {"add": ["tricksters", "legends"], "remove": ["wishes"]},
    ("werner-china--the-eight-immortals-cross-the-sea", "the-eight-immortals-cross-the-sea"):
        {"add": ["magic", "monsters", "quests", "legends"], "remove": ["royalty"]},
    ("werner-china--the-monkey-king-part-5-the-journey-to-the-west", "the-monkey-king-part-5-the-journey-to-the-west"):
        {"add": ["animals", "monsters", "quests", "legends"], "remove": ["kindness", "royalty", "greed-pride", "wishes"]},
    ("wilhelm-chinese--notscha", "nezha"):
        {"add": ["magic", "monsters", "family", "legends"], "remove": ["ghosts", "underdogs", "royalty"]},
    ("wilhelm-chinese--the-monkey-king-part-2-the-iron-rod", "the-monkey-king-part-2-the-iron-rod"):
        {"add": ["animals", "monsters", "magic", "tricksters", "legends"], "remove": ["ghosts", "royalty"]},
}
for (_orig, _retold), _o in CHINESE.items():
    OVERRIDES[_orig] = OVERRIDES[f"myths-chinese--{_retold}"] = _o
for _sid, _o in {
    "wilhelm-chinese--the-herd-boy-and-the-weaving-maiden": {"add": ["animals"]},
    "wilhelm-chinese--the-monkey-king-part-1-the-stone-ape": {"add": ["magic"], "remove": ["royalty"]},
    "wilhelm-chinese--the-monkey-king-part-3-the-peaches-of-heaven": {"add": ["tricksters"], "remove": ["royalty"]},
    "wilhelm-chinese--the-monkey-king-part-4-the-buddhas-hand": {"remove": ["royalty", "tricksters"]},
    "chinese-sources--jingwei-fills-the-sea": {"add": ["animals"], "remove": ["quests", "underdogs"]},
    "chinese-sources--kuafu-chases-the-sun": {"add": ["legends", "quests"], "remove": ["monsters"]},
    "myths-chinese--fuxi-and-the-eight-trigrams": {"add": ["legends"], "remove": ["quests"]},
    "myths-chinese--shennong-tastes-a-hundred-herbs": {"add": ["legends", "gentle"]},
    "myths-chinese--cangjie-invents-writing": {"add": ["legends", "gentle"], "remove": ["ghosts"]},
    "myths-chinese--yu-tames-the-flood": {"add": ["quests"]},
    "myths-chinese--the-carp-leaps-the-dragon-gate": {"add": ["legends", "gentle"], "remove": ["monsters"]},
    "myths-chinese--lady-white-snake": {"add": ["family"], "remove": ["ghosts", "kindness"]},
    "myths-chinese--lady-meng-jiang": {"add": ["family"], "remove": ["kindness"]},
    "myths-chinese--the-butterfly-lovers": {"add": ["legends", "magic"], "remove": ["tricksters", "wishes", "kindness"]},
    "myths-chinese--the-great-race": {"add": ["tricksters", "gentle"], "remove": ["monsters", "kindness"]},
    "myths-chinese--nian-the-new-year-monster": {"add": ["legends"]},
}.items():
    OVERRIDES[_sid] = _o
# Japanese, Ainu and Ryukyuan: all sacred to living traditions, so never "magic" or "ghosts".
# Chamberlain's Kojiki passages share their retellings' themes.
JAPANESE = {
    ("chamberlain-kojiki--mount-tema-and-the-nether-distant-land", "okuninushi-and-his-brothers"):
        {"add": ["family", "quests", "animals", "legends"], "remove": ["royalty"]},
    ("chamberlain-kojiki--the-descent-of-the-august-grandchild", "ninigi-and-the-two-princesses"):
        {"add": ["royalty", "family", "legends"], "remove": ["gentle"]},
    ("chamberlain-kojiki--the-island-of-onogoro-and-the-land-of-hades", "izanagi-and-izanami"):
        {"add": ["family", "legends"], "remove": ["quests"]},
    ("chamberlain-kojiki--the-heavenly-rock-dwelling", "amaterasu-and-the-cave"):
        {"add": ["tricksters", "family", "legends"]},
}
for (_orig, _retold), _o in JAPANESE.items():
    OVERRIDES[_orig] = OVERRIDES[f"myths-japanese--{_retold}"] = _o
for _sid, _o in {
    "myths-japanese--the-moon-god-and-the-food-goddess": {"add": ["legends"], "remove": ["kindness"]},
    "ainu-sources--the-owl-gods-song": {"add": ["kindness", "greed-pride", "underdogs"]},
    "ainu-sources--the-hares-song": {"remove": ["fools"]},
    "ainu-sources--the-frogs-song": {"remove": ["fools"]},
    "ainu-sources--little-okikirmui-and-the-salmon": {"add": ["animals", "kindness"]},
    "ainu-sources--the-otters-song": {"add": ["animals"], "remove": ["family", "fools"]},
    "ainu-sources--the-marsh-shells-song": {"add": ["animals"], "remove": ["fools", "quests"]},
    "ryukyuan-sources--amamikyu-and-the-first-seeds": {"add": ["family"], "remove": ["underdogs"]},
}.items():
    OVERRIDES[_sid] = _o
# Korean and Vietnamese. Princess Bari is sacred to Korean shamans: no "magic" or "ghosts".
for _sid, _o in {
    "korean-sources--dangun": {"add": ["royalty"], "remove": ["quests"]},
    "korean-sources--bak-hyeokgeose": {"add": ["animals"], "remove": ["monsters"]},
    "korean-sources--jumong": {"add": ["animals", "underdogs", "quests"]},
    "vietnamese-sources--the-dragon-lord-and-the-fairy": {"add": ["family", "legends"], "remove": ["monsters"]},
    "vietnamese-sources--saint-giong": {"add": ["underdogs", "magic"], "remove": ["animals"]},
    "vietnamese-sources--the-square-cake-and-the-round-cake": {"add": ["family", "legends", "gentle"], "remove": ["ghosts"]},
    "vietnamese-sources--mai-an-tiem-and-the-watermelon": {"add": ["animals"], "remove": ["royalty"]},
    "vietnamese-sources--the-mountain-spirit-and-the-water-spirit": {"add": ["magic"], "remove": ["ghosts"]},
    "myths-korean--princess-bari": {"add": ["family", "kindness", "legends"], "remove": ["tricksters", "royalty"]},
    "myths-korean--the-sun-and-the-moon": {"add": ["animals", "tricksters", "monsters"], "remove": ["fools", "gentle"]},
    "myths-korean--heungbu-and-nolbu": {"add": ["animals", "magic", "legends"]},
    "myths-vietnamese--the-turtle-and-the-sword": {"add": ["royalty", "magic", "legends"]},
}.items():
    OVERRIDES[_sid] = _o
# Southeast Asia. Fansler's and Fleeson's tales share their retellings' themes.
SOUTHEAST_ASIA = {
    ("fansler-filipino--why-the-sun-shines-more-brightly-than-the-moon", "myths-filipino--why-the-sun-is-brighter-than-the-moon"):
        {"add": ["greed-pride"], "remove": ["magic", "quests"]},
    ("fleeson-laos--the-origin-of-lightning", "myths-southeast-asia--the-origin-of-lightning"):
        {"add": ["family", "legends", "kindness"], "remove": ["greed-pride"]},
    ("fleeson-laos--the-legend-of-the-rice", "myths-southeast-asia--why-rice-grains-are-small"):
        {"add": ["greed-pride", "legends"], "remove": ["quests"]},
    ("fleeson-laos--the-mountain-spirits-and-the-stone-mortars", "myths-southeast-asia--the-mountain-spirits-and-the-stone-mortars"):
        {"add": ["tricksters", "legends", "greed-pride"]},
}
for (_orig, _retold), _o in SOUTHEAST_ASIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "fansler-filipino--why-the-ocean-is-salty": {"remove": ["monsters", "quests"]},
    "fansler-filipino--the-monkey-and-the-turtle": {"add": ["tricksters", "greed-pride", "fables"]},
    "fleeson-laos--the-man-in-the-moon": {"add": ["greed-pride", "magic"]},
    "myths-filipino--malakas-and-maganda": {"add": ["legends"]},
    "myths-filipino--the-bakunawa-and-the-moons": {"add": ["monsters", "legends"], "remove": ["quests", "gentle"]},
    "myths-indonesian-malay--malin-kundang": {"add": ["greed-pride", "magic"], "remove": ["tricksters", "gentle"]},
    "myths-indonesian-malay--sang-kancil-and-the-crocodiles": {"add": ["fables"], "remove": ["royalty"]},
    "myths-indonesian-malay--the-princess-of-mount-ledang": {"add": ["magic", "legends"]},
    "myths-indonesian-malay--nyai-roro-kidul": {"add": ["family", "legends"], "remove": ["monsters"]},
    "myths-southeast-asia--mekhala-and-ramasoon": {"add": ["magic"], "remove": ["kindness"]},
    "myths-southeast-asia--khun-borom-and-the-great-gourd": {"add": ["royalty"]},
    "myths-southeast-asia--preah-thong-and-the-naga-princess": {"add": ["magic", "legends"]},
}.items():
    OVERRIDES[_sid] = _o
# Africa and the diaspora. Originals share their retellings' themes. Stories sacred to living
# traditions (Shango, Makeda, the Golden Stool, Obatala, Eshu, Mawu-Lisa, Enkai, Yemanja) never get
# "magic" or "ghosts", and Makeda, like the Bible's stories, not .
AFRICA = {
    ("dayrell-nigeria--why-the-sun-and-the-moon-live-in-the-sky", "myths-african--why-the-sun-and-moon-live-in-the-sky"):
        {"add": ["legends"], "remove": ["wishes"]},
    ("dayrell-nigeria--the-story-of-the-lightning-and-the-thunder", "myths-african--the-lightning-and-the-thunder"):
        {"add": ["animals", "legends"], "remove": ["quests"]},
    ("dayrell-nigeria--why-the-moon-waxes-and-wanes", "myths-african--why-the-moon-grows-and-shrinks"):
        {"add": ["kindness", "legends"]},
    ("rattray-hausa--the-giant-of-the-forest-and-the-cause-of-thunder", "myths-african--a-man-among-men"):
        {"add": ["greed-pride", "legends"], "remove": ["tricksters"]},
    ("ellis-yoruba--shango-and-the-fire-charm", "myths-african--shango-and-the-fire-charm"):
        {"add": ["family"], "remove": ["magic", "gentle"]},
    ("bleek-lloyd-bushman--the-children-throw-the-sleeping-sun-into-the-sky", "myths-african--the-children-who-threw-the-sun-into-the-sky"):
        {"add": ["family", "legends"], "remove": ["tricksters"]},
    ("bleek-reynard--the-origin-of-death", "myths-african--the-moon-and-the-hare"):
        {"add": ["tricksters", "legends"], "remove": ["quests", "gentle"]},
    ("bleek-reynard--why-the-jackal-has-a-black-stripe-on-his-back", "myths-african--why-the-jackal-has-a-black-back"):
        {"add": ["fables", "gentle"]},
    ("budge-kebra-nagast--makeda-queen-of-sheba-visits-solomon", "myths-african--makeda-queen-of-sheba"):
        {"add": ["kindness", "quests"], "remove": ["underdogs"]},
    ("jekyll-jamaica--annancy-and-brother-tiger", "myths-african-diaspora--anansi-and-brother-tiger"):
        {"add": ["tricksters", "fables"], "remove": ["family"]},
}
for (_orig, _retold), _o in AFRICA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "myths-african--anansi-and-the-pot-of-wisdom": {"add": ["tricksters", "greed-pride"], "remove": ["quests"]},
    "myths-african--why-anansi-hides-in-the-corners": {"add": ["tricksters"], "remove": ["kindness"]},
    "ellis-yoruba--tortoise-rides-the-elephant-to-town": {"add": ["tricksters"], "remove": ["family", "fools"]},
    "ellis-yoruba--tortoise-and-the-rock-of-yams": {"add": ["tricksters", "greed-pride"]},
    "callaway-amazulu--unkulunkulu-the-chameleon-and-the-lizard": {"add": ["animals", "legends"], "remove": ["quests"]},
    "theal-xhosa--the-birth-of-hlakanyana": {"add": ["tricksters", "magic"], "remove": ["animals"]},
    "myths-african--anansi-and-the-sky-gods-stories": {"add": ["tricksters"], "remove": ["magic", "legends"]},
    "myths-african--the-golden-stool": {"add": ["legends"]},
    "myths-african--obatala-makes-the-earth": {"add": ["animals", "legends"]},
    "myths-african--eshus-hat": {"add": ["tricksters"], "remove": ["royalty"]},
    "myths-african--mawu-lisa-and-the-rainbow-serpent": {"add": ["monsters", "legends"], "remove": ["magic", "kindness", "quests", "gentle"]},
    "myths-african--bayajidda-and-the-snake-of-daura": {"add": ["monsters", "legends"], "remove": ["animals"]},
    "myths-african--sundiata-the-lion-king": {"add": ["underdogs", "legends"], "remove": ["animals"]},
    "myths-african--gikuyu-and-mumbi": {"add": ["family", "legends"]},
    "myths-african--enkai-and-the-cattle": {"add": ["animals", "legends"], "remove": ["quests"]},
    "myths-african--kintu-and-nambi": {"add": ["family", "quests"]},
    "myths-african--mwindo": {"add": ["quests", "legends"], "remove": ["kindness"]},
    "myths-african--liongo-the-poet-warrior": {"add": ["legends"]},
    "myths-african--the-banana-and-the-moon": {"add": ["family", "legends"]},
    "myths-african--litaolane-and-the-monster": {"add": ["magic", "legends"], "remove": ["quests"]},
    "myths-african-diaspora--bouki-and-malice": {"add": ["animals", "tricksters", "greed-pride", "fables"]},
    "myths-african-diaspora--brer-rabbit-and-the-tar-baby": {"add": ["fables"]},
    "myths-african-diaspora--yemanja-mother-of-the-sea": {"add": ["legends"], "remove": ["quests", "wishes"]},
}.items():
    OVERRIDES[_sid] = _o
# North America. Originals share their retellings' themes. Stories sacred to living traditions
# (Scarface, the Twins, Sedna, Sky Woman, the Hopi origin, the Peacemaker, Morning Star) never get
# "magic" or "ghosts".
NORTH_AMERICA = {
    ("mooney-cherokee--how-the-world-was-made", "how-the-world-was-made"):
        {"add": ["animals", "legends"], "remove": ["quests"]},
    ("mooney-cherokee--the-first-fire", "the-first-fire"):
        {"add": ["underdogs", "legends"], "remove": ["quests"]},
    ("mooney-cherokee--the-milky-way", "where-the-dog-ran"): {"add": ["legends"]},
    ("mooney-cherokee--why-the-possums-tail-is-bare", "why-the-possums-tail-is-bare"):
        {"add": ["animals", "fables"], "remove": ["wishes"]},
    ("mooney-cherokee--the-rabbit-and-the-tar-wolf", "the-rabbit-and-the-tar-wolf"):
        {"add": ["tricksters", "fables"], "remove": ["gentle"]},
    ("leland-algonquin--glooskap-and-the-great-bull-frog", "glooskap-and-the-great-bull-frog"):
        {"add": ["wishes", "legends"], "remove": ["quests"]},
    ("schoolcraft-hiawatha--mondawmin-or-the-origin-of-corn", "mondawmin"):
        {"add": ["family", "legends", "magic"], "remove": ["ghosts"]},
    ("schoolcraft-hiawatha--the-boy-who-snared-the-sun", "the-boy-who-snared-the-sun"):
        {"add": ["animals", "underdogs", "magic", "legends"]},
    ("boas-central-eskimo--sedna-and-the-fulmar", "sedna-mother-of-the-sea"):
        {"add": ["animals", "legends"], "remove": ["tricksters", "greed-pride"]},
    ("voth-hopi--the-origin-myth-of-the-hopi", "spider-woman-and-the-first-people"):
        {"add": ["legends"], "remove": ["quests"]},
    ("hewitt-iroquoian--the-woman-who-fell-from-the-sky", "sky-woman"):
        {"add": ["animals", "family", "legends"], "remove": ["quests"]},
}
NORTH_AMERICA[("cushing-zuni--the-genesis-of-the-worlds", "the-zuni-emergence")] = {
    "add": ["legends"], "remove": ["gentle"]}
for (_orig, _retold), _o in NORTH_AMERICA.items():
    OVERRIDES[_orig] = OVERRIDES[f"myths-north-american--{_retold}"] = _o
for _sid, _o in {
    "zitkala-sa-legends--iktomi-and-the-ducks": {"add": ["tricksters", "fables"], "remove": ["magic"]},
    "zitkala-sa-legends--iktomis-blanket": {"add": ["tricksters", "greed-pride"], "remove": ["family", "ghosts"]},
    "zitkala-sa-legends--iktomi-and-the-muskrat": {"add": ["animals", "tricksters", "greed-pride", "fables"], "remove": ["gentle"]},
    "eastman-wigwam--the-buffalo-and-the-field-mouse": {"add": ["fables", "tricksters"]},
    "grinnell-blackfoot--old-man-makes-the-world": {"add": ["animals", "tricksters", "legends"], "remove": ["quests"]},
    "grinnell-blackfoot--scarface": {"add": ["underdogs", "legends"]},
    "leland-algonquin--glooskap-and-the-baby": {"add": ["family", "gentle"], "remove": ["magic", "monsters", "ghosts"]},
    "matthews-navaho--the-twins-go-to-the-house-of-the-sun": {"add": ["monsters", "legends"], "remove": ["tricksters"]},
    "myths-north-american--the-peacemaker": {"add": ["kindness", "legends"]},
    "myths-north-american--raven-steals-the-light": {"add": ["magic"], "remove": ["quests"]},
    "myths-north-american--coyote-steals-fire": {"add": ["tricksters", "legends"]},
    "myths-north-american--thunderbird-and-whale": {"remove": ["ghosts"]},
    "myths-north-american--morning-star-and-evening-star": {"add": ["legends"], "remove": ["family"]},
    "myths-north-american--the-seven-sisters-and-the-rock-tower": {"add": ["magic", "legends"], "remove": ["monsters"]},
}.items():
    OVERRIDES[_sid] = _o
# Latin America. Originals share their retellings' themes. Stories sacred to living traditions (the
# K'iche' people of wood and of maize, the Hero Twins, Pachamama) never get "magic" or "ghosts".
LATIN_AMERICA = {
    ("spence-mexico-peru--the-people-of-wood", "myths-mesoamerican--the-people-of-wood"):
        {"add": ["animals", "legends"], "remove": ["family"]},
    ("spence-mexico-peru--the-people-of-maize-and-the-first-sunrise", "myths-mesoamerican--the-people-of-maize"):
        {"add": ["legends"], "remove": ["gentle"]},
    ("spence-mexico-peru--vukub-cakix-the-great-macaw", "myths-mesoamerican--vukub-cakix-the-proud-macaw"):
        {"add": ["tricksters", "monsters", "greed-pride", "legends"], "remove": ["kindness"]},
    ("spence-mexico-peru--the-ball-game-and-the-princess-of-xibalba", "myths-mesoamerican--the-princess-of-xibalba"):
        {"add": ["tricksters", "royalty", "family", "magic", "legends"], "remove": ["fools"]},
    ("spence-mexico-peru--the-hero-twins-in-xibalba", "myths-mesoamerican--the-hero-twins-in-xibalba"):
        {"add": ["tricksters", "animals", "family", "legends", "underdogs"]},
    ("spence-mexico-peru--quetzalcoatl-leaves-tollan", "myths-mesoamerican--quetzalcoatl-leaves-tollan"):
        {"add": ["tricksters", "greed-pride", "legends"]},
    ("spence-mexico-peru--the-founding-of-mexico", "myths-mesoamerican--the-eagle-on-the-cactus"):
        {"add": ["animals", "legends"]},
    ("spence-mexico-peru--the-birth-of-huitzilopochtli", "myths-mesoamerican--the-birth-of-huitzilopochtli"):
        {"add": ["family", "legends"], "remove": ["ghosts"]},
    ("spence-mexico-peru--the-coming-of-manco-ccapac", "myths-andean--manco-capac-and-the-golden-wedge"):
        {"add": ["kindness", "legends"], "remove": ["family"]},
    ("alexander-latin-american--the-caves-the-gourd-and-the-sea", "myths-south-american--the-caves-the-gourd-and-the-sea"):
        {"add": ["magic", "family", "legends"]},
    ("alexander-latin-american--the-fifth-sun", "myths-mesoamerican--the-fifth-sun"):
        {"add": ["underdogs", "legends"], "remove": ["quests", "gentle"]},
    ("alexander-latin-american--the-bones-from-the-underworld", "myths-mesoamerican--the-bones-from-the-underworld"):
        {"add": ["magic", "legends"]},
    ("alexander-latin-american--sigu-and-the-tree-of-all-fruits", "myths-south-american--sigu-and-the-tree-of-all-fruits"):
        {"add": ["animals", "tricksters", "greed-pride", "legends"],
         "remove": ["ghosts", "kindness", "quests"]},
    ("alexander-latin-american--mani-and-the-manioc", "myths-south-american--mani-and-the-manioc"):
        {"add": ["family", "magic", "legends"]},
    ("alexander-latin-american--the-sun-the-moon-and-the-amazon", "myths-south-american--the-sun-the-moon-and-the-amazon"):
        {"add": ["legends", "gentle"], "remove": ["quests"]},
    ("avila-huarochiri--coniraya-and-cavillaca", "myths-andean--coniraya-and-cavillaca"):
        {"add": ["tricksters", "animals", "magic", "legends"], "remove": ["quests", "gentle"]},
    ("avila-huarochiri--the-llama-who-warned-of-the-flood", "myths-andean--the-llama-who-warned-of-the-flood"):
        {"add": ["animals", "legends"], "remove": ["fools"]},
    ("sarmiento-incas--viracocha-makes-the-world", "myths-andean--viracocha-makes-the-world"):
        {"add": ["magic", "legends"], "remove": ["quests"]},
    ("alexander-latin-american--bochica-and-the-flood-of-bogota", "myths-andean--bochica-and-the-flood"):
        {"add": ["magic", "legends"], "remove": ["tricksters", "gentle"]},
}
for (_orig, _retold), _o in LATIN_AMERICA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "spence-mexico-peru--the-earth-giants": {"add": ["tricksters", "legends"]},
    "myths-mesoamerican--quetzalcoatl-and-the-mountain-of-food": {"add": ["magic"]},
    "myths-mesoamerican--the-volcanoes": {"add": ["legends"], "remove": ["kindness"]},
    "myths-andean--pachamama": {"add": ["legends"], "remove": ["quests", "family"]},
    "myths-south-american--how-night-came": {"add": ["magic", "legends"], "remove": ["quests"]},
    "myths-south-american--the-guarana-eyes": {"add": ["family", "magic", "legends"],
                                               "remove": ["ghosts"]},
    "myths-south-american--the-curupira": {"add": ["animals", "magic", "legends"]},
    "myths-south-american--trentren-and-caicai": {"add": ["monsters", "legends"],
                                                  "remove": ["gentle"]},
    "myths-south-american--the-iara": {"add": ["magic", "legends"], "remove": ["wishes"]},
}.items():
    OVERRIDES[_sid] = _o
# Polynesia. Originals share their retellings' themes. Stories sacred to living traditions (Rangi and
# Papa, Tawhiri-ma-tea, Tane and the first woman, the Kumulipo, the two Pele stories) never get
# "magic" or "ghosts".
POLYNESIA = {
    ("grey-polynesian--rangi-and-papa", "myths-polynesian--rangi-and-papa"):
        {"add": ["family", "legends"]},
    ("grey-polynesian--tawhiri-ma-tea-makes-war-on-his-brothers", "myths-polynesian--tawhiri-ma-tea"):
        {"add": ["animals", "legends"], "remove": ["quests"]},
    ("grey-polynesian--maui-finds-his-parents", "myths-polynesian--maui-finds-his-parents"):
        {"add": ["tricksters", "family", "magic", "legends"], "remove": ["kindness"]},
    ("grey-polynesian--maui-and-the-sun", "myths-polynesian--maui-and-the-sun"):
        {"add": ["tricksters", "magic", "legends"]},
    ("grey-polynesian--maui-fishes-up-the-land", "myths-polynesian--maui-fishes-up-the-land"):
        {"add": ["tricksters", "magic", "family", "legends"]},
    ("grey-polynesian--maui-brings-fire", "myths-polynesian--maui-brings-fire"):
        {"add": ["tricksters", "magic", "legends"], "remove": ["gentle"]},
    ("grey-polynesian--the-death-of-maui", "myths-polynesian--the-death-of-maui"):
        {"add": ["tricksters", "animals", "legends"], "remove": ["quests", "underdogs"]},
    ("grey-polynesian--hinemoa", "myths-polynesian--hinemoa"): {"add": ["family", "legends"]},
    ("liliuokalani-kumulipo--the-kumulipo-the-first-era", "myths-polynesian--the-kumulipo"):
        {"add": ["animals", "legends"], "remove": ["quests"]},
    ("westervelt-maui--hina-the-woman-in-the-moon", "myths-polynesian--hina-the-woman-in-the-moon"):
        {"add": ["family", "magic", "legends"]},
    ("westervelt-volcanoes--how-pele-came-to-hawaii", "myths-polynesian--how-pele-came-to-hawaii"):
        {"add": ["family", "legends"], "remove": ["underdogs"]},
    ("westervelt-volcanoes--pele-and-the-snow-goddess", "myths-polynesian--pele-and-the-snow-goddess"):
        {"add": ["legends"], "remove": ["underdogs"]},
    ("thrum-hawaiian--pi-and-the-menehunes", "myths-polynesian--pi-and-the-menehunes"):
        {"add": ["magic", "legends"]},
    ("pratt-samoan-creation--tangaloa-and-the-rock", "myths-polynesian--tangaloa-and-the-rock"):
        {"add": ["legends"], "remove": ["quests", "ghosts"]},
    ("thomson-easter-island--hotu-matua-comes-to-rapa-nui", "myths-polynesian--hotu-matua"):
        {"add": ["quests", "legends"], "remove": ["underdogs"]},
}
for (_orig, _retold), _o in POLYNESIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "westervelt-maui--maui-snares-the-sun": {"add": ["tricksters", "magic", "legends"]},
    "westervelt-maui--sina-and-the-eel": {"add": ["animals", "legends"]},
    "myths-polynesian--tane-and-the-first-woman": {"add": ["legends"], "remove": ["quests"]},
    "myths-polynesian--kupe-and-the-octopus": {"add": ["animals", "monsters", "quests", "legends"]},
    "myths-polynesian--pania-of-the-reef": {"add": ["magic", "family", "legends"]},
    "myths-polynesian--taaroa": {"add": ["legends"], "remove": ["quests"]},
    "myths-polynesian--the-birdman-race": {"add": ["animals"]},
}.items():
    OVERRIDES[_sid] = _o
# Australia, Melanesia and Micronesia. Parker's Yuwaalaraay stories and the Gunai Tiddalik are sacred
# to living traditions and never get "magic" or "ghosts".
OCEANIA = {
    ("parker-australian--the-fire-makers", "myths-australian--the-fire-makers"):
        {"add": ["animals", "tricksters", "legends"]},
    ("parker-australian--bahloo-the-moon-and-the-daens", "myths-australian--bahloo-the-moon"):
        {"add": ["animals", "legends"]},
    ("parker-australian--mayrah-the-wind-that-blows-the-winter-away", "myths-australian--mayrah"):
        {"add": ["animals", "legends", "gentle"]},
    ("parker-australian--the-galah-and-oolah-the-lizard", "myths-australian--the-galah-and-the-lizard"):
        {"add": ["animals", "greed-pride"], "remove": ["kindness"]},
}
for (_orig, _retold), _o in OCEANIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "parker-australian--dinewan-the-emu-and-goomblegubbon-the-bustard":
        {"add": ["animals", "fables"]},
    "parker-australian--goolahwilleel-the-topknot-pigeons": {"add": ["tricksters"]},
    "bogoras-chukchee--raven-makes-the-world": {"add": ["legends"], "remove": ["quests"]},
    "myths-australian--tiddalik": {"add": ["legends"], "remove": ["fools"]},
    "myths-melanesian-micronesian--qat-buys-the-night": {"add": ["magic", "legends"],
                                                         "remove": ["family", "quests"]},
    "myths-melanesian-micronesian--to-kabinana-and-to-karvuvu": {"add": ["magic", "legends"]},
    "myths-melanesian-micronesian--ndengei": {"add": ["monsters"], "remove": ["gentle"]},
    "myths-melanesian-micronesian--nareau-the-spider": {"add": ["magic", "legends"]},
    "myths-melanesian-micronesian--olofat-brings-fire": {"add": ["magic"],
                                                         "remove": ["greed-pride"]},
}.items():
    OVERRIDES[_sid] = _o
# --- end of per-shelf overrides ---
# Stories whose only themes were the old "How things came to be" or "Gods & heroes", where the
# strongest-signal fallback picks the wrong one.
for _sid, _o in {
    "lang-blue--why-the-sea-is-salt": {"add": ["magic", "wishes"], "remove": ["family"]},
    "hawthorne-tanglewood--the-pomegranate-seeds": {"add": ["family"]},
    "myths-greek--pyramus-and-thisbe": {"add": ["family"], "remove": ["animals"]},
    "bulfinch-fable--pyramus-and-thisbe": {"add": ["family"], "remove": ["quests"]},
    "myths-greek--daedalus-and-icarus": {"add": ["family"], "remove": ["royalty"]},
    "bulfinch-fable--the-fall-of-troy": {"add": ["tricksters"], "remove": ["greed-pride"]},
    "macaulay-lays--horatius": {"add": ["underdogs"]},
    "thorpe-elder-edda--the-lay-of-fafnir": {"add": ["monsters"], "remove": ["animals"]},
    "budge-gilgamish--the-death-of-enkidu": {"add": ["legends"], "remove": ["kindness"]},
}.items():
    _prev = OVERRIDES.get(_sid, {})
    OVERRIDES[_sid] = {k: _prev.get(k, []) + _o.get(k, []) for k in ("add", "remove")}
OVERRIDES["jps-1917--cain-and-abel"] = {"add": ["family", "legends"]}
OVERRIDES["jps-1917--jacob-wrestles-with-the-angel"] = {"add": ["family", "legends"]}


def words(text):
    return len(text.split())


def culture_of(story):
    if story["id"] in STORY_CULTURE:
        return STORY_CULTURE[story["id"]]
    if story["collectionId"] == "lang-blue":
        if story["id"] in LANG_NO_ORIGIN:
            return LANG_NO_ORIGIN[story["id"]]
        origin = (story.get("origin") or "").lower()
        for pattern, culture in ORIGIN_CULTURE:
            if re.search(pattern, origin):
                return culture
        raise SystemExit(f"No culture for {story['id']} (origin {story.get('origin')!r})")
    return COLLECTION_CULTURE[story["collectionId"]]


def themes_of(story):
    text = " ".join(b.get("text", "") for b in story["blocks"]).lower()
    title = story["title"].lower()
    n = max(words(text), 1)
    scores = {}
    found = set()
    for theme, pattern in VOCAB.items():
        density = len(re.findall(pattern, text)) * 1000 / n
        scores[theme] = density / THRESHOLD[theme]
        if density >= THRESHOLD[theme] or re.search(pattern, title):
            found.add(theme)
    col = story["collectionId"]
    if col == "aesop":
        found.add("fables")
    if col == "potter":
        found.add("animals")
    scary = len(re.findall(SCARY, text)) * 1000 / n
    if scary < 1.0 and "mature-themes" not in story["flags"] and not {"monsters", "ghosts"} & found:
        found.add("gentle")
    o = OVERRIDES.get(story["id"], {})
    found |= set(o.get("add", []))
    found -= set(o.get("remove", []))
    for t in o.get("remove", []):  # a removed theme is never the fallback either
        scores.pop(t, None)
    return found, scores


def hand_table(index):
    """HAND_THEMES and STORY_THEMES as story id -> themes; an original takes its retelling's."""
    by_id = {e["id"]: e for e in index["stories"]}
    known = set(THEME_ORDER)
    table = {}

    def add(sid, theme, where):
        e = by_id.get(sid)
        if not e or e.get("simplifiedId"):
            raise SystemExit(f"{where}: {sid} is not a listed story")
        if theme not in known:
            raise SystemExit(f"{where}: unknown theme {theme!r} for {sid}")
        table.setdefault(sid, set()).add(theme)

    for theme, ids in HAND_THEMES.items():
        for sid in ids.split():
            add(sid, theme, f"HAND_THEMES[{theme!r}]")
    for sid, themes in STORY_THEMES.items():
        for theme in themes.split():
            add(sid, theme, f"STORY_THEMES[{sid!r}]")
    untyped = [e["id"] for e in index["stories"] if e["collectionId"] not in TALE_COLLECTIONS
               and not e.get("simplifiedId") and e["id"] not in table]
    if untyped:
        raise SystemExit(f"Myths with no hand-assigned kind of story: {untyped}")
    for e in index["stories"]:
        if e.get("simplifiedId") and e["simplifiedId"] in table:
            table[e["id"]] = table[e["simplifiedId"]]
    return table


def published_themes(story, entry, found, scores, hand):
    """Rules and OVERRIDES, except for HAND_ONLY (and tricksters on the mythology shelf)."""
    myth = entry["collectionId"] not in TALE_COLLECTIONS or entry.get("simplifiedId")
    ruled = HAND_ONLY | ({"tricksters"} if myth else set())
    themes = (set(found) - ruled) | hand
    if story.get("livingTradition"):
        themes.add("legends")
    if "land-of-the-dead" in themes:
        themes.discard("gentle")
    if not themes:  # every story gets at least one theme: its strongest rule-based signal
        themes.add(max((t for t in scores if t not in ruled), key=scores.get))
    return sorted(themes, key=THEME_ORDER.index)


def main():
    index = json.loads((ROOT / "index.json").read_text())
    hand = hand_table(index)
    stories = {}
    for entry in index["stories"]:
        story = json.loads((ROOT / "stories" / f"{entry['id']}.json").read_text())
        found, scores = themes_of(story)
        themes = published_themes(story, entry, found, scores, hand.get(entry["id"], set()))
        stories[entry["id"]] = {"cultures": [culture_of(story)], "themes": themes}
    missing = [c for c, _ in CULTURES if c not in REGION_OF]
    stray = set(REGION_OF) - {c for c, _ in CULTURES}
    if missing or stray:
        raise SystemExit(f"Cultures without a region: {missing}; unknown cultures in REGIONS: {sorted(stray)}")
    out = {
        "schemaVersion": 1,
        "regions": [{"id": i, "label": l} for i, l, _ in REGIONS],
        "cultures": [{"id": i, "label": l, "region": REGION_OF[i]} for i, l in CULTURES],
        "themeGroups": [{"id": i, "label": l} for i, l in THEME_GROUPS],
        "themes": [{"id": i, "label": l, "group": g} for i, l, g in THEMES],
        "mythCollections": [c["id"] for c in index["collections"] if c["id"] not in TALE_COLLECTIONS],
        "stories": stories,
    }
    # One story per line keeps diffs reviewable without the bulk of full indentation.
    lines = [
        "{",
        '"schemaVersion": 1,',
        f'"regions": {json.dumps(out["regions"], ensure_ascii=False)},',
        f'"cultures": {json.dumps(out["cultures"], ensure_ascii=False)},',
        f'"themeGroups": {json.dumps(out["themeGroups"], ensure_ascii=False)},',
        f'"themes": {json.dumps(out["themes"], ensure_ascii=False)},',
        f'"mythCollections": {json.dumps(out["mythCollections"])},',
        '"stories": {',
        ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in stories.items()),
        "}",
        "}",
    ]
    (ROOT / "tags.json").write_text("\n".join(lines) + "\n")
    print(f"tagged {len(stories)} stories")


if __name__ == "__main__":
    main()
