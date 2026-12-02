# FbxValidator : point d'entrée, ouvre les fenêtres

from fbx_validator import controller, ui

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
    controller.select_nodes(nodes)
    import_window.close()
    import_window = None
    show_tool()


def show_tool():
    # Ouvre la fenêtre de l'outil (une seule à la fois)
    global tool_window
    if tool_window is not None:
        tool_window.close()

    tool_window = ui.ToolWindow(
        on_validate = controller.run_validation,
        on_apply = controller.run_naming,
        on_freeze_scale = controller.run_freeze_scale,
    )
    tool_window.show()