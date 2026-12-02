# FbxValidator : vérifications (lecture seule, ne modifie jamais la scène)

from maya import cmds


# ---------------- Outils de lecture ----------------

def get_selected_meshes():
    # Retourne la liste des meshes sélectionnés (liste vide si rien)
    selection = cmds.ls(selection=True, transforms=True)
    meshes = []
    for obj in selection:
        # Un mesh a une "shape" de type mesh sous son transform
        shapes = cmds.listRelatives(obj, shapes=True, type="mesh")
        if shapes:
            meshes.append(obj)
    return meshes


def make_result(name, passed, message):
    # Crée un résultat de vérification (même forme pour toutes les vérifications)
    return {"name": name, "passed": passed, "message": message}


# ---------------- Nombre de vertex ----------------

def check_vertex_count(obj, max_vertices):
    # Vérifie que l'objet ne dépasse pas le nombre maximal de vertex
    count = cmds.polyEvaluate(obj, vertex=True)
    passed = count <= max_vertices # verifie si le nombre de vertex est plus petit ou egale.

    if passed:
        message = f"{count} vertex (maximum : {max_vertices})"
    else:
        message = f"{count} vertex, la limite est de {max_vertices}"

    return make_result("Nombre de vertex", passed, message)


# ---------------- N-Gons ----------------

def find_ngons(obj):
    # Retourne la liste des faces de l'objet qui ont plus de 4 côtés
    # polyInfo retourne une ligne de texte par face, par exemple :
    # "FACE      0:      0      1      2      3 \n"
    # le .f[*] designe toutes les faces de l'objet.
    lines = cmds.polyInfo(obj + ".f[*]", faceToVertex=True)

    # Liste vide pour pouvoir la remplir avec append.
    ngons = []
    for line in lines:
        # unpacking
        face_part, vertex_part = line.split(":") # Coupe la ligne à chaque ":" en deux morceaux
        face_index = face_part.split()[1]  # Le [1] prend le deuxième élément : "0" (le numéro de la face)
        vertex_count = len(vertex_part.split())

        if vertex_count > 4:
            ngons.append(f"{obj}.f[{face_index}]")
    return ngons


def check_ngons(obj):
    # Vérifie que l'objet ne contient aucun N-Gon
    ngons = find_ngons(obj)
    passed = len(ngons) == 0

    if passed:
        message = "Aucun N-Gon"
    else:
        message = f"{len(ngons)} N-Gon(s) trouvé(s)"

    return make_result("N-Gons", passed, message)

# ---------------- Scale ----------------

# Petite marge d'erreur : en informatique, 1.0 peut devenir 0.99999999
SCALE_TOLERANCE = 0.0001


def check_scale(obj):
    # Vérifie que le scale de l'objet est (1, 1, 1)
    # getAttr sur un attribut à 3 valeurs retourne [(x, y, z)], d'où le [0]
    scale_x, scale_y, scale_z = cmds.getAttr(obj + ".scale")[0]

    passed = True
    for value in (scale_x, scale_y, scale_z):
        if abs(value - 1.0) > SCALE_TOLERANCE:
            passed = False

    message = f"Scale ({scale_x:.2f}, {scale_y:.2f}, {scale_z:.2f})"
    if not passed:
        message += ", attendu (1, 1, 1)"

    return make_result("Scale", passed, message)

# ---------------- Nom ----------------

def check_name(obj, prefix, suffix):
    # Vérifie que le nom commence par le préfixe et finit par le suffixe
    # split("|")[-1] garde seulement le nom court (sans le chemin des parents)
    short_name = obj.split("|")[-1]

    problems = []
    if prefix and not short_name.startswith(prefix):
        problems.append(f"préfixe « {prefix} » manquant")
    if suffix and not short_name.endswith(suffix):
        problems.append(f"suffixe « {suffix} » manquant")

    passed = len(problems) == 0
    if passed:
        message = f"Nom correct ({short_name})"
    else:
        message = f"{short_name} : " + ", ".join(problems)

    return make_result("Nom", passed, message)