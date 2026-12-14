
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QComboBox, QCheckBox, QFrame
)
from PySide6.QtCore import Signal


class SettingsPage(QWidget):
    theme_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                background-color: #080e1b;
                color: #e8f1ff;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#SettingsCard {
                background-color: #101c30;
                border: 1px solid #1d3b62;
                border-radius: 12px;
            }

            QLabel#Title {
                font-size: 26px;
                font-weight: bold;
                color: white;
            }

            QLabel#Description {
                color: #8296b5;
            }

            QComboBox {
                background-color: #142642;
                color: white;
                border: 1px solid #29466f;
                border-radius: 7px;
                padding: 9px;
                min-width: 180px;
            }

            QCheckBox {
                spacing: 10px;
                color: #dceaff;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Configurações")
        title.setObjectName("Title")

        description = QLabel(
            "Personalize a aparência e o comportamento do Vortex System."
        )
        description.setObjectName("Description")

        layout.addWidget(title)
        layout.addWidget(description)

        # APARÊNCIA
        appearance = QFrame()
        appearance.setObjectName("SettingsCard")

        appearance_layout = QVBoxLayout(appearance)

        appearance_title = QLabel("Aparência")
        appearance_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        theme_label = QLabel("Tema do aplicativo")

        self.theme_combo = QComboBox()
        self.theme_combo.addItems([
            "Escuro",
            "Claro",
            "Automático"
        ])

        self.theme_combo.currentTextChanged.connect(
            self.change_theme
        )

        appearance_layout.addWidget(appearance_title)
        appearance_layout.addWidget(theme_label)
        appearance_layout.addWidget(self.theme_combo)

        layout.addWidget(appearance)

        # IDIOMA
        language = QFrame()
        language.setObjectName("SettingsCard")

        language_layout = QVBoxLayout(language)

        language_title = QLabel("Idioma")
        language_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.language_combo = QComboBox()
        self.language_combo.addItems([
            "Português",
            "English"
        ])

        language_layout.addWidget(language_title)
        language_layout.addWidget(self.language_combo)

        layout.addWidget(language)

        # NOTIFICAÇÕES
        notifications = QFrame()
        notifications.setObjectName("SettingsCard")

        notification_layout = QVBoxLayout(notifications)

        notification_title = QLabel("Notificações")
        notification_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.analysis_notifications = QCheckBox(
            "Notificações de análises"
        )

        self.update_notifications = QCheckBox(
            "Avisos de atualizações"
        )

        self.analysis_notifications.setChecked(True)
        self.update_notifications.setChecked(True)

        notification_layout.addWidget(notification_title)
        notification_layout.addWidget(
            self.analysis_notifications
        )
        notification_layout.addWidget(
            self.update_notifications
        )

        layout.addWidget(notifications)

        # SOBRE
        about = QFrame()
        about.setObjectName("SettingsCard")

        about_layout = QVBoxLayout(about)

        about_title = QLabel("Sobre o Vortex System")
        about_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        about_version = QLabel("Vortex System • Versão 1.0")
        about_version.setObjectName("Description")

        about_layout.addWidget(about_title)
        about_layout.addWidget(about_version)

        layout.addWidget(about)
        layout.addStretch()

    def change_theme(self, theme):
        self.theme_changed.emit(theme)
