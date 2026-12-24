"""Offres de la boutique payées en argent réel : abonnements Premium et packs de gold.

ATTENTION : le paiement réel n'est pas encore branché. Il faudra un prestataire de paiement
(Stripe, App Store, Google Play…) et un serveur qui confirme chaque achat avant de donner
l'abonnement ou les gold. En attendant, les boutons affichent un message d'information.
"""

PAYMENT_AVAILABLE = False

# Abonnements d'un mois. Les avantages marqués « actif » sont déjà gérés par le jeu
# (ils s'appliqueront dès que le paiement sera branché).
PREMIUM_TIERS = [
    {"id": "essentiel", "name": "Premium Essentiel", "short": "Essentiel", "price": "2,99 €",
     "color": (176, 126, 84), "gift_skin": "marbre", "gift_anim": "coeurs",
     "perks": ["Problèmes et leçons illimités", "6 tournois / jour", "4 bilans / jour"]},
    {"id": "avance", "name": "Premium Avancé", "short": "Avancé", "price": "3,99 €",
     "color": (110, 180, 150), "gift_skin": "nuit", "gift_anim": "feux",
     "perks": ["Tout Essentiel", "8 tournois / jour", "6 bilans / jour", "150 gold par mois"]},
    {"id": "plus", "name": "Premium Plus", "short": "Plus", "price": "5,99 €",
     "color": (192, 192, 205), "gift_skin": "or", "gift_anim": "pluie_or", "popular": True,
     "perks": ["Tout Avancé", "10 tournois / jour", "10 bilans / jour", "300 gold par mois", "Badge PREMIUM"]},
    {"id": "pro", "name": "Premium Pro", "short": "Pro", "price": "7,99 €",
     "color": (110, 160, 230), "gift_skin": "jade", "gift_anim": "flammes", "gold_mult": 1.5,
     "perks": ["Tout Plus", "15 tournois / jour", "20 bilans / jour", "500 gold par mois", "Gold x1,5 en classé"]},
    {"id": "elite", "name": "Premium Élite", "short": "Élite", "price": "9,99 €",
     "color": (232, 190, 70), "gift_skin": "diamant", "gift_anim": "couronne", "gold_mult": 2,
     "perks": ["Tout Pro", "Tournois et bilans illimités", "800 gold par mois", "Gold x2 en classé",
               "Skins en avant-première"]},
]
TIER_BY_ID = {t["id"]: t for t in PREMIUM_TIERS}
# « gift_skin » / « gift_anim » : skin de plateau et animation de victoire offerts la première
# fois qu'on achète ce pass
# (plus le pass est cher, plus le skin offert vaut de gold).


def gold_multiplier(tier_id):
    """Multiplicateur des gold gagnés en parties classées selon l'abonnement."""
    return TIER_BY_ID.get(tier_id, {}).get("gold_mult", 1)

# Packs de gold : plus le pack est gros, plus le bonus est important.
GOLD_PACKS = [
    {"gold": 250, "price": "0,99 €", "bonus": None},
    {"gold": 1400, "price": "4,99 €", "bonus": "+10 %"},
    {"gold": 3000, "price": "9,99 €", "bonus": "+20 %"},
    {"gold": 6500, "price": "19,99 €", "bonus": "+30 %"},
    {"gold": 17500, "price": "49,99 €", "bonus": "+40 %"},
]

PAYMENT_MESSAGE = ("Le paiement en argent réel n'est pas encore disponible : "
                   "il sera branché plus tard.")
