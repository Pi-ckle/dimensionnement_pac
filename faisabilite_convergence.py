"""

On modélise la variation de puissance nécessaire lorsque l'on a modifié le diesel nécessaire sur un trajet donné par de l'hydrogène liquide (si le trajet est maximal alors on a retiré le diesel entierement).


"""

import csv
from matplotlib import pyplot as plt

from bateaux_test import charger_bateaux
from dimensionnement_batterie import decharge
from dimensionnement_pile import p_moyg
from chaine_puissance import puissance_tot_tab
from consommation import hydrogene
from faisabilite_masse_tirant import nouvelle_geometrie

RATIO_RESERVOIR_SUR_HYDROGENE = 3.466
RATIO_BATTERIE_SUR_KWH = 10.19
RATIO_PILE_SUR_KW = 21.24

RATION_RESERVOIR_SUR_FIOUL = 0.02
RATIO_FUEL_SUR_KWH = 0.1

def masse_composants_hydrogene(geo, prop, t, v):
    p_tot = puissance_tot_tab(geo, prop, v)
    p_pile = p_moyg(t, p_tot, fenetre=1800)
    p_batterie = p_tot - p_pile

    masse_h2 = hydrogene(t, p_pile, max(p_pile))[-1]
    masse_stockage_liquide = RATIO_RESERVOIR_SUR_HYDROGENE * masse_h2
    masse_batterie = RATIO_BATTERIE_SUR_KWH * decharge(t=t, p_batterie=p_batterie, decharge_initiale=0)[1] / 1000 #kWh
    masse_pile = RATIO_PILE_SUR_KW * max(p_pile) / 1000 #kW

    return masse_h2 + masse_stockage_liquide + masse_batterie + masse_pile

def masse_composants_fuel(geo, prop, t, v):
    p_tot = puissance_tot_tab(geo, prop, v)

    masse_fuel = RATIO_FUEL_SUR_KWH * max(p_tot) / 1000
    masse_reservoir = masse_fuel * RATION_RESERVOIR_SUR_FIOUL

    return masse_fuel + masse_reservoir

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


# Test :

def puissance_bateau_hydrogene_convergence(geo, prop, t, v):
    geo_modif = geo.copy()

    M = []
    P = []
    T = []

    # PREMIERE ITERATION :

    masse_fuel = masse_composants_fuel(geo_modif, prop, t, v)
    masse_h = masse_composants_hydrogene(geo_modif, prop, t, v)

    delta_m = masse_h - masse_fuel

    geo_modif = nouvelle_geometrie(delta_m, geo)

    puissance = max(puissance_tot_tab(geo_modif, prop,
                                      v))  # On prend la puissance consommée par un moteur electrique + onduleur et non thermique parce qu'on a deja enlevé le moteur thermique içi
    M.append(delta_m)
    P.append(puissance)
    T.append(geo["T_A"])

    # ITERATIONS SUIVANTES :

    for i in range(3):
        masse_fuel = 0  # Le fuel a deja été enlevé
        masse_h = masse_composants_hydrogene(geo_modif, prop, t, v)

        delta_m = masse_h - masse_fuel

        geo_modif = nouvelle_geometrie(delta_m, geo)

        puissance = max(puissance_tot_tab(geo_modif, prop, v))
        P.append(puissance)
        M.append(delta_m)
        T.append(geo["T_A"])
    return P[-1]


if "__main__" == __name__:


    geo_original = charger_bateaux("bateaux.csv")["STI Comandante"]["geo"]
    geo = geo_original.copy()
    prop = charger_bateaux("bateaux.csv")["STI Comandante"]["prop"]
    t, v = lire_profil("Vitesses/profil_vitesse_STI.csv")

    M = []
    P = []
    T = []

    # PREMIERE ITERATION :

    masse_fuel = masse_composants_fuel(geo, prop, t, v)
    masse_h = masse_composants_hydrogene(geo, prop, t, v)

    delta_m = masse_h-masse_fuel

    geo = nouvelle_geometrie(delta_m, geo_original)

    puissance = max(puissance_tot_tab(geo, prop, v)) # On prend la puissance consommée par un moteur electrique + onduleur et non thermique parce qu'on a deja enlevé le moteur thermique içi
    M.append(delta_m)
    P.append(puissance)
    T.append(geo["T_A"])


    # ITERATIONS SUIVANTES :

    for i in range(2):
        masse_fuel = 0 # Le fuel a deja été enlevé
        masse_h = masse_composants_hydrogene(geo, prop, t, v)

        delta_m = masse_h-masse_fuel

        geo = nouvelle_geometrie(delta_m, geo_original)

        puissance = max(puissance_tot_tab(geo, prop, v))
        P.append(puissance)
        M.append(delta_m)
        T.append(geo["T_A"])


    # TRACER

    # plt.plot(list(range(3)), M, label="Masse")
    plt.plot(list(range(3)), P, label="Puissance")
    # plt.plot(list(range(3)), T, label="Tirant d'eau")
    plt.legend()
    plt.show()

    print(puissance_bateau_hydrogene_convergence(geo, prop, t, v))