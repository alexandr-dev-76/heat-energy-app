import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from qt_part import UtilityCalculator


def load_stylesheet(filename: str = "styles.qss") -> str:
    """Читает QSS-файл рядом с main.py."""
    qss_path = Path(__file__).resolve().parent / filename
    if not qss_path.exists():
        print(f"Предупреждение: файл {qss_path} не найден")
        return ""
    return qss_path.read_text(encoding="utf-8")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(load_stylesheet("styles.qss"))

    norm = 0.00074
    heat_tarif = 3239.59
    hot_water_tarif = 72.07
    window = UtilityCalculator(default_norm=norm)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
