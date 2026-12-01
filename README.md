# Dimensionnement {pile à combustible, batterie}

## Scripts principaux : 

### resistance_geo.py
Création d'une classe Boatgeo qui permet la mise en place d'un calcul de la resistance du bateau et d'une classe Appendage qui prend en compte la resistance de l'appendice de la coque (safran, quille de roulis, etc.)\
**Objectif** Calculer la puissance pour déplacer le bateau en fonction de sa vitesse (et reciproquement) \
**Paramètres** : Vitesse ou puissance, Géométrie du bateau :

|  Paramètre | Signification| Valeur défaut |
| --- | --- | --- |
| L | Longueur à la flotaison (m) | NECESSAIRE |
| B | Largeur à la flotaison (m) | NECESSAIRE  |
| T_A | Tirant d'eau arrière (m) | NECESSAIRE |
| T_B | Tirant d'eau avan (m) | NECESSAIRE |
| volume | Volume de carène (m3) | NECESSAIRE |
| lcb | Centre de carène, en % de L, positif  vers l'avant (%)| NECESSAIRE |
| C_M | Cefficient de maître-couple | None (calculé) |
| C_WP | Coefficient de flotaison | None (calculé) |
| A_BT | Aire du bulbe à l'étrave (m2)(0 si aucun)  | 0 |
| h_B | Hauteur du centre du bulbe au-dessus de la quille (m)(0 si aucun) | 0 |
| A_T | Aire immergée du tableau arrière à l'arrêt  (m2)(0 si aucun)| 0 |
| C_stern | Forme de l'arrière  (-25 pram, -10 en V, 0 normal, +10 en U)| 0 |
| S | Surface mouillée (m2) | None (calculé) |
| i_e | Demi-angle d'entrée (°) | None (calculé) |
| appendages | Liste d'appendages (objets de type Appendage) | None |
| d_thruster | Diamètre du tunnel de propulseur d'étrave  (m)(0 si aucun)| 0 |
| C_BTO | Coefficient du tunnel d'étrave | 0.003 |
| k_S | Rugosité de la coque (m) (150 µm est inclus dans C_A) | 150e-6 |
| rho | Masse volumique (kg/m3) de l'eau | 1025.0 |
| nu | Viscosité cinématique (m²/s) de l'eau | 1.1883e-6 |
| g | Pesanteur  (m/s2)| 9.81 |
| method | Méthode de calcul utilisée ("1982" ou "1984") | "1982" |


**Méthode** : Mise en place des formules de resistance de Holtrop & Mennen (1982) et la révision de Holtrop en 1984 pour des nombres de Froude élevés. Prise en compte des appendages du bateau


### resistance_prop.py
Création d'une classe Boatprop qui permet de calculer les rendemments des composants {Hélice, Moteur, Onduleur} \
**Objectif** : Calculer la puissance p_dc fournie par l'ensemble {PAC, batteries} au moteur en connaissance la resistance du bateau \
**Paramètres** : Caractéristiques de l'hélice, la ligne d'arbre, le moteur electrique et l'onduleur.

|  Paramètre | Signification| Valeur défaut |
| --- | --- | --- |
| n_helices | Nombre d'hélices (i.e., nombre de moteurs) | 1 |
| w | Sillage | None (calculé) |
| t | Succion | None (calculé) |
| eta_0 | Rendement de l'hélice en eau libre | 0.6 |
| C_P | Coefficient prismatique  de l'hélice| None (Boatgeo) |
| lcb | Centre de carène, % de L vers l'avant  du milieu (%)| None (Boatgeo) |
| AE_A0 | Fraction de surface développée  par l'hélice| 0.55 |
| p/D | Rapport pas / diamètre de l'hélice| 1.0 |
| eta_R | Rendement relatif de rotation de l'hélice| None (calculé) |
| eta_pal | Paliers, presse-étoupe  de la ligne d'arbre| 0.98 |
| eta_red | Rendement d'un étage de réduction | 0.975 |
| n_red | Nombre d'étage (0 si entraînement direct) | 0 |
| P_n | Puissance mécanique nominale du moteur (W) | NECESSAIRE |
| eta_n | Rendement nominal | 0.9 |
| part_joule | Part des pertes nominales due à l'effet joule dans le cuivre| 0.5 |
| alpha | Exposant des pertes fer et mécaniques | 1.5 |
| c | Couple hélice au régime nominal / couple nominal | 1.0 |
| eta_ond| Rendement nominal de l'onduleur | 0.97 |
| p0 | Consommation à vide  de l'onduleur/ P_el nominal | 0.005 |
| beta | Part linéaire des pertes de l'onduleur | 0.5 |





