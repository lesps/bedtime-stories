#!/usr/bin/env python3
"""Generates public/compendium/tags.json: culture and theme tags for every story.

Cultures come from the collection, refined by each story's `origin` (Lang's Blue Fairy Book mixes
French, Norwegian, German, Arabian Nights and other sources) or set per story in STORY_CULTURE. Themes come from vocabulary scoring
over the full text and title, collection rules, and the OVERRIDES table below, which records
hand-review decisions. Like the content flags, this is an editorial first pass.

Run from the repo root: python3 tools/tag_stories.py
"""
import json
import re
from pathlib import Path

ROOT = Path("public/compendium")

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
    ("east-asia", "East Asia", "chinese japanese ainu ryukyuan korean"),
    ("southeast-asia", "Southeast Asia", "vietnamese filipino indonesian malay thai lao khmer"),
    ("africa", "Africa and the diaspora",
     "efik hausa yoruba akan fon mande kikuyu maasai ganda nyanga swahili ethiopian malagasy zulu xhosa "
     "sotho san khoekhoe jamaican african-american haitian afro-brazilian"),
    ("north-america", "North America",
     "cherokee dakota blackfoot wabanaki ojibwe dine inuit haudenosaunee hopi haida karuk quileute pawnee kiowa"),
    ("latin-america", "Mexico, Central and South America",
     "kiche mexica mexican taino inca huarochiri quechua-aymara akawaio tupi satere-mawe mapuche"),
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

THEMES = [
    ("animals", "Animals"),
    ("fables", "Fables with a moral"),
    ("tricksters", "Tricksters & clever escapes"),
    ("kindness", "Kindness rewarded"),
    ("greed-pride", "Greed & pride punished"),
    ("royalty", "Kings, queens & castles"),
    ("magic", "Magic & enchantment"),
    ("monsters", "Giants, witches & monsters"),
    ("family", "Brothers, sisters & family"),
    ("how-things-began", "How things came to be"),
    ("fools", "Fools & silly folk"),
    ("quests", "Journeys & quests"),
    ("wishes", "Wishes & bargains"),
    ("underdogs", "Youngest & underdogs"),
    ("legends", "Faith & legends"),
    ("ghosts", "Ghosts & spirits"),
    ("gentle", "Gentle & cosy"),
    ("gods-heroes", "Gods & heroes"),
]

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
    "myths-south-american--the-caves-the-gourd-and-the-sea": "taino",
    "myths-south-american--sigu-and-the-tree-of-all-fruits": "akawaio",
    "myths-south-american--the-guarana-eyes": "satere-mawe",
    "myths-south-american--trentren-and-caicai": "mapuche",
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

