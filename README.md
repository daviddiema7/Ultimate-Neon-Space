# ULTIMATE NEON SPACE - Projet R506

**Auteur :** Diema David
**Module :** R506 - Sensibilisation Multimédia


---

## Description

Ultimate Neon Space est une application interactive développée en Python dans le cadre du module R506. Il s'agit d'un jeu d'arcade spatial conçu comme une démonstration technique des concepts multimédias.

La particularité de ce projet est de ne charger aucune ressource externe (pas d'images, pas de sprites). Tout le visuel est généré en temps réel par le code. Cela permet de mettre en pratique les concepts clés du cours :
* Le dessin vectoriel (calcul de coordonnées et transformations mathématiques).
* Le traitement matriciel (manipulation de pixels et filtres via NumPy).
* La gestion dynamique des couleurs (modèle HSV et synthèse additive).

## Installation

Le projet nécessite Python 3.12 

1. Ouvrez un terminal dans le dossier du projet.
2. Installez les bibliothèques nécessaires (Pygame, NumPy et DrawSVG) avec la commande suivante :

pip install pygame numpy drawsvg ou pip install -r requirements.txt

## Lancement

Une fois les dépendances installées, lancez le jeu avec la commande :

python main.py

## Commandes et Fonctionnalités Techniques

Le jeu se contrôle au clavier. :

* FLÈCHES DIRECTIONNELLES : Se déplacer.
 

* ESPACE : Tirer.
 

* TOUCHE P : Mode Pause avec Filtre.
  
* TOUCHE F11 : Exporter en SVG.
  

* TOUCHE F12 : Exporter en PNG.
  

## Structure des fichiers

* main.py : Code source principal contenant l'intégralité du moteur.
* README.md : Ce fichier de documentation.
* (Générés à l'exécution) : Les fichiers de capture (.png et .svg) apparaîtront à la racine du dossier.