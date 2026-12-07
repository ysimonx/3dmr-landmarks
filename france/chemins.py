"""Où trouver vue-3d-ign : la variable VUE3D_IGN, sinon le dépôt rangé à côté de celui-ci
(chemin pris depuis ce fichier, liens symboliques résolus, et non depuis le dossier courant)."""
import os

ICI = os.path.dirname(os.path.realpath(__file__))
VUE3D_IGN = os.environ.get("VUE3D_IGN", os.path.normpath(os.path.join(ICI, "..", "..", "vue-3d-ign")))
