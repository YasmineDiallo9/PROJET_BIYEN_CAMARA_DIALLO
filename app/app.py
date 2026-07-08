"""
EcoSort-Search — Application Streamlit (interface éco / nature).

Flux utilisateur :
1. L'utilisateur saisit le nom d'un produit de consommation courante.
2. L'app scrape la recherche Jumia en direct et affiche 3 à 5 résultats
   sous forme de cartes.
3. L'utilisateur sélectionne un produit.
4. L'IA attribue la consigne de tri et colore l'écran aux couleurs de la
   poubelle correspondante.

Le thème de base (couleurs Streamlit) est défini dans .streamlit/config.toml ;
le CSS ci-dessous ajoute l'identité visuelle (cartes, en-tête, badges).
"""

import logging

import requests
import streamlit as st

from classifier import classify_product
from config import BINS
from scraper import download_image, search_jumia

logging.basicConfig(level=logging.INFO)

st.set_page_config(
    page_title="EcoSort-Search",
    page_icon="♻️",
    layout="centered",
)

# ---------------------------------------------------------------------------
# CSS global — identité éco / nature
# ---------------------------------------------------------------------------
BASE_CSS = """
<style>
/* En-tête "feuille" */
.eco-hero {
    background: linear-gradient(135deg, #2E7D4F 0%, #4CA36B 100%);
    border-radius: 18px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    color: #FFFFFF;
}
.eco-hero h1 {
    color: #FFFFFF !important;
    font-size: 1.9rem;
    margin: 0 0 0.3rem 0;
}
.eco-hero p {
    color: #E4F2E9 !important;
    margin: 0;
    font-size: 0.95rem;
}

/* Cartes produit */
.product-card {
    background: #FFFFFF;
    border: 1px solid #D5E6D0;
    border-radius: 16px;
    padding: 1rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 2px 6px rgba(46, 125, 79, 0.08);
    transition: box-shadow 0.2s ease, transform 0.2s ease;
}
.product-card:hover {
    box-shadow: 0 6px 16px rgba(46, 125, 79, 0.18);
    transform: translateY(-2px);
}
.product-name {
    font-weight: 600;
    color: #1F3324;
    line-height: 1.35;
    margin-bottom: 0.3rem;
}
.product-price {
    display: inline-block;
    background: #E4EFE0;
    color: #2E7D4F;
    font-weight: 700;
    border-radius: 999px;
    padding: 0.15rem 0.75rem;
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
}
.product-card img {
    border-radius: 12px;
    object-fit: cover;
}

/* Boutons */
.stButton > button {
    border-radius: 999px;
    font-weight: 600;
}

/* Carte verdict */
.verdict-card {
    background: rgba(255, 255, 255, 0.92);
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    margin-top: 0.8rem;
}
.verdict-card h2, .verdict-card p, .verdict-card li, .verdict-card span {
    color: #1F3324 !important;
}
</style>
"""
st.markdown(BASE_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# État de session
# ---------------------------------------------------------------------------
if "products" not in st.session_state:
    st.session_state.products = []
if "result" not in st.session_state:
    st.session_state.result = None
if "selected_product" not in st.session_state:
    st.session_state.selected_product = None


def reset_result():
    st.session_state.result = None
    st.session_state.selected_product = None


# ---------------------------------------------------------------------------
# Fond d'écran coloré selon le verdict (prioritaire sur le thème)
# ---------------------------------------------------------------------------
def apply_bin_theme(bin_key: str | None):
    """Colore tout l'écran aux couleurs de la poubelle du verdict."""
    if bin_key is None:
        return
    bin_info = BINS[bin_key]
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bin_info["color"]} !important;
        }}
        .stApp p, .stApp h1, .stApp h2, .stApp h3,
        .stApp label, .stApp span, .stApp li {{
            color: {bin_info["text_color"]} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


current_bin = st.session_state.result.bin_key if st.session_state.result else None
apply_bin_theme(current_bin)

# ---------------------------------------------------------------------------
# En-tête
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="eco-hero">
        <h1>♻️ EcoSort-Search</h1>
        <p>Cherchez un produit sur Jumia, l'IA vous indique la bonne poubelle
        pour son emballage. Un petit geste, un grand tri. 🌿</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Étape 1 — Recherche
# ---------------------------------------------------------------------------
with st.form("search_form"):
    keyword = st.text_input(
        "Nom du produit",
        placeholder="Ex : bouteille d'eau, écouteurs bluetooth, pot de confiture…",
    )
    submitted = st.form_submit_button(
        "🔍 Rechercher sur Jumia", use_container_width=True
    )

if submitted and keyword.strip():
    reset_result()
    with st.spinner("Interrogation de Jumia en cours…"):
        try:
            st.session_state.products = search_jumia(keyword.strip(), max_results=5)
        except requests.RequestException as exc:
            st.session_state.products = []
            st.error(
                "Impossible de joindre Jumia pour le moment. "
                f"Vérifiez votre connexion et réessayez. Détail : {exc}"
            )
    if not st.session_state.products:
        st.warning("Aucun produit trouvé. Essayez un autre mot-clé.")

# ---------------------------------------------------------------------------
# Étape 2 — Sélection du produit (cartes)
# ---------------------------------------------------------------------------
if st.session_state.products and st.session_state.result is None:
    st.subheader("🛒 Résultats Jumia — choisissez votre produit")

    for i, product in enumerate(st.session_state.products):
        with st.container():
            st.markdown('<div class="product-card">', unsafe_allow_html=True)
            col_img, col_info = st.columns([1, 2.6], vertical_alignment="center")

            with col_img:
                if product.image_url:
                    st.image(product.image_url, use_container_width=True)
                else:
                    st.markdown("### 🖼️")

            with col_info:
                st.markdown(
                    f'<div class="product-name">{product.name}</div>'
                    f'<div class="product-price">💰 {product.price}</div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    "♻️ Trier ce produit",
                    key=f"select_{i}",
                    use_container_width=True,
                ):
                    st.session_state.selected_product = product
                    with st.spinner("Analyse du produit par l'IA…"):
                        image_bytes = download_image(product.image_url)
                        st.session_state.result = classify_product(
                            product.name, image_bytes
                        )
                    st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Étape 3 — Verdict de tri
# ---------------------------------------------------------------------------
if st.session_state.result is not None:
    result = st.session_state.result
    bin_info = result.bin
    product = st.session_state.selected_product

    st.markdown('<div class="verdict-card">', unsafe_allow_html=True)
    st.header(f"{bin_info['emoji']} {bin_info['label']}")
    if product is not None:
        st.markdown(f"**Produit analysé :** {product.name}")
    st.markdown(bin_info["description"])

    if result.material is not None:
        st.markdown(
            f"**Matière détectée par l'IA :** `{result.material}` "
            f"(confiance : {result.confidence:.0%})"
        )
        with st.expander("Voir la distribution complète des probabilités"):
            for cls, p in sorted(
                result.probabilities.items(), key=lambda x: -x[1]
            ):
                st.progress(p, text=f"{cls} — {p:.1%}")
    elif result.bin_key == "D3E":
        st.markdown(
            "**Décision :** produit électronique détecté à partir de son nom "
            "(pile, batterie ou alimentation électrique)."
        )
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("↺ Nouvelle recherche", use_container_width=True):
        st.session_state.products = []
        reset_result()
        st.rerun()
