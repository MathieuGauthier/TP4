# -------------------- Fenêtres PySide6 de FbxValidator. --------------------

from maya import OpenMayaUI as omui
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QVBoxLayout, QWidget,
)
from shiboken6 import wrapInstance

from fbx_validator import importer


def get_maya_main_window():
    
    # Retourne la fenêtre principale de Maya (on s'en sert comme parent).
    
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


class ImportWindow(QWidget):

    # Fenêtre qui permet de choisir et d'importer un FBX.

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
        
        # Ouvre l'explorateur de fichiers et remplit le champ.
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir un FBX", "", "Fichiers FBX (*.fbx)"
        )
        if file_path:
            self.path_edit.setText(file_path)

    def import_clicked(self):
        
        # Importe le fichier ; les erreurs sont affichées dans un QMessageBox.
        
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