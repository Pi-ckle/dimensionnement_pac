"""
Renvoie la puissance moyenne consommée par l'ensemble {batteries, piles} en W
Renvoie les caractéristiques de base de la pile et de la batterie
Paramètres : Géométrie, propulsion, vitesses (csv)
"""

import csv
from scipy.integrate import trapezoid
# from resistance_prop import Boatprop
from bateaux_test import charger_bateaux
from dimensionnement_pile import p_moy, p_moyg
from chaine_puissance import puissance_tot_tab, puissance_moteur_diesel_tab
from dimensionnement_batterie import batterie
from consommation import hydrogene
from faisabilite_convergence import puissance_bateau_hydrogene_convergence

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
    p_pile = p_moyg(t, p_tot, fenetre=1800)
    p_bat = p_tot - p_pile
    return {"p_moy [W]" : p_moy(t, p_tot), # Puissance moyenne consommée par l'ensemble du bateau
            "Pile_max [W]" : max(p_pile), # Puissance maximale nécessaire pour la pile
            "Batterie [Wh]" : batterie(t, p_bat, E_res=0)["E_u"] * 1.1, # Energie dans la batterie avec E_reserve = 10% de E_u
            "E_tot_pile [J]" : trapezoid(x=t, y=p_pile), # Energie totale fournie par la pile
            # "Vitesse nominale moteur [rad/s]" : Boatprop(**prop).vitesse_nominale(),
            "Masse d'hydrogène consommée (kg)" : hydrogene(t, p_pile, max(p_pile))[-1], # Code de Timothée
            "Puissance moteur diesel [kW]" : max(puissance_moteur_diesel_tab(geo, prop, v)) / 10**3, # Puissance demandée à l'ensemble du moteur
            "Puissance moteur hydrogène [kW]" : puissance_bateau_hydrogene_convergence(geo, prop, t, v) / 10**3, # Puissance après boucle de retroaction, PREMIERE APPROXIMATION
            }

# EXEMPLE D'UTILISATION

geo = charger_bateaux("bateaux.csv")["STI Comandante"]["geo"]
prop = charger_bateaux("bateaux.csv")["STI Comandante"]["prop"]
t, v = lire_profil("Vitesses/profil_vitesse_STI.csv")

print(geo)
print(prop)
print(t, v)
print(main(geo, prop, t, v))