# Myth collections: every story gets the gods-heroes theme.
MYTH_COLLECTIONS = {
    "ganguli-mahabharata",
    "dutt-vishnu-purana",
    "dutt-ramayana",
    "bharati-krishna",
    "rc-dutt-ramayana",
    "myths-hindu",
    "myths-tamil",
    "myths-armenian",
    "zimmern-kings",
    "darmesteter-avesta",
    "myths-persian",
    "hawthorne-tanglewood",
    "kingsley-heroes",
    "bulfinch-fable",
    "myths-greek",
    "hesiod-hymns",
    "church-virgil",
    "church-livy",
    "macaulay-lays",
    "myths-roman",
    "greek-sources",
    "latin-sources",
    "thorpe-elder-edda",
    "blackwell-prose-edda",
    "lang-red",
    "norse-sources",
    "myths-norse",
    "baldwin-siegfried",
    "bulfinch-chivalry",
    "pyle-robin-hood",
    "marshall-english-literature",
    "quiller-couch-cornwall",
    "joyce-celtic-romances",
    "stephens-irish-fairy-tales",
    "hull-cuchulain",
    "myths-irish",
    "guest-mabinogion",
    "myths-welsh",
    "lang-romance",
    "geoffrey-british-history",
    "myths-arthurian",
    "eivind-finnish",
    "kirby-esthonia",
    "myths-finnic",
    "myths-baltic",
    "lutzow-prague",
    "petrovitch-serbian",
    "myths-west-slavic",
    "myths-balkan",
    "hungarian-sources",
    "myths-hungarian",
    "myths-caucasus",
    "webster-basque",
    "myths-basque",
    "budge-legends",
    "budge-book-of-the-dead",
    "spence-egypt",
    "myths-egyptian",
    "budge-babylonian-creation",
    "budge-gilgamish",
    "mackenzie-babylonia",
    "jastrow-babylonia",
    "myths-mesopotamian",
    "myths-hittite-canaanite",
    "myths-turkic-mongol",
    "werner-china",
    "wilhelm-chinese",
    "chinese-sources",
    "myths-chinese",
    "chamberlain-kojiki",
    "myths-japanese",
    "ainu-sources",
    "ryukyuan-sources",
    "korean-sources",
    "myths-korean",
    "vietnamese-sources",
    "myths-vietnamese",
    "spence-mexico-peru",
    "alexander-latin-american",
    "avila-huarochiri",
    "sarmiento-incas",
    "myths-mesoamerican",
    "myths-andean",
    "myths-south-american",
    "grey-polynesian",
    "liliuokalani-kumulipo",
    "westervelt-maui",
    "westervelt-volcanoes",
    "thrum-hawaiian",
    "pratt-samoan-creation",
    "thomson-easter-island",
    "myths-polynesian",
    "parker-australian",
    "myths-australian",
    "myths-melanesian-micronesian",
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

W = r"\b(?:{})\b"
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
    "hesiod-hymns--the-theogony": {"add": ["how-things-began", "monsters"]},
    "myths-greek--zeus-and-the-titans": {"add": ["how-things-began", "monsters"], "remove": ["gentle"]},
    "myths-greek--odysseus-comes-home": {"add": ["royalty"]},  # king and queen of Ithaca; sits at the threshold
    "myths-greek--apollo-is-born": {"add": ["how-things-began"]},
    "hesiod-hymns--hymn-to-dionysus": {"add": ["magic", "animals"], "remove": ["quests"]},
    "myths-greek--dionysus-and-the-pirates": {"add": ["magic", "animals"], "remove": ["fools"]},
    # Roman (part 4).
    "bulfinch-fable--the-roman-gods": {"add": ["how-things-began"], "remove": ["ghosts"]},
    "myths-roman--janus-and-the-gods-of-rome": {"add": ["how-things-began"], "remove": ["kindness"]},
    "bulfinch-fable--cupid-and-psyche": {"add": ["magic"]},
    "myths-roman--cupid-and-psyche": {"add": ["magic"], "remove": ["monsters"]},
    "macaulay-lays--horatius": {"remove": ["greed-pride"]},
    "myths-roman--romulus-and-remus": {"add": ["animals", "how-things-began"]},
    "myths-roman--aeneas-and-turnus": {"remove": ["wishes"]},
    # Claude's translations (part 4): Sisyphus is the craftiest of men; Tages begins Etruscan
    # divination, and Cicero's scoffing ("foolish") is not a fools tale.
    "greek-sources--sisyphus-and-tantalus": {"add": ["tricksters"]},
    "myths-greek--sisyphus-and-tantalus": {"add": ["tricksters"]},
    "latin-sources--tages": {"add": ["how-things-began"], "remove": ["tricksters", "fools"]},
    "myths-roman--tages-the-child-from-the-furrow": {"add": ["how-things-began"]},
    # Norse (part 5): creation myths, tricksters, and corrections to the word counts.
    "blackwell-prose-edda--the-beginning-of-the-world": {"add": ["how-things-began"], "remove": ["quests"]},
    "myths-norse--the-beginning-of-the-world": {"add": ["how-things-began"], "remove": ["quests"]},
    "blackwell-prose-edda--the-ash-yggdrasil": {"add": ["how-things-began"]},
    "myths-norse--yggdrasil-and-odin-s-eye": {"add": ["how-things-began"], "remove": ["quests"]},
    "blackwell-prose-edda--night-and-day-sun-and-moon": {"add": ["how-things-began"]},
    "myths-norse--the-sun-and-moon-chased-by-wolves": {"add": ["how-things-began"], "remove": ["quests"]},
    "myths-norse--the-giant-who-built-the-wall": {"add": ["tricksters"], "remove": ["quests"]},
    "blackwell-prose-edda--the-horse-sleipnir": {"add": ["tricksters"], "remove": ["kindness", "wishes"]},
    "norse-sources--sif-s-golden-hair": {"add": ["tricksters", "magic"]},
    "myths-norse--sif-s-golden-hair": {"add": ["tricksters"], "remove": ["gentle"]},
    "thorpe-elder-edda--the-lay-of-alvis": {"add": ["tricksters"], "remove": ["quests"]},
    "myths-norse--thor-and-the-clever-dwarf": {"remove": ["quests", "wishes"]},
    "myths-norse--skadi-chooses-a-husband": {"remove": ["fools"]},
    "blackwell-prose-edda--frey-and-gerda": {"remove": ["wishes"]},
    "myths-norse--the-death-of-baldur": {"remove": ["wishes"]},
    "blackwell-prose-edda--how-thor-went-fishing-for-the-midgard-serpent": {"remove": ["how-things-began"]},
    "blackwell-prose-edda--the-punishment-of-loki": {"add": ["tricksters"]},
    "thorpe-elder-edda--the-vala-s-prophecy": {"add": ["how-things-began"], "remove": ["ghosts"]},
    "myths-norse--what-the-wise-woman-saw": {"add": ["how-things-began"], "remove": ["quests"]},
    # German shelf: the Siegfried retellings are hero legends; Baldwin's chapters get gods-heroes
    # from MYTH_COLLECTIONS.
    "myths-german--siegfried-forges-a-sword": {"add": ["gods-heroes"]},
    "myths-german--siegfried-and-the-horse-greyfell": {"add": ["gods-heroes"]},
    "myths-german--the-curse-of-the-dwarf-s-gold": {"add": ["gods-heroes"]},
    "myths-german--siegfried-and-the-dragon-fafnir": {"add": ["gods-heroes"]},
    "myths-german--siegfried-wakes-brunhild": {"add": ["gods-heroes"]},
    "myths-german--siegfried-and-the-nibelung-treasure": {"add": ["gods-heroes"]},
    "myths-german--the-death-of-siegfried": {"add": ["gods-heroes"]},
    "myths-german--siegfried-helps-king-gunther": {"add": ["gods-heroes"], "remove": ["gentle"]},
    "myths-german--the-treasure-in-the-rhine": {"add": ["gods-heroes", "greed-pride"]},
    "baldwin-siegfried--how-gunther-outwitted-brunhild": {"remove": ["how-things-began"]},
    "baldwin-siegfried--how-they-hunted-in-the-odenwald": {"remove": ["how-things-began"]},
    "baldwin-siegfried--how-the-hoard-was-brought-to-burgundy": {"add": ["greed-pride"], "remove": ["how-things-began"]},
    "german-sources--the-wild-huntsman": {"add": ["ghosts", "greed-pride"], "remove": ["fools"]},
    "myths-german--the-wild-huntsman": {"add": ["ghosts", "greed-pride"], "remove": ["gentle", "quests"]},
    "myths-german--rubezahl-spirit-of-the-mountains": {"remove": ["monsters", "quests"]},
    "browning-pied-piper--the-pied-piper-of-hamelin": {"add": ["magic", "greed-pride"]},
    "myths-german--the-pied-piper-of-hamelin": {"add": ["magic", "greed-pride"], "remove": ["gentle"]},
    "baldwin-fifty-famous--the-story-of-william-tell": {"add": ["underdogs"]},
    "baldwin-fifty-famous--arnold-winkelried": {"add": ["underdogs"], "remove": ["gentle", "greed-pride"]},
    # English shelf. Retellings of hero legends get gods-heroes by hand (the originals' collections
    # are in MYTH_COLLECTIONS); the Green Children are not a hero legend.
    "myths-english--brutus-comes-to-albion": {"add": ["gods-heroes", "how-things-began"]},
    "bulfinch-chivalry--brutus-and-the-founding-of-britain": {"add": ["how-things-began"]},
    "myths-english--corineus-and-the-giant-gogmagog": {"add": ["gods-heroes", "how-things-began"]},
    "myths-english--king-leir-and-his-three-daughters": {"add": ["gods-heroes"], "remove": ["quests"]},
    "bulfinch-chivalry--king-leir-and-his-daughters": {"remove": ["quests"]},
    "thorpe-elder-edda--the-lay-of-volund": {"add": ["magic", "greed-pride"]},
    "myths-english--wayland-the-smith": {"add": ["gods-heroes", "magic", "greed-pride"], "remove": ["gentle"]},
    "myths-english--the-green-children-of-woolpit": {"add": ["magic", "family"], "remove": ["animals"]},
    "pyle-robin-hood--how-robin-hood-came-to-be-an-outlaw": {"add": ["underdogs"], "remove": ["how-things-began"]},
    "myths-english--how-robin-hood-became-an-outlaw": {"add": ["gods-heroes", "underdogs"], "remove": ["how-things-began"]},
    "pyle-robin-hood--the-shooting-match-at-nottingham-town": {"add": ["tricksters"]},
    "myths-english--robin-hood-and-the-golden-arrow": {"add": ["gods-heroes", "tricksters"]},
    "pyle-robin-hood--robin-hood-and-allan-a-dale": {"add": ["kindness"]},
    "myths-english--robin-hood-and-allan-a-dale": {"add": ["gods-heroes"], "remove": ["legends"]},
    "pyle-robin-hood--robin-hood-seeks-the-curtal-friar": {"add": ["tricksters"], "remove": ["gentle"]},
    "myths-english--robin-hood-and-friar-tuck": {"add": ["gods-heroes"], "remove": ["gentle"]},
    "pyle-robin-hood--robin-hood-compasses-a-marriage": {"add": ["kindness", "tricksters"], "remove": ["legends"]},
    "myths-english--robin-hood-and-the-wedding": {"add": ["gods-heroes", "kindness", "tricksters"], "remove": ["legends"]},
    "pyle-robin-hood--king-richard-comes-to-sherwood-forest": {"add": ["tricksters"]},
    "myths-english--robin-hood-and-king-richard": {"add": ["gods-heroes", "tricksters"]},
    "pyle-robin-hood--epilogue-the-death-of-robin-hood": {"add": ["kindness"], "remove": ["quests"]},
    "myths-english--the-last-arrow-of-robin-hood": {"add": ["gods-heroes", "kindness"]},
    "myths-english--saint-george-and-the-dragon": {"add": ["gods-heroes"]},
    # Irish shelf. Carleton's Fin McCool is a folk tale, so its collection is not in
    # MYTH_COLLECTIONS, but he is still the hero Fionn; Saint Brendan is a saint's legend.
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
    "stephens-irish-fairy-tales--the-story-of-tuan-mac-cairill": {"add": ["magic", "animals", "how-things-began"]},
    "myths-irish--tuan-the-oldest-man-in-ireland": {"add": ["magic", "animals", "how-things-began", "legends"]},
    "stephens-irish-fairy-tales--the-boyhood-of-fionn": {"add": ["magic", "quests", "monsters"]},
    "myths-irish--fionn-and-the-salmon-of-knowledge": {"add": ["magic", "monsters"]},
    "hull-cuchulain--how-cuchulain-got-his-name": {"add": ["animals"], "remove": ["royalty"]},
    "myths-irish--how-cuchulain-got-his-name": {"remove": ["royalty", "quests"]},
    "hull-cuchulain--the-cattle-raid-of-cooley": {"add": ["animals", "greed-pride"]},
    "yeats-irish-folk--a-legend-of-knockmany": {"add": ["tricksters", "gods-heroes"]},
    "myths-irish--fin-mccool-and-the-giant": {"add": ["tricksters"], "remove": ["kindness"]},
    "myths-irish--lugh-of-all-the-skills": {"add": ["magic"], "remove": ["gentle"]},
    "myths-irish--boann-and-the-river-boyne": {"add": ["how-things-began"], "remove": ["gentle"]},
    "myths-irish--the-voyage-of-bran": {"add": ["quests", "magic"]},
    "myths-irish--cuchulain-and-the-beheading-game": {"add": ["wishes"]},
    "myths-irish--saint-brendans-voyage": {"add": ["quests", "animals"], "remove": ["gods-heroes"]},
    # Welsh shelf. Jacobs's two tales are folk legends, so `jacobs-celtic` is not in
    # MYTH_COLLECTIONS, and their retellings drop gods-heroes, as does the drowned land.
    "guest-mabinogion--pwyll-prince-of-dyved": {"add": ["magic", "tricksters"]},
    "myths-welsh--pwyll-and-rhiannon": {"add": ["royalty", "magic", "tricksters"]},
    "guest-mabinogion--branwen-the-daughter-of-llyr": {"add": ["royalty", "magic", "family"]},
    "myths-welsh--branwen-and-bran-the-blessed": {"add": ["royalty", "magic", "family"]},
    "guest-mabinogion--manawyddan-the-son-of-llyr": {"add": ["magic", "tricksters"], "remove": ["legends"]},
    "myths-welsh--manawydan-and-the-enchanted-land": {"add": ["tricksters", "animals"]},
    "guest-mabinogion--math-the-son-of-mathonwy": {"add": ["animals", "how-things-began"], "remove": ["quests"]},
    "myths-welsh--lleu-and-the-woman-made-of-flowers": {"add": ["animals", "tricksters", "how-things-began"]},
    "guest-mabinogion--the-story-of-lludd-and-llevelys": {"add": ["magic"]},
    "myths-welsh--lludd-and-llefelys": {"add": ["magic"], "remove": ["ghosts"]},
    "guest-mabinogion--taliesin": {"add": ["magic", "animals", "tricksters"]},
    "myths-welsh--the-birth-of-taliesin": {"add": ["animals", "tricksters"]},
    "guest-mabinogion--kilhwch-and-olwen": {"add": ["monsters", "magic", "animals"]},
    "myths-welsh--culhwch-and-olwen": {"add": ["quests", "animals"]},
    "jacobs-celtic--the-shepherd-of-myddvai": {"add": ["magic", "wishes"]},
    "myths-welsh--the-lady-of-the-lake": {"add": ["magic", "wishes"], "remove": ["gods-heroes"]},
    "jacobs-celtic--beth-gellert": {"add": ["legends"], "remove": ["greed-pride"]},
    "myths-welsh--gelert-the-faithful-hound": {"add": ["legends"], "remove": ["magic", "gods-heroes"]},
    "myths-welsh--the-drowned-land": {"add": ["legends", "how-things-began"], "remove": ["gentle", "gods-heroes"]},
    # Scottish, Manx and Breton shelf. Grierson's and Morrison's books are fairy books, so neither
    # they nor `myths-celtic` are in MYTH_COLLECTIONS; the Cailleach, Assipattle, Finn and
    # Manannan get gods-heroes by hand.
    "grierson-scottish--thomas-the-rhymer": {"add": ["magic", "legends"]},
    "myths-celtic--thomas-the-rhymer": {"add": ["magic", "legends"]},
    "grierson-scottish--the-seal-catcher-and-the-merman": {"add": ["animals", "kindness", "wishes"]},
    "myths-celtic--the-seal-catcher-and-the-merman": {"add": ["animals", "kindness", "wishes"], "remove": ["gentle"]},
    "grierson-scottish--assipattle-and-the-mester-stoorworm": {"add": ["gods-heroes", "underdogs", "monsters", "tricksters", "how-things-began"]},
    "myths-celtic--assipattle-and-the-stoorworm": {"add": ["gods-heroes", "underdogs", "monsters", "tricksters", "how-things-began"]},
    "morrison-manx--the-making-of-mann": {"add": ["gods-heroes", "monsters", "how-things-began"], "remove": ["tricksters"]},
    "myths-celtic--the-making-of-mann": {"add": ["gods-heroes", "monsters", "how-things-began"], "remove": ["tricksters"]},
    "morrison-manx--the-coming-of-saint-patrick": {"add": ["gods-heroes", "magic", "legends"]},
    "myths-celtic--saint-patrick-and-manannans-mist": {"add": ["gods-heroes", "magic", "legends"]},
    "myths-celtic--the-cailleach-queen-of-winter": {"add": ["gods-heroes", "magic", "how-things-began"], "remove": ["royalty"]},
    "myths-celtic--the-drowned-city-of-ys": {"add": ["legends", "royalty", "greed-pride"], "remove": ["gentle"]},
    # Arthurian shelf.
    "lang-romance--the-drawing-of-the-sword": {"add": ["royalty", "magic", "underdogs"]},
    "myths-arthurian--the-sword-in-the-stone": {"add": ["magic", "underdogs"], "remove": ["legends"]},
    "lang-romance--the-sword-excalibur": {"add": ["magic", "wishes"]},
    "myths-arthurian--excalibur-and-the-lady-of-the-lake": {"add": ["magic", "royalty"]},
    "myths-arthurian--the-round-table": {"add": ["how-things-began"]},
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
    "eivind-finnish--the-world-s-creation": {"add": ["how-things-began"], "remove": ["quests"]},
    "myths-finnic--how-the-world-was-made": {"remove": ["quests"]},
    "eivind-finnish--wainamoinen-and-youkahainen": {"remove": ["gentle"]},
    "myths-finnic--the-singing-contest": {"remove": ["gentle", "family", "quests"]},
    "eivind-finnish--ilmarinen-forges-the-sampo": {"add": ["tricksters"]},
    "myths-finnic--the-forging-of-the-sampo": {"add": ["tricksters", "wishes"]},
    "eivind-finnish--lemminkainen-s-death-and-restoration": {"add": ["family", "quests"]},
    "myths-finnic--lemminkainen-and-his-mother": {"remove": ["legends"]},
    "eivind-finnish--the-birth-of-the-kantele": {"add": ["animals", "how-things-began"]},
    "myths-finnic--the-first-kantele": {"add": ["animals", "how-things-began"], "remove": ["gentle"]},
    "eivind-finnish--the-capture-of-the-sampo": {"add": ["quests", "monsters"]},
    "myths-finnic--the-capture-of-the-sampo": {"add": ["quests"], "remove": ["legends"]},
    "eivind-finnish--louhi-steals-the-sun-and-moon": {"add": ["tricksters"]},
    "myths-finnic--the-stolen-sun-and-moon": {"add": ["tricksters", "quests"], "remove": ["legends"]},
    "kirby-esthonia--the-death-of-kalev": {"add": ["family", "how-things-began"], "remove": ["quests", "underdogs"]},
    "myths-finnic--linda-and-the-hill-of-tallinn": {"add": ["family", "how-things-began"], "remove": ["quests", "underdogs"]},
    "kirby-esthonia--the-contest-and-parting-of-the-brothers": {"add": ["royalty", "how-things-began"], "remove": ["quests"]},
    "myths-finnic--how-kalevipoeg-became-king": {"remove": ["legends", "quests"]},
    "kirby-esthonia--armageddon": {"add": ["magic", "monsters"]},
    # Sámi and Baltic retellings (no originals in the app). Eglė is a folk tale, not a myth.
    "myths-finnic--the-son-of-the-sun": {"add": ["magic", "quests", "how-things-began"]},
    "myths-baltic--egle-queen-of-serpents": {"add": ["magic", "family", "animals", "how-things-began"], "remove": ["underdogs", "gods-heroes"]},
    "myths-baltic--jurate-and-kastytis": {"add": ["magic", "how-things-began"], "remove": ["gentle"]},
    "myths-baltic--the-sun-and-the-moon": {"add": ["how-things-began", "family"], "remove": ["quests"]},
    "myths-baltic--perkunas-and-the-devil": {"add": ["how-things-began", "tricksters"]},
    # Russian tales and their retellings
    "ralston-russian--vasilissa-the-fair": {"add": ["magic", "monsters", "underdogs"]},
    "ralston-russian--frost": {"add": ["kindness", "magic", "greed-pride"], "remove": ["fools"]},
    "curtin-russian--ivan-tsarevich-the-fire-bird-and-the-gray-wolf": {"add": ["magic", "quests", "royalty", "underdogs", "family"]},
    "curtin-russian--koshchei-without-death": {"add": ["magic", "monsters", "quests", "royalty", "animals"], "remove": ["family", "legends"]},
    "magnus-russian--marya-moryevna": {"add": ["magic", "monsters", "family", "animals", "royalty"]},
    "magnus-russian--ilya-muromets-and-the-nightingale-robber": {"add": ["gods-heroes", "monsters"], "remove": ["animals", "family"]},
    "myths-russian--the-firebird-and-the-grey-wolf": {"add": ["magic", "royalty", "underdogs", "family"]},
    "myths-russian--koshchei-the-deathless": {"add": ["magic", "monsters", "royalty"], "remove": ["fools"]},
    "myths-russian--marya-morevna": {"add": ["magic", "monsters", "family", "royalty"]},
    "myths-russian--ilya-muromets-and-the-nightingale-robber": {"add": ["gods-heroes", "monsters", "legends"], "remove": ["animals", "gentle"]},
    "myths-russian--dobrynya-and-the-dragon": {"add": ["gods-heroes", "quests", "royalty"]},
    "myths-russian--sadko": {"add": ["gods-heroes", "magic", "wishes", "quests"]},
    "myths-russian--the-snow-maiden": {"add": ["magic", "family"], "remove": ["tricksters", "kindness"]},
    # West Slavic and Balkan legends
    "lutzow-prague--libussa-and-the-founding-of-prague": {"add": ["how-things-began", "royalty"]},
    "myths-west-slavic--libuse-and-the-founding-of-prague": {"add": ["how-things-began", "royalty", "gentle"], "remove": ["quests"]},
    "myths-west-slavic--lech-czech-and-rus": {"add": ["how-things-began", "family"]},
    "myths-west-slavic--the-wawel-dragon": {"add": ["tricksters", "underdogs"], "remove": ["kindness"]},
    "petrovitch-serbian--prince-marko-and-sharatz": {"add": ["magic"]},
    "petrovitch-serbian--prince-marko-tells-whose-the-empire-shall-be": {"add": ["family"]},
    "petrovitch-serbian--prince-marko-and-the-veela": {"add": ["magic"], "remove": ["gentle"]},
    "myths-balkan--master-manole": {"add": ["how-things-began"], "remove": ["gods-heroes"]},
    # Hungarian, Caucasus and Basque legends
    "hungarian-sources--the-wondrous-stag": {"add": ["quests", "family", "how-things-began"]},
    "myths-hungarian--hunor-and-magor": {"add": ["how-things-began"]},
    "myths-hungarian--emese-and-the-turul": {"add": ["how-things-began", "magic"]},
    "myths-caucasus--sosruko-the-child-of-the-stone": {"add": ["magic"]},
    "myths-basque--martin-txiki-and-the-basajauns": {"add": ["how-things-began", "underdogs"]},
    "myths-basque--mari-of-anboto": {"add": ["magic", "ghosts", "kindness"], "remove": ["gentle"]},
    # Egyptian myths
    "budge-legends--the-creation": {"add": ["how-things-began", "magic"]},
    "myths-egyptian--khepera-rises-from-the-waters": {"add": ["how-things-began", "magic", "family"], "remove": ["kindness"]},
    "budge-legends--the-destruction-of-mankind": {"add": ["how-things-began", "royalty", "monsters"]},
    "myths-egyptian--sekhmet-and-the-red-beer": {"add": ["how-things-began", "royalty", "monsters", "tricksters"]},
    "budge-legends--the-legend-of-ra-and-isis": {"add": ["magic", "tricksters", "royalty", "animals"]},
    "myths-egyptian--isis-and-the-secret-name-of-ra": {"add": ["royalty"]},
    "budge-legends--isis-and-horus-in-the-marshes": {"add": ["animals", "kindness", "greed-pride", "magic"]},
    "myths-egyptian--isis-and-the-seven-scorpions": {"add": ["animals", "kindness", "greed-pride"]},
    "budge-legends--the-five-added-days": {"add": ["how-things-began", "tricksters", "family"], "remove": ["quests"]},
    "myths-egyptian--thoth-and-the-five-extra-days": {"add": ["how-things-began", "tricksters", "family"], "remove": ["quests"]},
    "budge-legends--the-history-of-isis-and-osiris": {"add": ["royalty", "family", "magic", "quests"]},
    "myths-egyptian--osiris-and-the-wonderful-chest": {"add": ["family", "magic"], "remove": ["gentle"]},
    "budge-book-of-the-dead--the-weighing-of-the-heart": {"add": ["ghosts", "monsters"]},
    "myths-egyptian--the-weighing-of-the-heart": {"add": ["ghosts"], "remove": ["tricksters"]},
    "spence-egypt--the-journey-of-the-sun-through-the-night": {"add": ["monsters", "magic"]},
    "myths-egyptian--the-sun-boat-and-the-serpent-apep": {"add": ["monsters", "magic"], "remove": ["animals"]},
    "spence-egypt--khnemu-and-the-source-of-the-nile": {"add": ["how-things-began", "magic"]},
    "myths-egyptian--khnum-and-the-river-nile": {"add": ["how-things-began", "magic"]},
    "petrie-egyptian--the-shipwrecked-sailor": {"add": ["animals", "magic", "quests", "kindness"]},
    "myths-egyptian--the-shipwrecked-sailor": {"add": ["animals", "magic", "quests", "kindness"]},
    "macaulay-herodotus--the-phoenix": {"add": ["magic"]},
    "myths-egyptian--the-phoenix": {"add": ["animals", "magic"], "remove": ["quests"]},
    # Mesopotamian myths
    "budge-babylonian-creation--the-seven-tablets-of-creation": {"add": ["how-things-began", "magic"]},
    "myths-mesopotamian--marduk-and-tiamat": {"add": ["how-things-began"], "remove": ["tricksters"]},
    "myths-mesopotamian--how-people-were-made-from-clay": {"add": ["magic"], "remove": ["tricksters", "ghosts"]},
    "jastrow-babylonia--the-legend-of-adapa": {"add": ["tricksters", "magic"]},
    "myths-mesopotamian--adapa-and-the-south-wind": {"add": ["magic"]},
    "mackenzie-babylonia--etana-and-the-eagle": {"add": ["quests", "magic"], "remove": ["gentle"]},
    "myths-mesopotamian--etana-and-the-eagle": {"add": ["quests", "magic"], "remove": ["gentle"]},
    "myths-mesopotamian--inanna-and-the-gifts-of-wisdom": {"add": ["magic", "how-things-began", "tricksters"]},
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
    "smith-achilles-tatius--the-shepherds-dog-and-the-purple-dye": {"add": ["how-things-began"], "remove": ["kindness"]},
    "myths-hittite-canaanite--the-dog-who-found-the-purple-dye": {"add": ["how-things-began"], "remove": ["gods-heroes"]},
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
    "myths-armenian--hayk-the-archer": {"add": ["how-things-began", "underdogs"], "remove": ["gentle"]},
    "myths-armenian--ara-the-beautiful": {"add": ["legends"]},
    "myths-armenian--vahagn-the-dragon-slayer": {"add": ["how-things-began"]},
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
    "the-creation": {"add": ["how-things-began", "legends"], "remove": ["kindness", "ghosts", "monsters"]},
    "the-garden-of-eden": {"add": ["how-things-began", "tricksters", "animals", "legends"]},
    "noah-and-the-flood": {"add": ["animals", "legends"], "remove": ["monsters", "wishes"]},
    "the-tower-of-babel": {"add": ["how-things-began", "legends"], "remove": ["quests"]},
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
        {"add": ["how-things-began", "greed-pride", "royalty", "monsters"], "remove": ["quests", "ghosts"]},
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
        {"add": ["how-things-began", "animals", "royalty", "legends"],
         "remove": ["kindness", "quests", "wishes", "ghosts"]},
}
for (_orig, _retold), _o in PERSIAN.items():
    OVERRIDES[_orig] = _o
    OVERRIDES[f"myths-persian--{_retold}"] = _o
