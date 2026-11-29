

 #-------------------- Import de fichiers FBX dans Maya. -----------------------------

import os

from maya import cmds


def load_fbx_plugin():
    # Charge le plugin FBX de Maya s'il ne l'est pas déjà.
    if not cmds.pluginInfo("fbxmaya", query=True, loaded=True):
        cmds.loadPlugin("fbxmaya")


def import_fbx(file_path):
    
    #Importe un FBX et retourne la liste des transforms importés.
    # Lève ValueError si le fichier est invalide,
    # et RuntimeError si l'import échoue dans Maya.
    
    if not file_path or not os.path.isfile(file_path):
        raise ValueError("Le fichier est introuvable.")
    if not file_path.lower().endswith(".fbx"):
        raise ValueError("Le fichier doit être un .fbx.")

    load_fbx_plugin()

    # Tout l'import devient UNE seule action dans l'historique (un Ctrl+Z)
    cmds.undoInfo(openChunk=True)
    try:
        new_nodes = cmds.file(
            file_path,
            i=True,
            type="FBX",
            ignoreVersion=True,
            returnNewNodes=True,
        )
    finally:
        cmds.undoInfo(closeChunk=True)

    return cmds.ls(new_nodes, type="transform")