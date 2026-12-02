# FbxValidator : corrections (modifient la scène, chacune dans un seul Ctrl+Z)

from maya import cmds


# ---------------- Nommage et couleur ----------------

def build_name(base, prefix, suffix):
    # Ajoute le préfixe et le suffixe seulement s'ils ne sont pas déjà là
    name = base
    if prefix and not name.startswith(prefix):
        name = prefix + name
    if suffix and not name.endswith(suffix):
        name = name + suffix
    return name


def check_valid_name(name):
    # Maya refuse les espaces, les accents et un nom qui commence par un chiffre
    if not (name.isidentifier() and name.isascii()):
        raise ValueError(
            f"Le nom « {name} » est invalide : pas d'espace, pas d'accent "
            "et il ne doit pas commencer par un chiffre."
        )


def apply_naming(objects, new_name, prefix, suffix, color, numbering):
    # new_name : nouveau nom de base ("" = garder le nom actuel)
    # color : tuple (r, g, b) entre 0 et 1, ou None pour ne pas colorer
    # numbering : True = numérote automatiquement (Rock_01, Rock_02...)
    # Retourne la liste des nouveaux noms

    # La numérotation n'a de sens que s'il y a un nouveau nom et plusieurs objets
    use_numbering = numbering and bool(new_name) and len(objects) > 1

    # 1. On prépare et on valide tous les noms AVANT de toucher à la scène
    plan = []
    for index, obj in enumerate(objects, start=1):
        base = obj.split("|")[-1]
        if use_numbering:
            base = f"{new_name}_{index:02d}"
        elif new_name:
            base = new_name

        final_name = build_name(base, prefix, suffix)
        check_valid_name(final_name)
        plan.append((obj, final_name))

    # Deux objets ne peuvent pas avoir le même nom : sinon Maya ajoute ses propres chiffres
    # Un set enlève les doublons : s'il est plus court que la liste, il y en avait
    final_names = [name for _, name in plan]
    if len(set(final_names)) < len(final_names):
        raise ValueError(
            "Plusieurs objets auraient le même nom. Coche la numérotation "
            "automatique, ou change le nom, le préfixe ou le suffixe."
        )

    # 2. Tout le travail est regroupé : un seul Ctrl+Z annule tout
    new_names = []
    cmds.undoInfo(openChunk=True)
    try:
        for obj, final_name in plan:
            renamed = cmds.rename(obj, final_name)

            if color:
                cmds.setAttr(renamed + ".useOutlinerColor", True)
                cmds.setAttr(
                    renamed + ".outlinerColor",
                    color[0], color[1], color[2],
                    type="float3",
                )
            new_names.append(renamed)
    finally:
        # Le finally ferme le chunk même s'il y a une erreur
        cmds.undoInfo(closeChunk=True)

    return new_names


# ---------------- Scale ----------------

def freeze_scale(objects):
    # Remet le scale à (1, 1, 1) sans changer la taille visible (Freeze Transformations)
    # Un seul Ctrl+Z annule le freeze de tous les objets
    # Si le scale est negatif, les Normales seront inversees.
    cmds.undoInfo(openChunk=True)
    try:
        for obj in objects:
            # apply=True applique la valeur dans la géométrie ;
            # on cible seulement le scale, pas la position ni la rotation
            # makeIdentity est la command maya derriere le freeze transformation
            cmds.makeIdentity(
                obj, apply=True, scale=True, translate=False, rotate=False
            )
    finally:
        cmds.undoInfo(closeChunk=True)