OVERRIDES["myths-persian--how-ahura-mazda-made-the-world"] = {
    "add": ["how-things-began", "legends"], "remove": ["greed-pride", "quests", "ghosts", "monsters"]}
# Hindu: the scripture passage and its retelling share their themes, with the Hebrew Bible's rule
# (never "magic" or "ghosts").
HINDU = {
    ("ganguli-mahabharata--the-lotus-from-vishnus-navel", "brahma-on-the-lotus"):
        {"add": ["how-things-began", "monsters", "legends"], "remove": ["quests", "greed-pride", "wishes"]},
    ("ganguli-mahabharata--manu-and-the-fish", "manu-and-the-fish"):
        {"add": ["animals", "how-things-began", "legends"], "remove": ["quests"]},
    ("ganguli-mahabharata--the-churning-of-the-ocean", "the-churning-of-the-ocean"):
        {"add": ["how-things-began", "monsters", "tricksters", "legends"]},
    ("dutt-ramayana--the-dwarfs-three-steps", "the-dwarfs-three-steps"):
        {"add": ["tricksters", "underdogs", "royalty", "legends"], "remove": ["magic"]},
    ("dutt-vishnu-purana--the-legend-of-prahlada", "prahlada"):
        {"add": ["family", "kindness", "monsters", "legends"], "remove": ["ghosts", "quests"]},
    ("dutt-vishnu-purana--dhruva-the-pole-star", "dhruva-the-pole-star"):
        {"add": ["family", "how-things-began", "underdogs", "quests", "legends"]},
    ("dutt-ramayana--the-descent-of-the-ganga", "the-descent-of-the-ganga"):
        {"add": ["how-things-began", "quests", "legends"]},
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
# "magic" or "ghosts"), and, as for the Bible and the Qur'an, no "gods-heroes". The Jātaka tales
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
        {"add": ["fables", "kindness", "how-things-began"]},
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
# Jain and Sikh: the same rules as BUDDHIST (no "magic", "ghosts" or "gods-heroes").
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
# "magic", "ghosts" or "gods-heroes".
OVERRIDES["hamilton-nepal--the-lake-of-nepal"] = OVERRIDES["myths-tibet-nepal--manjushri-and-the-lake-of-nepal"] = {
    "add": ["legends", "how-things-began", "gentle"], "remove": ["ghosts"]}
OVERRIDES["myths-tibet-nepal--the-monkey-and-the-rock-ogress"] = {
    "add": ["how-things-began", "legends"], "remove": ["ghosts"]}
OVERRIDES["myths-tibet-nepal--avalokiteshvaras-thousand-arms"] = {"add": ["kindness", "legends"], "remove": ["quests", "wishes"]}
OVERRIDES["myths-tibet-nepal--joru-wins-the-horse-race"] = {"add": ["gods-heroes", "legends"], "remove": ["gentle"]}
OVERRIDES["myths-sri-lanka--prince-vijaya-and-kuveni"] = {"add": ["monsters", "how-things-began", "gods-heroes"]}
# Turkic, Mongol and Altai (all ‡ retellings in myths-turkic-mongol).
OVERRIDES["myths-turkic-mongol--asena-the-grey-wolf"] = {"add": ["how-things-began", "legends"]}
OVERRIDES["myths-turkic-mongol--ergenekon"] = {"add": ["how-things-began", "legends", "quests"]}
OVERRIDES["myths-turkic-mongol--basat-and-tepegoz"] = {"add": ["legends"], "remove": ["tricksters"]}
OVERRIDES["myths-turkic-mongol--young-manas"] = {"add": ["royalty", "legends"]}
OVERRIDES["myths-turkic-mongol--the-blue-wolf-and-the-fallow-doe"] = {"add": ["family", "how-things-began", "legends"], "remove": ["underdogs"]}
OVERRIDES["myths-turkic-mongol--the-horse-head-fiddle"] = {"add": ["how-things-began", "legends"], "remove": ["gods-heroes"]}
OVERRIDES["myths-turkic-mongol--ulgen-and-erlik"] = {"add": ["how-things-began"], "remove": ["quests"]}
# Chinese. Werner's and Wilhelm's originals share their retellings' themes (CHINESE pairs).
CHINESE = {
    ("werner-china--pan-ku-makes-the-world", "pangu-makes-the-world"):
        {"add": ["how-things-began", "legends"], "remove": ["monsters", "quests", "magic"]},
    ("werner-china--nu-kua-repairs-the-heavens", "nuwa-mends-the-sky"):
        {"add": ["how-things-began", "legends"], "remove": ["greed-pride", "quests"]},
    ("werner-china--the-divine-archer", "the-archer-and-the-lady-of-the-moon"):
        {"add": ["monsters", "quests", "how-things-began", "legends"], "remove": ["ghosts", "royalty"]},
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
    "wilhelm-chinese--the-herd-boy-and-the-weaving-maiden": {"add": ["animals", "how-things-began"]},
    "wilhelm-chinese--the-monkey-king-part-1-the-stone-ape": {"add": ["magic"], "remove": ["royalty"]},
    "wilhelm-chinese--the-monkey-king-part-3-the-peaches-of-heaven": {"add": ["tricksters"], "remove": ["royalty"]},
    "wilhelm-chinese--the-monkey-king-part-4-the-buddhas-hand": {"remove": ["royalty", "tricksters"]},
    "chinese-sources--jingwei-fills-the-sea": {"add": ["animals", "how-things-began"], "remove": ["quests", "underdogs", "gods-heroes"]},
    "chinese-sources--kuafu-chases-the-sun": {"add": ["how-things-began", "legends", "quests"], "remove": ["monsters"]},
    "myths-chinese--fuxi-and-the-eight-trigrams": {"add": ["how-things-began", "legends"], "remove": ["quests"]},
    "myths-chinese--shennong-tastes-a-hundred-herbs": {"add": ["how-things-began", "legends", "gentle"]},
    "myths-chinese--cangjie-invents-writing": {"add": ["how-things-began", "legends", "gentle"], "remove": ["ghosts"]},
    "myths-chinese--yu-tames-the-flood": {"add": ["quests", "how-things-began"]},
    "myths-chinese--the-carp-leaps-the-dragon-gate": {"add": ["legends", "gentle"], "remove": ["monsters", "gods-heroes"]},
    "myths-chinese--lady-white-snake": {"add": ["family"], "remove": ["ghosts", "kindness", "gods-heroes"]},
    "myths-chinese--lady-meng-jiang": {"add": ["family"], "remove": ["kindness", "gods-heroes"]},
    "myths-chinese--the-butterfly-lovers": {"add": ["legends", "magic"], "remove": ["tricksters", "wishes", "gods-heroes", "kindness"]},
    "myths-chinese--the-great-race": {"add": ["how-things-began", "tricksters", "gentle"], "remove": ["monsters", "kindness", "gods-heroes"]},
    "myths-chinese--nian-the-new-year-monster": {"add": ["how-things-began", "legends"], "remove": ["gods-heroes"]},
}.items():
    OVERRIDES[_sid] = _o
# Japanese, Ainu and Ryukyuan: all sacred to living traditions, so never "magic" or "ghosts".
# Chamberlain's Kojiki passages share their retellings' themes.
JAPANESE = {
    ("chamberlain-kojiki--mount-tema-and-the-nether-distant-land", "okuninushi-and-his-brothers"):
        {"add": ["family", "quests", "animals", "legends"], "remove": ["royalty"]},
    ("chamberlain-kojiki--the-descent-of-the-august-grandchild", "ninigi-and-the-two-princesses"):
        {"add": ["royalty", "family", "how-things-began", "legends"], "remove": ["gentle"]},
}
for (_orig, _retold), _o in JAPANESE.items():
    OVERRIDES[_orig] = OVERRIDES[f"myths-japanese--{_retold}"] = _o
for _sid, _o in {
    "myths-japanese--the-moon-god-and-the-food-goddess": {"add": ["how-things-began", "legends"], "remove": ["kindness"]},
    "ainu-sources--the-owl-gods-song": {"add": ["kindness", "greed-pride", "underdogs"]},
    "ainu-sources--the-hares-song": {"add": ["how-things-began"], "remove": ["fools"]},
    "ainu-sources--the-wolf-cubs-song": {"add": ["how-things-began"]},
    "ainu-sources--the-frogs-song": {"remove": ["fools"]},
    "ainu-sources--little-okikirmui-and-the-salmon": {"add": ["animals", "kindness"]},
    "ainu-sources--the-otters-song": {"add": ["animals"], "remove": ["family", "fools"]},
    "ainu-sources--the-marsh-shells-song": {"add": ["animals", "how-things-began"], "remove": ["fools", "quests"]},
    "ryukyuan-sources--amamikyu-and-the-first-seeds": {"add": ["how-things-began", "family"], "remove": ["underdogs"]},
}.items():
    OVERRIDES[_sid] = _o
# Korean and Vietnamese. Princess Bari is sacred to Korean shamans: no "magic" or "ghosts".
for _sid, _o in {
    "korean-sources--dangun": {"add": ["how-things-began", "royalty"], "remove": ["quests"]},
    "korean-sources--bak-hyeokgeose": {"add": ["how-things-began", "animals"], "remove": ["monsters"]},
    "korean-sources--jumong": {"add": ["animals", "underdogs", "quests"]},
    "vietnamese-sources--the-dragon-lord-and-the-fairy": {"add": ["family", "how-things-began", "legends"], "remove": ["monsters"]},
    "vietnamese-sources--saint-giong": {"add": ["underdogs", "magic"], "remove": ["animals"]},
    "vietnamese-sources--the-square-cake-and-the-round-cake": {"add": ["family", "how-things-began", "legends", "gentle"], "remove": ["ghosts"]},
    "vietnamese-sources--mai-an-tiem-and-the-watermelon": {"add": ["how-things-began", "animals"], "remove": ["royalty"]},
    "vietnamese-sources--the-mountain-spirit-and-the-water-spirit": {"add": ["magic", "how-things-began"], "remove": ["ghosts"]},
    "myths-korean--princess-bari": {"add": ["family", "kindness", "legends"], "remove": ["tricksters", "royalty"]},
    "myths-korean--the-sun-and-the-moon": {"add": ["animals", "tricksters", "how-things-began", "monsters"], "remove": ["fools", "gentle", "gods-heroes"]},
    "myths-korean--heungbu-and-nolbu": {"add": ["animals", "magic", "legends"], "remove": ["gods-heroes"]},
    "myths-vietnamese--the-turtle-and-the-sword": {"add": ["royalty", "magic", "legends"]},
}.items():
    OVERRIDES[_sid] = _o
# Southeast Asia. Fansler's and Fleeson's tales share their retellings' themes.
SOUTHEAST_ASIA = {
    ("fansler-filipino--why-the-sun-shines-more-brightly-than-the-moon", "myths-filipino--why-the-sun-is-brighter-than-the-moon"):
        {"add": ["greed-pride", "gods-heroes"], "remove": ["magic", "quests"]},
    ("fleeson-laos--the-origin-of-lightning", "myths-southeast-asia--the-origin-of-lightning"):
        {"add": ["how-things-began", "family", "legends", "kindness"], "remove": ["greed-pride"]},
    ("fleeson-laos--the-legend-of-the-rice", "myths-southeast-asia--why-rice-grains-are-small"):
        {"add": ["how-things-began", "greed-pride", "legends"], "remove": ["quests"]},
    ("fleeson-laos--the-mountain-spirits-and-the-stone-mortars", "myths-southeast-asia--the-mountain-spirits-and-the-stone-mortars"):
        {"add": ["tricksters", "legends", "greed-pride"]},
}
for (_orig, _retold), _o in SOUTHEAST_ASIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "fansler-filipino--why-the-sky-is-high": {"add": ["gods-heroes"]},
    "fansler-filipino--why-the-ocean-is-salty": {"add": ["gods-heroes"], "remove": ["monsters", "quests"]},
    "fansler-filipino--the-monkey-and-the-turtle": {"add": ["tricksters", "greed-pride", "fables"]},
    "fleeson-laos--the-man-in-the-moon": {"add": ["how-things-began", "greed-pride", "magic"]},
    "myths-filipino--malakas-and-maganda": {"add": ["how-things-began", "gods-heroes", "legends"]},
    "myths-filipino--the-bakunawa-and-the-moons": {"add": ["monsters", "how-things-began", "legends", "gods-heroes"], "remove": ["quests", "gentle"]},
    "myths-indonesian-malay--dewi-sri": {"add": ["how-things-began", "gods-heroes"]},
    "myths-indonesian-malay--malin-kundang": {"add": ["greed-pride", "magic"], "remove": ["tricksters", "gentle"]},
    "myths-indonesian-malay--sang-kancil-and-the-crocodiles": {"add": ["fables"], "remove": ["royalty"]},
    "myths-indonesian-malay--the-princess-of-mount-ledang": {"add": ["magic", "legends"]},
    "myths-indonesian-malay--nyai-roro-kidul": {"add": ["family", "legends", "gods-heroes"], "remove": ["monsters"]},
    "myths-southeast-asia--mekhala-and-ramasoon": {"add": ["how-things-began", "gods-heroes", "magic"], "remove": ["kindness"]},
    "myths-southeast-asia--khun-borom-and-the-great-gourd": {"add": ["how-things-began", "royalty", "gods-heroes"]},
    "myths-southeast-asia--preah-thong-and-the-naga-princess": {"add": ["how-things-began", "magic", "legends"]},
}.items():
    OVERRIDES[_sid] = _o
