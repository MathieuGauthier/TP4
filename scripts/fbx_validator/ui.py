# FbxValidator : fenêtres PySide6

from maya import OpenMayaUI as omui
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMessageBox, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)
from shiboken6 import wrapInstance

from fbx_validator import importer


# ---------------- Outils communs ----------------

def get_maya_main_window():
    # Retourne la fenêtre principale de Maya (on s'en sert comme parent)
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


# ---------------- Fenêtre d'import ----------------

class ImportWindow(QWidget):

    def __init__(self, on_imported):
        # Parent = Maya + flag Tool : la fenêtre reste toujours devant Maya
        super().__init__(get_maya_main_window())
        self.setWindowFlags(Qt.Tool)
        self.setWindowTitle("FbxValidator - Importer un FBX")
        self.setMinimumWidth(400)

        # Fonction à appeler quand l'import a réussi (fournie par le main)
        self.on_imported = on_imported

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


# ---------------- Fenêtre de l'outil ----------------

class ToolWindow(QWidget):

    def __init__(self, on_validate):
        super().__init__(get_maya_main_window())
        self.setWindowFlags(Qt.Tool)
        self.setWindowTitle("FbxValidator")
        self.setMinimumWidth(420)

        # Fonction à appeler au clic sur Valider (fournie par le main)
        self.on_validate = on_validate

        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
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
                         
        # ---- Bouton et liste des résultats ----
        validate_button = QPushButton("Valider la sélection")
        validate_button.clicked.connect(self.validate_clicked)
        layout.addWidget(validate_button)

        self.result_list = QListWidget()
        layout.addWidget(self.result_list)

    def validate_clicked(self):
        # On lit l'état de l'interface et on le donne au main sous forme de dictionnaire
        settings = {
            "vertex": self.vertex_check.isChecked(),
            "max_vertices": self.max_vertex_spin.value(),
            "ngons": self.ngon_check.isChecked(),
            "scale": self.scale_check.isChecked(),
        }

        try:
            results = self.on_validate(settings)
        except ValueError as error:
            QMessageBox.warning(self, "Validation impossible", str(error))
            return

        self.show_results(results)

    def show_results(self, results):
        # Affiche une ligne par vérification : ✅ si réussie, ❌ sinon
        self.result_list.clear()
        for mesh, result in results:
            icon = "✅" if result["passed"] else "❌"
            self.result_list.addItem(
                f"{icon} {mesh} - {result['name']} : {result['message']}"
            )