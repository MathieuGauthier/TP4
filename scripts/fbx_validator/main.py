# FbxValidator : point d'entrée, relie l'UI et la logique

from maya import cmds

from fbx_validator import checks, ui

import_window = None
tool_window = None


# ---------------- Ouverture des fenêtres ----------------

def show():
    # Ouvre la fenêtre d'import (point de départ de l'outil)
    global import_window
    if import_window is not None:
        import_window.close()

    import_window = ui.ImportWindow(on_imported=on_fbx_imported)
    import_window.show()


def on_fbx_imported(nodes):
    # Appelée après l'import : ferme la fenêtre d'import et ouvre l'outil
    global import_window
    cmds.select(nodes)
    import_window.close()
    import_window = None
    show_tool()


def show_tool():
    # Ouvre la fenêtre de l'outil (une seule à la fois)
    global tool_window
    if tool_window is not None:
        tool_window.close()

    tool_window = ui.ToolWindow(on_validate=run_validation)
    tool_window.show()


# ---------------- Validation ----------------

def run_validation(settings):
    # Lance les vérifications cochées sur chaque mesh sélectionné
    meshes = checks.get_selected_meshes()
    if not meshes:
        raise ValueError("Sélectionne au moins un mesh dans la scène.")

    if not (settings["vertex"] or settings["ngons"] or settings["scales"]):
        raise ValueError("Coche au moins une vérification.")

    results = []
    for mesh in meshes:
        if settings["vertex"]:
            results.append((mesh, checks.check_vertex_count(mesh, settings["max_vertices"])))
        if settings["ngons"]:
            results.append((mesh, checks.check_ngons(mesh)))
        if settings["scale"]:
            results.append((mesh, checks.check_scale(mesh)))
    return results