# Africa and the diaspora. Originals share their retellings' themes. Stories sacred to living
# traditions (Shango, Makeda, the Golden Stool, Obatala, Eshu, Mawu-Lisa, Enkai, Yemanja) never get
# "magic" or "ghosts", and Makeda, like the Bible's stories, not "gods-heroes".
AFRICA = {
    ("dayrell-nigeria--why-the-sun-and-the-moon-live-in-the-sky", "myths-african--why-the-sun-and-moon-live-in-the-sky"):
        {"add": ["legends", "gods-heroes"], "remove": ["wishes"]},
    ("dayrell-nigeria--the-story-of-the-lightning-and-the-thunder", "myths-african--the-lightning-and-the-thunder"):
        {"add": ["animals", "how-things-began", "legends"], "remove": ["quests"]},
    ("dayrell-nigeria--why-the-moon-waxes-and-wanes", "myths-african--why-the-moon-grows-and-shrinks"):
        {"add": ["kindness", "legends"]},
    ("rattray-hausa--the-giant-of-the-forest-and-the-cause-of-thunder", "myths-african--a-man-among-men"):
        {"add": ["greed-pride", "how-things-began", "legends"], "remove": ["tricksters"]},
    ("ellis-yoruba--shango-and-the-fire-charm", "myths-african--shango-and-the-fire-charm"):
        {"add": ["gods-heroes", "family"], "remove": ["magic", "gentle"]},
    ("bleek-lloyd-bushman--the-children-throw-the-sleeping-sun-into-the-sky", "myths-african--the-children-who-threw-the-sun-into-the-sky"):
        {"add": ["how-things-began", "family", "legends"], "remove": ["tricksters"]},
    ("bleek-reynard--the-origin-of-death", "myths-african--the-moon-and-the-hare"):
        {"add": ["tricksters", "how-things-began", "legends"], "remove": ["quests", "gentle"]},
    ("bleek-reynard--why-the-jackal-has-a-black-stripe-on-his-back", "myths-african--why-the-jackal-has-a-black-back"):
        {"add": ["fables", "gentle"]},
    ("budge-kebra-nagast--makeda-queen-of-sheba-visits-solomon", "myths-african--makeda-queen-of-sheba"):
        {"add": ["kindness", "quests"], "remove": ["underdogs"]},
    ("jekyll-jamaica--annancy-and-brother-tiger", "myths-african-diaspora--anansi-and-brother-tiger"):
        {"add": ["tricksters", "how-things-began", "fables"], "remove": ["family"]},
}
for (_orig, _retold), _o in AFRICA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "callaway-amazulu--unkulunkulu-the-chameleon-and-the-lizard": {"add": ["animals", "how-things-began", "legends", "gods-heroes"], "remove": ["quests"]},
    "theal-xhosa--the-birth-of-hlakanyana": {"add": ["tricksters", "magic"], "remove": ["animals"]},
    "myths-african--anansi-and-the-sky-gods-stories": {"add": ["tricksters", "gods-heroes"], "remove": ["magic", "legends"]},
    "myths-african--the-golden-stool": {"add": ["how-things-began", "legends"]},
    "myths-african--obatala-makes-the-earth": {"add": ["how-things-began", "animals", "legends", "gods-heroes"]},
    "myths-african--eshus-hat": {"add": ["tricksters", "gods-heroes"], "remove": ["royalty"]},
    "myths-african--mawu-lisa-and-the-rainbow-serpent": {"add": ["how-things-began", "monsters", "gods-heroes", "legends"], "remove": ["magic", "kindness", "quests", "gentle"]},
    "myths-african--bayajidda-and-the-snake-of-daura": {"add": ["monsters", "legends", "gods-heroes"], "remove": ["animals"]},
    "myths-african--sundiata-the-lion-king": {"add": ["underdogs", "legends", "gods-heroes"], "remove": ["animals"]},
    "myths-african--gikuyu-and-mumbi": {"add": ["family", "how-things-began", "legends"]},
    "myths-african--enkai-and-the-cattle": {"add": ["animals", "how-things-began", "legends", "gods-heroes"], "remove": ["quests"]},
    "myths-african--kintu-and-nambi": {"add": ["family", "how-things-began", "quests", "gods-heroes"]},
    "myths-african--mwindo": {"add": ["quests", "legends", "gods-heroes"], "remove": ["kindness"]},
    "myths-african--liongo-the-poet-warrior": {"add": ["legends", "gods-heroes"]},
    "myths-african--the-banana-and-the-moon": {"add": ["how-things-began", "family", "legends"]},
    "myths-african--litaolane-and-the-monster": {"add": ["magic", "legends", "gods-heroes"], "remove": ["quests"]},
    "myths-african-diaspora--bouki-and-malice": {"add": ["animals", "tricksters", "greed-pride", "fables"]},
    "myths-african-diaspora--brer-rabbit-and-the-tar-baby": {"add": ["fables"]},
    "myths-african-diaspora--yemanja-mother-of-the-sea": {"add": ["gods-heroes", "legends"], "remove": ["quests", "wishes"]},
}.items():
    OVERRIDES[_sid] = _o
