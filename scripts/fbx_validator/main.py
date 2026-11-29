# ----------- Point d'entrée de FbxValidator : relie l'UI et la logique ---------------

from maya import cmds

from fbx_validator import ui

import_window = None


def show():
    # Ouvre la fenêtre d'import (point de départ de l'outil).
    global import_window
    if import_window is not None:
        import_window.close()

    import_window = ui.ImportWindow(on_imported=on_fbx_imported)
    import_window.show()


def on_fbx_imported(nodes):
    # Appelée après l'import : ferme la fenêtre d'import et ouvre l'outil.
    global import_window
    cmds.select(nodes)
    import_window.close()
    import_window = None

    # À remplacer par l'ouverture de la fenêtre de l'outil (prochaines portions)
    print(f"{len(nodes)} objets importés, la fenêtre de l'outil s'ouvrira ici.")