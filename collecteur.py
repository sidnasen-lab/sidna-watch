#!/usr/bin/env python3
"""Collecte les avis Banque mondiale du Sénégal et produit collecte.json."""
import json, re, sys, unicodedata, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone

API = "https://search.worldbank.org/api/v2/procnotices"
FICHE = "https://projects.worldbank.org/en/projects-operations/procurement-detail/"
# (expression cherchée dans le titre, mot-clé affiché, catégorie)
MOTS = [
    (r"\barchiv", "archivage", "Archivage"),
    (r"\bnumeris|\bdigiti[sz]|\bscann", "numérisation", "Numérisation"),
    (r"\bged\b|gestion electronique d|gestion documentaire|document management|records management|dematerialisation", "GED", "GED"),
    (r"\bbiblioth|\blibrar", "bibliothèque", "Bibliothèque"),
    (r"centre de documentation|fonds documentaire|documentation center|gestion des connaissances|knowledge management", "documentation", "Documentation"),
    (r"microfilm|reliure|restauration de documents|plan de classement|records? center", "archivage", "Archivage"),
    (r"\bocr\b|indexation documentaire", "numérisation", "Numérisation"),
    (r"rayonnage|compactus|mobile shelving", "équipement d'archives", "Équipement"),
]

def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))

def telecharger():
    avis = []
    for debut in range(0, 5000, 500):
        q = urllib.parse.urlencode({"format": "json", "fl": "*", "rows": 500, "os": debut,
            "project_ctry_code_exact": "SN", "srt": "noticedate", "order": "desc"})
        req = urllib.request.Request(API + "?" + q, headers={"User-Agent": "SIDNA-WATCH/6"})
        with urllib.request.urlopen(req, timeout=60) as r:
            page = json.load(r).get("procnotices", [])
        if isinstance(page, dict):
            page = list(page.values())
        avis += page
        if len(page) < 500:
            break
    if not avis:
        raise RuntimeError("aucun avis reçu : réponse de l'API à vérifier")
    if any(a.get("project_ctry_code") not in (None, "SN") for a in avis):
        raise RuntimeError("le filtre pays n'a pas été appliqué")
    return avis

def jour(v):
    v = str(v or "")[:11]
    for f, n in (("%Y-%m-%d", 10), ("%d-%b-%Y", 11)):
        try:
            return datetime.strptime(v[:n], f).date()
        except ValueError:
            pass
    return None

def trier(avis, auj):
    out = []
    for a in avis:
        if "award" in str(a.get("notice_type", "")).lower() or a.get("notice_status") == "Draft":
            continue
        titre = " — ".join(dict.fromkeys(x for x in (a.get("bid_description"), a.get("noticetitle")) if x))
        trouves = [(m, c) for rx, m, c in MOTS if re.search(rx, norm(titre))]
        if not trouves:
            continue
        limite, publie = jour(a.get("submission_deadline_date")), jour(a.get("noticedate"))
        if limite and limite < auj:
            continue
        if not limite and (not publie or publie < auj - timedelta(days=90)):
            continue
        out.append({"obj": titre, "org": a.get("agency_name") or a.get("contact_organization") or "",
            "cat": trouves[0][1], "deadline": limite.isoformat() if limite else "",
            "url": FICHE + str(a.get("id")), "ref": a.get("bid_reference_no") or "",
            "procedure": a.get("procurement_method_name") or "", "lieu": "Sénégal",
            "tags": [m for m, _ in trouves] + ["Banque mondiale"]})
    return out

def ecrire(nom, donnees):
    with open(nom, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=2)

def main():
    auj = date.today()
    avis = telecharger()
    retenus = trier(avis, auj)
    try:
        with open("manuel.json", encoding="utf-8") as f:
            retenus += json.load(f)
    except FileNotFoundError:
        pass
    ecrire("collecte.json", retenus)
    ecrire("etat.json", {"date": datetime.now(timezone.utc).isoformat(), "lus": len(avis), "retenus": len(retenus)})
    print(f"{len(avis)} avis lus, {len(retenus)} retenus")

if __name__ == "__main__":
    main()
