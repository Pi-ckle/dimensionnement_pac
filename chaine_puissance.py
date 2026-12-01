import numpy as np
from resistance_geo import Boatgeo
from resistance_prop import Boatprop
from bateaux_test import BATEAUX


# ---------------------------------------------------------------------
# Obtention de la courbe de puissance
# ---------------------------------------------------------------------
def puissance_moteur_diesel_tab(geo, prop, V):
    """sert a calculer le debit de diesel dans consommation.py"""
    boatgeo = Boatgeo(**geo)
    boat = Boatprop.from_boatgeo(boatgeo, **prop)
    return [boat.p_moteur_diesel(boatgeo.P_E(v)) for v in V]

def puissance_dc(geo, prop, V):
    boatgeo = Boatgeo(**geo)
    boat = Boatprop.from_boatgeo(boatgeo, **prop)
    return boat.p_dc(boatgeo.P_E(V))

"""PUISSANCE AUXILIAIRE"""

def puissance_tot(geo, prop, V:float, p_aux=0):
    return puissance_dc(geo, prop, V) * 1.1 # EN PREMIERE APPROCHE ON PREND P_AUX = 10 % de P_DC

def puissance_tot_tab(geo, prop, V, p_aux=0):
    boatgeo = Boatgeo(**geo)
    boat = Boatprop.from_boatgeo(boatgeo, **prop)
    return np.array([boat.p_dc(boatgeo.P_E(v)) * 1.1 for v in V])

if __name__=='__main__':
    for nom, (geo, prop, V) in BATEAUX.items():
        print(f"{nom} utilise {puissance_tot(geo, prop, V)/10**3:.2f}kW à 10 noeuds")