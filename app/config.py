"""
Configuration centrale du projet EcoSort-Search.

- Classes du dataset Kaggle "Garbage Classification" (ordre alphabétique,
  identique à celui produit par image_dataset_from_directory).
- Mapping matière -> poubelle officielle du sujet.
- Détection D3E (électronique) par mots-clés, car le dataset ne contient
  pas de classe électronique dédiée.
"""

# ---------------------------------------------------------------------------
# Classes du modèle (ordre alphabétique = ordre des sorties du réseau)
# ---------------------------------------------------------------------------
MODEL_CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]

IMG_SIZE = (224, 224)  # taille d'entrée MobileNetV2
MODEL_PATH = "models/modele_eco_sort.h5"

# ---------------------------------------------------------------------------
# Définition officielle des 5 poubelles (cf. sujet)
# ---------------------------------------------------------------------------
BINS = {
    "JAUNE": {
        "label": "Poubelle JAUNE",
        "emoji": "🟡",
        "color": "#F2C511",
        "text_color": "#1a1a1a",
        "description": (
            "Emballages ménagers légers : bouteilles plastiques, canettes, "
            "boîtes de conserve, briques, flacons, cartons de colis."
        ),
    },
    "VERTE": {
        "label": "Poubelle VERTE",
        "emoji": "🟢",
        "color": "#1E8B4E",
        "text_color": "#ffffff",
        "description": (
            "Verres d'emballage uniquement : bouteilles, pots de confiture, "
            "bocaux. Vaisselle cassée interdite."
        ),
    },
    "BLEUE": {
        "label": "Poubelle BLEUE",
        "emoji": "🔵",
        "color": "#1B6DC1",
        "text_color": "#ffffff",
        "description": (
            "Papiers graphiques propres : journaux, magazines, prospectus, "
            "cahiers, livres, enveloppes."
        ),
    },
    "D3E": {
        "label": "Bac Électronique (D3E)",
        "emoji": "🎛️",
        "color": "#6E6E73",
        "text_color": "#ffffff",
        "description": (
            "Produits à pile, batterie ou prise : smartphones, écouteurs, "
            "chargeurs, mixeurs, montres. À déposer en point de collecte D3E."
        ),
    },
    "MARRON": {
        "label": "Poubelle MARRON / NOIRE",
        "emoji": "⚫",
        "color": "#4A3728",
        "text_color": "#ffffff",
        "description": (
            "Déchets résiduels non recyclables : restes alimentaires, films "
            "et sachets plastiques souples, hygiène, multicouches."
        ),
    },
}

# ---------------------------------------------------------------------------
# Mapping matière (sortie du modèle) -> poubelle
# ---------------------------------------------------------------------------
MATERIAL_TO_BIN = {
    "plastic": "JAUNE",
    "metal": "JAUNE",
    "cardboard": "JAUNE",
    "glass": "VERTE",
    "paper": "BLEUE",
    "trash": "MARRON",
}

# ---------------------------------------------------------------------------
# Détection D3E par mots-clés (prioritaire sur la prédiction du modèle,
# car le dataset Kaggle ne contient pas de classe électronique)
# ---------------------------------------------------------------------------
D3E_KEYWORDS = [
    # téléphonie / audio
    "phone", "téléphone", "telephone", "smartphone", "iphone", "samsung",
    "tecno", "infinix", "itel", "xiaomi", "redmi", "oppo", "huawei",
    "écouteur", "ecouteur", "earbud", "earphone", "headphone", "casque",
    "airpod", "bluetooth", "enceinte", "speaker", "haut-parleur",
    # alimentation / énergie
    "chargeur", "charger", "câble usb", "cable usb", "usb-c", "power bank",
    "powerbank", "batterie", "battery", "pile", "adaptateur", "adapter",
    # électroménager
    "mixeur", "mixer", "blender", "bouilloire", "kettle", "fer à repasser",
    "iron", "ventilateur", "fan", "micro-onde", "microwave", "réfrigérateur",
    "frigo", "fridge", "congélateur", "freezer", "climatiseur", "clim",
    "aspirateur", "vacuum", "machine à laver", "washing machine",
    "cuisinière électrique", "friteuse", "air fryer", "grille-pain", "toaster",
    # informatique / image
    "ordinateur", "laptop", "pc ", "notebook", "macbook", "tablette", "tablet",
    "ipad", "clavier", "keyboard", "souris", "mouse", "écran", "ecran",
    "monitor", "télévision", "television", "tv ", "smart tv", "imprimante",
    "printer", "scanner", "caméra", "camera", "webcam", "disque dur",
    "clé usb", "cle usb", "flash drive", "carte mémoire", "routeur", "router",
    "modem", "décodeur", "decodeur", "console", "playstation", "xbox",
    "manette", "gamepad", "drone",
    # divers électriques
    "montre connectée", "smartwatch", "montre digitale", "lampe led",
    "ampoule", "bulb", "rasoir électrique", "tondeuse", "clipper",
    "sèche-cheveux", "seche-cheveux", "hair dryer", "lisseur",
    "électrique", "electrique", "electric", "electronic", "électronique",
    "electronique", "rechargeable", "sans fil", "wireless",
]


def is_electronic(product_name: str) -> bool:
    """Retourne True si le nom du produit correspond à un D3E."""
    name = f" {product_name.lower()} "
    return any(kw in name for kw in D3E_KEYWORDS)