**Méthode** :


### chaine_puissance.py
Utilisation de la classe Boatgeo et Boatprop pour calculer la puissance totale en fonction du temps étant donné liste de vitesses en m/s. Fonction puissance_tot_tab(geo, prop, V) \
**Objectif** : Trouver P_tot(t) \
**Paramètres** : Dictionnaire geo avec les paramètres de Boatgeo, dictionnaire prop avec les paramètres de Boatprop, un tableau de vitesses\
--> Prise en compte de la puissance auxiliaire du bateau manquante (ce qui donne p_pac = 0 parfois ...)

### dimensionnement_pile.py
Dimensionner la pile a combustible en fonction de p_tot, grace à la puissance moyenne, puissance minimale et maximale, et la rampe maximale nécessaire. Création d'une fonction pac(t, p_dc, method, **params) qui renvoie (dictionnaire avec les besoins, p_batterie) selon une méthode de fonctionnement de la pile choisie. \
**Objectif** : Dimensionner la pile à combustibles\
**Fonctions** : 
- Les différentes méthodes d'utilisation de la pile a combustible (moyenne, moyenne glissante, passe bas, Fourier, ou pente limitée) stockées dans le dictionnaire METHODES
- besoin_pile(t, p_pile) qui renvoie un dictionnaire avec les besoins
- pac(t, p_dc, method, **params) qui combine METHODES et besoin_pile et renvoie dictionnaire avec les besoins

### dimensionnement_batterie.py
Dimensionner la batterie en fonction de la puissance qui lui est demandée (tableau t et tableau p_batterie) selon la capacité utile, la capacité nominale, la puissance maximale de charge et de décharge, le C-rate en charge et en décharge. Il faut avoir déjà choisi la méthode de fonctionnement de la pile. \
**Objectif** : Dimensionner la batterie \
**Fonctions** : batterie(t, p_batterie, E_res, mu_c mu_d, SoC_min, SoC_max, SoH_FdV) \
**Approximation** : On ne recalcule pas le profile de puissance en fonction de la batterie choisie, on reste sur un modèle plus théorique. 

## Scripts annexes :
### bateaux_test.py
Permet d'btenir les paramètres geo et prop, ainsi que le nom et le type de bateau, à partir d'un fichier csv avec des bateaux. Fait par IA. \
**Fonctions** : charger_bateau(chemin) renvoie un dictionnaire avec le nom de chaque bateau, qui a pour valeurs type, geo, prop, remarque.

### interface_v3.py
Mise en place d'une fonction lancer(paramètres) qui permet de lancer la simulation. Fait par IA. 

### main.py
Permet d'adapter les fonctions principales au format demandé par la fonction interface_v3.lancer(). Fait par IA

### sorties.py
Renvoie les grandeurs nécessaires pour les autres simulations. 

### Vitesses/generateur_profil.py
Permet de créer à la main des profils de vitesse avec du bruit, renvoyés au format .csv. Fait par IA. 

# A faire :  
- Détailler les différentes méthodes de Boatprop
- Prise en compte de p_aux dans chaine_puissance.py (notamment par rapport à la conservation de l'hydrogène)
- Implémenter les méthodes manquantes de dimensionnement_pile.py