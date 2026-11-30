"""
Renvoie la puissance moyenne consommée par l'ensemble {batteries, piles} en W
Renvoie les caractéristiques de base de la pile et de la batterie
Paramètres : Géométrie, propulsion, vitesses (csv)
"""

import csv
from scipy.integrate import trapezoid
from bateaux_test import charger_bateaux
from dimensionnement_pile import p_moy, p_moyg
from chaine_puissance import puissance_tot_tab
from dimensionnement_batterie import batterie

def lire_profil(chemin):
    t, v = [], []
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        lecteur = csv.DictReader(f)
        for ligne in lecteur:
            ti = (ligne.get("t") or "").strip()
            vi = (ligne.get("v") or "").strip()
            if not ti or not vi:  # ignore les lignes vides ou incomplètes
                continue
            t.append(float(ti))
            v.append(float(vi))
    return t, v

def main(geo, prop, t, v):
    p_tot = puissance_tot_tab(geo, prop, v)
    p_pile = p_moyg(t, p_tot)
    p_bat = p_tot - p_pile
    return {"p_moy [W]" : p_moy(t, p_tot), # Puissance moyenne consommée par l'ensemble du bateau
            "Pile [W]" : max(p_pile), # Puissance maximale nécessaire pour la pile
            "Batterie [Wh]" : batterie(t, p_bat, E_res=0)["E_u"], # Energie dans la batterie avec E_reserve = 0 Wh
            "E_tot_pile [J]" : trapezoid(x=t, y=p_pile), # Energie totale consommée par la pile
            }

# EXEMPLE D'UTILISATION

geo = charger_bateaux("bateaux.csv")["Pont-Aven"]["geo"]
prop = charger_bateaux("bateaux.csv")["Pont-Aven"]["prop"]
t, v = lire_profil("Vitesses/profil_vitesse_aleatoire.csv")

print(main(geo, prop, t, v))