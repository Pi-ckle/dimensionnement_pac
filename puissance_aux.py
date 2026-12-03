import numpy as np
from resistance_geo import Boatgeo
from resistance_prop import Boatprop

def puissance_aux(geo, prop, type, V):
    """
    Estime la puissance auxiliaire consommée par le bateau selon sa taille et sa catégorie, selon les données de l'OMI (PRECISER LE RAPPORT EN QUESTION)
    """
    boatgeo = Boatgeo(**geo)
    boat = Boatprop.from_boatgeo(boatgeo, **prop)
