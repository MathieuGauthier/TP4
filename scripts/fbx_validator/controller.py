
from maya import cmds

from fbx_validator import checks, fixes

# ---------------- Outils communs ----------------

def get_meshes():
    # Retourne les meshes sélectionnés, ou lève une erreur si rien n'est sélectionné
    meshes = checks.get_selected_meshes()
    if not meshes:
        raise ValueError("Sélectionne au moins un mesh dans la scène.")
    return meshes


def select_nodes(nodes):
    # Sélectionne les objets (utilisé après l'import)
    cmds.select(nodes)

# ---------------- Validation ----------------

def run_validation(settings):
    # Lance les vérifications cochées sur chaque mesh sélectionné
    meshes = checks.get_selected_meshes()
    if not meshes:
        raise ValueError("Sélectionne au moins un mesh dans la scène.")

    if not (settings["vertex"] or settings["ngons"] or settings["scale"] or settings["name"]):
        raise ValueError("Coche au moins une vérification.")

    if settings["name"] and not (settings["prefix"] or settings["suffix"]):
        raise ValueError("Pour vérifier le nom, entre un préfixe ou un suffixe.")

    results = []
    for mesh in meshes:
        if settings["vertex"]:
            results.append((mesh, checks.check_vertex_count(mesh, settings["max_vertices"])))
        if settings["ngons"]:
            results.append((mesh, checks.check_ngons(mesh)))
        if settings["scale"]:
            results.append((mesh, checks.check_scale(mesh)))
        if settings["name"]:
            results.append((mesh, checks.check_name(mesh, settings["prefix"], settings["suffix"])))
    return results


# ---------------- Nommage et couleur ----------------

def run_naming(settings):
    # Renomme les meshes sélectionnés et les colore si demandé
    meshes = checks.get_selected_meshes()
    if not meshes:
        raise ValueError("Sélectionne au moins un mesh dans la scène.")

    color = None
    if settings["use_color"]:
        color = settings["color"]

    if not (settings["new_name"] or settings["prefix"] or settings["suffix"] or color):
        raise ValueError("Entre un nom, un préfixe, un suffixe ou coche la couleur.")

    return fixes.apply_naming(
        meshes, settings["new_name"], settings["prefix"], settings["suffix"],
        color, settings["numbering"],
    )

# ---------------- Scale ----------------

def run_freeze_scale():
    # Gèle le scale des meshes sélectionnés, retourne leur nombre
    meshes = checks.get_selected_meshes()
    if not meshes:
        raise ValueError("Sélectionne au moins un mesh dans la scène.")

    fixes.freeze_scale(meshes)
    return len(meshes)