# North America. Originals share their retellings' themes. Stories sacred to living traditions
# (Scarface, the Twins, Sedna, Sky Woman, the Hopi origin, the Peacemaker, Morning Star) never get
# "magic" or "ghosts".
NORTH_AMERICA = {
    ("mooney-cherokee--how-the-world-was-made", "how-the-world-was-made"):
        {"add": ["animals", "legends", "gods-heroes"], "remove": ["quests"]},
    ("mooney-cherokee--the-first-fire", "the-first-fire"):
        {"add": ["how-things-began", "underdogs", "legends"], "remove": ["quests"]},
    ("mooney-cherokee--the-milky-way", "where-the-dog-ran"): {"add": ["how-things-began", "legends"]},
    ("mooney-cherokee--why-the-possums-tail-is-bare", "why-the-possums-tail-is-bare"):
        {"add": ["animals", "fables"], "remove": ["wishes"]},
    ("mooney-cherokee--the-rabbit-and-the-tar-wolf", "the-rabbit-and-the-tar-wolf"):
        {"add": ["tricksters", "fables"], "remove": ["gentle"]},
    ("leland-algonquin--glooskap-and-the-great-bull-frog", "glooskap-and-the-great-bull-frog"):
        {"add": ["how-things-began", "wishes", "legends", "gods-heroes"], "remove": ["quests"]},
    ("schoolcraft-hiawatha--mondawmin-or-the-origin-of-corn", "mondawmin"):
        {"add": ["how-things-began", "family", "legends", "magic"], "remove": ["ghosts"]},
    ("schoolcraft-hiawatha--the-boy-who-snared-the-sun", "the-boy-who-snared-the-sun"):
        {"add": ["animals", "underdogs", "how-things-began", "magic", "legends"]},
    ("boas-central-eskimo--sedna-and-the-fulmar", "sedna-mother-of-the-sea"):
        {"add": ["animals", "how-things-began", "gods-heroes", "legends"], "remove": ["tricksters", "greed-pride"]},
    ("voth-hopi--the-origin-myth-of-the-hopi", "spider-woman-and-the-first-people"):
        {"add": ["how-things-began", "gods-heroes", "legends"], "remove": ["quests"]},
    ("hewitt-iroquoian--the-woman-who-fell-from-the-sky", "sky-woman"):
        {"add": ["animals", "family", "how-things-began", "gods-heroes", "legends"], "remove": ["quests"]},
}
for (_orig, _retold), _o in NORTH_AMERICA.items():
    OVERRIDES[_orig] = OVERRIDES[f"myths-north-american--{_retold}"] = _o
