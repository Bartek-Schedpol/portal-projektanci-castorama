# -*- coding: utf-8 -*-
"""STEP -> OBJ (siatka, mm, Z-up) dla 32_castorama_modele_3d.py — uruchamiane przez FreeCADCmd (FreeCAD 0.20).
Ścieżki w zmiennych środowiskowych STP_IN, OBJ_OUT (FreeCADCmd nie przekazuje argumentów do skryptu)."""
import os
import Part, MeshPart
sh = Part.Shape(); sh.read(os.environ['STP_IN'])
m = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.3, AngularDeflection=0.35, Relative=False)
m.write(os.environ['OBJ_OUT'])
print('STEP->OBJ', m.CountFacets)
