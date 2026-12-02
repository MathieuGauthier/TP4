# FbxValidator : fenêtres PySide6

from maya import OpenMayaUI as omui
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QMessageBox, QPushButton, QSpinBox, QVBoxLayout,
    QWidget,
)
from shiboken6 import wrapInstance


# ---------------- Outils communs ----------------

def get_maya_main_window():
    # Retourne la fenêtre principale de Maya (on s'en sert comme parent)
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


# ---------------- Fenêtre d'import ----------------

class ImportWindow(QWidget):

    def __init__(self, on_imported, on_skipped):
        # Parent = Maya + flag Tool : la fenêtre reste toujours devant Maya
        super().__init__(get_maya_main_window())
        self.setWindowFlags(Qt.Tool)
        self.setWindowTitle("FbxValidator - Importer un FBX")
        self.setMinimumWidth(400)

        # Fonction à appeler quand l'import a réussi (fournie par le main) ou que l'artiste ne veux pas importer.
        self.on_imported = on_imported
        self.on_skipped = on_skipped

        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Choisis le FBX à importer :"))

        row = QHBoxLayout()
        layout.addLayout(row)

        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Chemin du fichier .fbx")
        row.addWidget(self.path_edit)

        browse_button = QPushButton("Parcourir...")
        browse_button.clicked.connect(self.browse)
        row.addWidget(browse_button)

        import_button = QPushButton("Importer")
        import_button.clicked.connect(self.import_clicked)
        layout.addWidget(import_button)

        skip_button = QPushButton("Passer l'import (utiliser la sélection de Maya)")
        skip_button.clicked.connect(self.skip_clicked)
        layout.addWidget(skip_button)


    def browse(self):
        # Ouvre l'explorateur de fichiers et remplit le champ
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir un FBX", "", "Fichiers FBX (*.fbx)"
        )
        if file_path:
            self.path_edit.setText(file_path)

    def import_clicked(self):
        # Importe le fichier ; les erreurs sont affichées dans un QMessageBox
        file_path = self.path_edit.text().strip()

        try:
            nodes = importer.import_fbx(file_path)
        except ValueError as error:
            QMessageBox.warning(self, "Fichier invalide", str(error))
            return
        except RuntimeError as error:
            QMessageBox.critical(self, "Erreur d'import", f"L'import a échoué :\n{error}")
            return

        if not nodes:
            QMessageBox.warning(self, "Import vide", "Aucun objet n'a été importé.")
            return

        self.on_imported(nodes)

    def skip_clicked(self):
        # L'artiste utilise un objet déjà dans Maya : on passe directement à l'outil
        self.on_skipped()


# ---------------- Fenêtre de l'outil ----------------