for _sid, _o in {
    "zitkala-sa-legends--iktomi-and-the-ducks": {"add": ["tricksters", "fables"], "remove": ["magic"]},
    "zitkala-sa-legends--iktomis-blanket": {"add": ["tricksters", "greed-pride", "gods-heroes"], "remove": ["family", "ghosts"]},
    "zitkala-sa-legends--iktomi-and-the-muskrat": {"add": ["animals", "tricksters", "greed-pride", "fables"], "remove": ["gentle"]},
    "eastman-wigwam--the-buffalo-and-the-field-mouse": {"add": ["fables", "tricksters"]},
    "grinnell-blackfoot--old-man-makes-the-world": {"add": ["how-things-began", "animals", "tricksters", "gods-heroes", "legends"], "remove": ["quests"]},
    "grinnell-blackfoot--scarface": {"add": ["underdogs", "gods-heroes", "legends"]},
    "leland-algonquin--glooskap-and-the-baby": {"add": ["family", "how-things-began", "gods-heroes", "gentle"], "remove": ["magic", "monsters", "ghosts"]},
    "matthews-navaho--the-twins-go-to-the-house-of-the-sun": {"add": ["gods-heroes", "monsters", "legends"], "remove": ["tricksters"]},
    "myths-north-american--the-peacemaker": {"add": ["kindness", "gods-heroes", "legends"]},
    "myths-north-american--raven-steals-the-light": {"add": ["how-things-began", "magic", "gods-heroes"], "remove": ["quests"]},
    "myths-north-american--coyote-steals-fire": {"add": ["tricksters", "how-things-began", "legends"]},
    "myths-north-american--thunderbird-and-whale": {"add": ["gods-heroes"], "remove": ["ghosts"]},
    "myths-north-american--morning-star-and-evening-star": {"add": ["how-things-began", "gods-heroes", "legends"], "remove": ["family"]},
    "myths-north-american--the-seven-sisters-and-the-rock-tower": {"add": ["how-things-began", "magic", "legends"], "remove": ["monsters"]},
}.items():
    OVERRIDES[_sid] = _o
