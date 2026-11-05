"""Project-defined development vocabulary, not an official taxonomy."""
from .common import canonical, sha

CATALOGUE = {
    "version": "development-1",
    "human_review": "pending",
    "categories": {
        "transport": {"label": "Samferdsel", "terms": ["kollektivtransport", "busstilbud", "sykkelveg"]},
        "land_use": {"label": "Areal og bolig", "terms": ["arealplan", "reguleringsplan", "boligplan"]},
        "environment": {"label": "Miljø og klima", "terms": ["klimaplan", "naturmangfold", "miljøplan"]},
        "education": {"label": "Utdanning", "terms": ["skolestruktur", "opplæringsplan"]},
        "culture": {"label": "Kultur og bibliotek", "terms": ["bibliotekplan", "kulturplan"]},
        "outdoors": {"label": "Idrett og friluftsliv", "terms": ["friluftsplan", "idrettsplan"]},
        "water_waste": {"label": "Vann og avfall", "terms": ["avfallsplan", "vannforsyning"]},
        "care_services": {"label": "Helse- og omsorgstjenester (overordnet)", "terms": ["omsorgsplan", "helseplan"]},
        "business": {"label": "Næring og reiseliv", "terms": ["næringsplan", "reiselivsplan"]},
        "governance": {"label": "Styring og medvirkning", "terms": ["medvirkningsstrategi", "demokratiplan"]},
    },
}


def catalogue_hash():
    return sha(canonical(CATALOGUE))