class ToolWindow(QWidget):

    def __init__(self, on_validate, on_apply, on_freeze_scale):
        super().__init__(get_maya_main_window())
        self.setWindowFlags(Qt.Tool)
        self.setWindowTitle("FbxValidator")
        self.setMinimumWidth(420)

        # Fonctions à appeler (fournies par le main)
        self.on_validate = on_validate
        self.on_apply = on_apply
        self.on_freeze_scale = on_freeze_scale

        # Couleur choisie pour l'Outliner (orange par défaut)
        self.color = QColor(255, 140, 0)

        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)

        # ---- Vérifications ----
        layout.addSpacing(15)
        layout.addWidget(QLabel("Vérifications à faire :"))

        # ---- Nombre de vertex : case à cocher + champ numérique pour la limite ----
        vertex_row = QHBoxLayout()
        layout.addLayout(vertex_row)

        self.vertex_check = QCheckBox("Nombre de vertex maximum")
        self.vertex_check.setChecked(True)
        vertex_row.addWidget(self.vertex_check)

        self.max_vertex_spin = QSpinBox()
        self.max_vertex_spin.setRange(1, 10000000)
        self.max_vertex_spin.setValue(10000)
        vertex_row.addWidget(self.max_vertex_spin)

        # ---- N-Gons : seulement une case à cocher ----
        self.ngon_check = QCheckBox("Aucun N-Gon")
        self.ngon_check.setChecked(True)
        layout.addWidget(self.ngon_check)

        # ---- Scale : seulement une case à cocher ----
        self.scale_check = QCheckBox("Scale à (1, 1, 1)")
        self.scale_check.setChecked(True)
        layout.addWidget(self.scale_check)

        self.name_check = QCheckBox("Nom avec le préfixe / suffixe ci-dessous")
        self.name_check.setChecked(True)
        layout.addWidget(self.name_check)

        # ---- Nommage ----
        layout.addSpacing(15)
        layout.addWidget(QLabel("Nommage :"))

        form = QFormLayout()
        layout.addLayout(form)

        self.new_name_edit = QLineEdit()
        self.new_name_edit.setPlaceholderText("Vide = garder le nom actuel")
        form.addRow("Nouveau nom", self.new_name_edit)

        self.prefix_edit = QLineEdit()
        self.prefix_edit.setPlaceholderText("Ex. : SM_")
        form.addRow("Préfixe", self.prefix_edit)

        self.suffix_edit = QLineEdit()
        self.suffix_edit.setPlaceholderText("Ex. : _geo")
        form.addRow("Suffixe", self.suffix_edit)

        self.number_check = QCheckBox("Numéroter si plusieurs objets (_01, _02...)")
        self.number_check.setChecked(True)
        layout.addWidget(self.number_check)

        # ---- Couleur de l'Outliner ----
        color_row = QHBoxLayout()
        layout.addLayout(color_row)

        self.color_check = QCheckBox("Colorer dans l'Outliner")
        color_row.addWidget(self.color_check)

        self.color_button = QPushButton("Couleur")
        self.color_button.clicked.connect(self.choose_color)
        color_row.addWidget(self.color_button)
        self.update_color_button()

        # ---- Boutons et résultats ----
        # ---- Résultats, puis Valider toujours en dernier ----

        layout.addSpacing(15)
        apply_button = QPushButton("Appliquer le nommage")
        apply_button.clicked.connect(self.apply_clicked)
        layout.addWidget(apply_button)

        freeze_button = QPushButton("Geler le scale")
        freeze_button.clicked.connect(self.freeze_scale_clicked)
        layout.addWidget(freeze_button)

        validate_button = QPushButton("Valider la sélection")
        validate_button.clicked.connect(self.validate_clicked)
        layout.addWidget(validate_button)

        layout.addSpacing(15)
        self.result_list = QListWidget()
        layout.addWidget(self.result_list)




    # ---------------- Lecture de l'interface ----------------

    def get_settings(self):
        # Lit tout ce qu'il y a dans l'interface et le met dans un dictionnaire
        return {
            "vertex": self.vertex_check.isChecked(),
            "max_vertices": self.max_vertex_spin.value(),
            "ngons": self.ngon_check.isChecked(),
            "scale": self.scale_check.isChecked(),
            "name": self.name_check.isChecked(),
            "new_name": self.new_name_edit.text().strip(),
            "prefix": self.prefix_edit.text().strip(),
            "suffix": self.suffix_edit.text().strip(),
            "numbering": self.number_check.isChecked(),
            "use_color": self.color_check.isChecked(),
            # redF(), greenF() et blueF() donnent des valeurs entre 0 et 1
            "color": (self.color.redF(), self.color.greenF(), self.color.blueF()),
        }

    # ---------------- Couleur ----------------

    def choose_color(self):
        # Ouvre la fenêtre de choix de couleur de Qt
        color = QColorDialog.getColor(self.color, self, "Choisir la couleur")
        # isValid() est False si l'artiste ferme la fenêtre sans choisir
        if color.isValid():
            self.color = color
            self.update_color_button()

    def update_color_button(self):
        # Le bouton prend la couleur choisie (name() donne par ex. "#ff8c00")
        self.color_button.setStyleSheet(f"background-color: {self.color.name()};")

    # ---------------- Actions des boutons ----------------

    def validate_clicked(self):
        try:
            results = self.on_validate(self.get_settings())
        except ValueError as error:
            QMessageBox.warning(self, "Validation impossible", str(error))
            return

        self.show_results(results)

    def apply_clicked(self):
        try:
            new_names = self.on_apply(self.get_settings())
        except ValueError as error:
            QMessageBox.warning(self, "Nommage impossible", str(error))
            return

        self.result_list.clear()
        self.result_list.addItem(
            f"✏️ {len(new_names)} objet(s) mis à jour : {', '.join(new_names)}"
        )

    def freeze_scale_clicked(self):
        try:
            count = self.on_freeze_scale()
        except ValueError as error:
            QMessageBox.warning(self, "Correction impossible", str(error))
            return

        self.result_list.clear()
        self.result_list.addItem(f"🔧 Scale gelé sur {count} objet(s)")

        

    def show_results(self, results):
        # Affiche une ligne par vérification : ✅ si réussie, ❌ sinon
        self.result_list.clear()
        for mesh, result in results:
            icon = "✅" if result["passed"] else "❌"
            self.result_list.addItem(
                f"{icon} {mesh} - {result['name']} : {result['message']}"
            )