# Latin America. Originals share their retellings' themes. Stories sacred to living traditions (the
# K'iche' people of wood and of maize, the Hero Twins, Pachamama) never get "magic" or "ghosts".
LATIN_AMERICA = {
    ("spence-mexico-peru--the-people-of-wood", "myths-mesoamerican--the-people-of-wood"):
        {"add": ["how-things-began", "animals", "legends"], "remove": ["family"]},
    ("spence-mexico-peru--the-people-of-maize-and-the-first-sunrise", "myths-mesoamerican--the-people-of-maize"):
        {"add": ["how-things-began", "legends"], "remove": ["gentle"]},
    ("spence-mexico-peru--vukub-cakix-the-great-macaw", "myths-mesoamerican--vukub-cakix-the-proud-macaw"):
        {"add": ["tricksters", "monsters", "greed-pride", "legends"], "remove": ["kindness"]},
    ("spence-mexico-peru--the-ball-game-and-the-princess-of-xibalba", "myths-mesoamerican--the-princess-of-xibalba"):
        {"add": ["tricksters", "royalty", "family", "magic", "legends"], "remove": ["fools"]},
    ("spence-mexico-peru--the-hero-twins-in-xibalba", "myths-mesoamerican--the-hero-twins-in-xibalba"):
        {"add": ["tricksters", "animals", "family", "legends", "underdogs"]},
    ("spence-mexico-peru--quetzalcoatl-leaves-tollan", "myths-mesoamerican--quetzalcoatl-leaves-tollan"):
        {"add": ["tricksters", "greed-pride", "legends"]},
    ("spence-mexico-peru--the-founding-of-mexico", "myths-mesoamerican--the-eagle-on-the-cactus"):
        {"add": ["animals", "how-things-began", "legends"]},
    ("spence-mexico-peru--the-birth-of-huitzilopochtli", "myths-mesoamerican--the-birth-of-huitzilopochtli"):
        {"add": ["family", "legends"], "remove": ["ghosts"]},
    ("spence-mexico-peru--the-coming-of-manco-ccapac", "myths-andean--manco-capac-and-the-golden-wedge"):
        {"add": ["kindness", "how-things-began", "legends"], "remove": ["family"]},
    ("alexander-latin-american--the-caves-the-gourd-and-the-sea", "myths-south-american--the-caves-the-gourd-and-the-sea"):
        {"add": ["how-things-began", "magic", "family", "legends"]},
    ("alexander-latin-american--the-fifth-sun", "myths-mesoamerican--the-fifth-sun"):
        {"add": ["how-things-began", "underdogs", "legends"], "remove": ["quests", "gentle"]},
    ("alexander-latin-american--the-bones-from-the-underworld", "myths-mesoamerican--the-bones-from-the-underworld"):
        {"add": ["how-things-began", "magic", "legends"]},
    ("alexander-latin-american--sigu-and-the-tree-of-all-fruits", "myths-south-american--sigu-and-the-tree-of-all-fruits"):
        {"add": ["how-things-began", "animals", "tricksters", "greed-pride", "legends"],
         "remove": ["ghosts", "kindness", "quests"]},
    ("alexander-latin-american--mani-and-the-manioc", "myths-south-american--mani-and-the-manioc"):
        {"add": ["how-things-began", "family", "magic", "legends"]},
    ("alexander-latin-american--the-sun-the-moon-and-the-amazon", "myths-south-american--the-sun-the-moon-and-the-amazon"):
        {"add": ["how-things-began", "legends", "gentle"], "remove": ["quests"]},
    ("avila-huarochiri--coniraya-and-cavillaca", "myths-andean--coniraya-and-cavillaca"):
        {"add": ["tricksters", "animals", "how-things-began", "magic", "legends"], "remove": ["quests", "gentle"]},
    ("avila-huarochiri--the-llama-who-warned-of-the-flood", "myths-andean--the-llama-who-warned-of-the-flood"):
        {"add": ["animals", "how-things-began", "legends"], "remove": ["fools"]},
    ("sarmiento-incas--viracocha-makes-the-world", "myths-andean--viracocha-makes-the-world"):
        {"add": ["how-things-began", "magic", "legends"], "remove": ["quests"]},
}
for (_orig, _retold), _o in LATIN_AMERICA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "spence-mexico-peru--the-earth-giants": {"add": ["tricksters", "legends"]},
    "myths-mesoamerican--quetzalcoatl-and-the-mountain-of-food": {"add": ["how-things-began", "magic"]},
    "myths-mesoamerican--the-volcanoes": {"add": ["how-things-began", "legends"], "remove": ["kindness"]},
    "myths-andean--pachamama": {"add": ["how-things-began", "legends"], "remove": ["quests", "family"]},
    "myths-south-american--how-night-came": {"add": ["magic", "legends"], "remove": ["quests"]},
    "myths-south-american--the-guarana-eyes": {"add": ["how-things-began", "family", "magic", "legends"],
                                               "remove": ["ghosts"]},
    "myths-south-american--the-curupira": {"add": ["animals", "magic", "legends"]},
    "myths-south-american--trentren-and-caicai": {"add": ["how-things-began", "monsters", "legends"],
                                                  "remove": ["gentle"]},
    "myths-south-american--the-iara": {"add": ["magic", "legends"], "remove": ["wishes"]},
}.items():
    OVERRIDES[_sid] = _o
# Polynesia. Originals share their retellings' themes. Stories sacred to living traditions (Rangi and
# Papa, Tawhiri-ma-tea, Tane and the first woman, the Kumulipo, the two Pele stories) never get
# "magic" or "ghosts".
POLYNESIA = {
    ("grey-polynesian--rangi-and-papa", "myths-polynesian--rangi-and-papa"):
        {"add": ["family", "how-things-began", "legends"]},
    ("grey-polynesian--tawhiri-ma-tea-makes-war-on-his-brothers", "myths-polynesian--tawhiri-ma-tea"):
        {"add": ["animals", "how-things-began", "legends"], "remove": ["quests"]},
    ("grey-polynesian--maui-finds-his-parents", "myths-polynesian--maui-finds-his-parents"):
        {"add": ["tricksters", "family", "magic", "legends"], "remove": ["kindness"]},
    ("grey-polynesian--maui-and-the-sun", "myths-polynesian--maui-and-the-sun"):
        {"add": ["tricksters", "magic", "how-things-began", "legends"]},
    ("grey-polynesian--maui-fishes-up-the-land", "myths-polynesian--maui-fishes-up-the-land"):
        {"add": ["tricksters", "magic", "family", "how-things-began", "legends"]},
    ("grey-polynesian--maui-brings-fire", "myths-polynesian--maui-brings-fire"):
        {"add": ["tricksters", "magic", "how-things-began", "legends"], "remove": ["gentle"]},
    ("grey-polynesian--the-death-of-maui", "myths-polynesian--the-death-of-maui"):
        {"add": ["tricksters", "animals", "how-things-began", "legends"], "remove": ["quests", "underdogs"]},
    ("grey-polynesian--hinemoa", "myths-polynesian--hinemoa"): {"add": ["family", "legends"]},
    ("liliuokalani-kumulipo--the-kumulipo-the-first-era", "myths-polynesian--the-kumulipo"):
        {"add": ["animals", "how-things-began", "legends"], "remove": ["quests"]},
    ("westervelt-maui--hina-the-woman-in-the-moon", "myths-polynesian--hina-the-woman-in-the-moon"):
        {"add": ["family", "magic", "how-things-began", "legends"]},
    ("westervelt-volcanoes--how-pele-came-to-hawaii", "myths-polynesian--how-pele-came-to-hawaii"):
        {"add": ["family", "how-things-began", "legends"], "remove": ["underdogs"]},
    ("westervelt-volcanoes--pele-and-the-snow-goddess", "myths-polynesian--pele-and-the-snow-goddess"):
        {"add": ["how-things-began", "legends"], "remove": ["underdogs"]},
    ("thrum-hawaiian--pi-and-the-menehunes", "myths-polynesian--pi-and-the-menehunes"):
        {"add": ["magic", "how-things-began", "legends"]},
    ("pratt-samoan-creation--tangaloa-and-the-rock", "myths-polynesian--tangaloa-and-the-rock"):
        {"add": ["how-things-began", "legends"], "remove": ["quests", "ghosts"]},
    ("thomson-easter-island--hotu-matua-comes-to-rapa-nui", "myths-polynesian--hotu-matua"):
        {"add": ["quests", "how-things-began", "legends"], "remove": ["underdogs"]},
}
for (_orig, _retold), _o in POLYNESIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "westervelt-maui--maui-snares-the-sun": {"add": ["tricksters", "magic", "how-things-began", "legends"]},
    "westervelt-maui--sina-and-the-eel": {"add": ["animals", "how-things-began", "legends"]},
    "myths-polynesian--tane-and-the-first-woman": {"add": ["how-things-began", "legends"], "remove": ["quests"]},
    "myths-polynesian--kupe-and-the-octopus": {"add": ["animals", "monsters", "quests", "legends"]},
    "myths-polynesian--pania-of-the-reef": {"add": ["magic", "family", "legends"]},
    "myths-polynesian--taaroa": {"add": ["how-things-began", "legends"], "remove": ["quests"]},
    "myths-polynesian--the-birdman-race": {"add": ["animals", "how-things-began"]},
}.items():
    OVERRIDES[_sid] = _o
# Australia, Melanesia and Micronesia. Parker's Yuwaalaraay stories and the Gunai Tiddalik are sacred
# to living traditions and never get "magic" or "ghosts".
OCEANIA = {
    ("parker-australian--the-fire-makers", "myths-australian--the-fire-makers"):
        {"add": ["animals", "tricksters", "how-things-began", "legends"]},
    ("parker-australian--bahloo-the-moon-and-the-daens", "myths-australian--bahloo-the-moon"):
        {"add": ["animals", "how-things-began", "legends"]},
    ("parker-australian--mayrah-the-wind-that-blows-the-winter-away", "myths-australian--mayrah"):
        {"add": ["animals", "how-things-began", "legends", "gentle"]},
}
for (_orig, _retold), _o in OCEANIA.items():
    OVERRIDES[_orig] = OVERRIDES[_retold] = _o
for _sid, _o in {
    "parker-australian--dinewan-the-emu-and-goomblegubbon-the-bustard":
        {"add": ["animals", "how-things-began", "fables"], "remove": ["gods-heroes"]},
    "myths-australian--tiddalik": {"add": ["how-things-began", "legends"], "remove": ["fools"]},
    "myths-melanesian-micronesian--qat-buys-the-night": {"add": ["how-things-began", "magic", "legends"],
                                                         "remove": ["family", "quests"]},
    "myths-melanesian-micronesian--to-kabinana-and-to-karvuvu": {"add": ["how-things-began", "magic", "legends"]},
    "myths-melanesian-micronesian--ndengei": {"add": ["how-things-began", "monsters"], "remove": ["gentle"]},
    "myths-melanesian-micronesian--nareau-the-spider": {"add": ["how-things-began", "magic", "legends"]},
    "myths-melanesian-micronesian--olofat-brings-fire": {"add": ["how-things-began", "magic"],
                                                         "remove": ["greed-pride"]},
}.items():
    OVERRIDES[_sid] = _o
# --- end of per-shelf overrides ---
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
    if col == "kipling-justso" or re.match(r"(how|why) ", title):
        found.add("how-things-began")
    if col == "potter":
        found.add("animals")
    if col in MYTH_COLLECTIONS:
        found.add("gods-heroes")
    scary = len(re.findall(SCARY, text)) * 1000 / n
    if scary < 1.0 and "mature-themes" not in story["flags"] and not {"monsters", "ghosts"} & found:
        found.add("gentle")
    o = OVERRIDES.get(story["id"], {})
    found |= set(o.get("add", []))
    found -= set(o.get("remove", []))
    if not found:  # every story gets at least one theme: its strongest signal
        found.add(max(scores, key=scores.get))
    order = [t for t, _ in THEMES]
    return sorted(found, key=order.index)


def main():
    index = json.loads((ROOT / "index.json").read_text())
    stories = {}
    for entry in index["stories"]:
        story = json.loads((ROOT / "stories" / f"{entry['id']}.json").read_text())
        stories[entry["id"]] = {"cultures": [culture_of(story)], "themes": themes_of(story)}
    missing = [c for c, _ in CULTURES if c not in REGION_OF]
    stray = set(REGION_OF) - {c for c, _ in CULTURES}
    if missing or stray:
        raise SystemExit(f"Cultures without a region: {missing}; unknown cultures in REGIONS: {sorted(stray)}")
    out = {
        "schemaVersion": 1,
        "regions": [{"id": i, "label": l} for i, l, _ in REGIONS],
        "cultures": [{"id": i, "label": l, "region": REGION_OF[i]} for i, l in CULTURES],
        "themes": [{"id": i, "label": l} for i, l in THEMES],
        "mythCollections": [c["id"] for c in index["collections"] if c["id"] not in TALE_COLLECTIONS],
        "stories": stories,
    }
    # One story per line keeps diffs reviewable without the bulk of full indentation.
    lines = [
        "{",
        '"schemaVersion": 1,',
        f'"regions": {json.dumps(out["regions"], ensure_ascii=False)},',
        f'"cultures": {json.dumps(out["cultures"], ensure_ascii=False)},',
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
