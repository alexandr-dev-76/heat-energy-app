import sys
from decimal import Decimal, getcontext
from pathlib import Path

from PySide6.QtWidgets import QApplication

from qt_part import UtilityCalculator

getcontext().prec = 50

norm = Decimal("0.00074")
tarif_heat = Decimal("3239.59")
tarif_hot_water = Decimal("72.07")


def resource_path(filename: str) -> Path:
    base = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return Path(base) / filename


def load_stylesheet(filename: str = "styles.qss") -> str:
    qss_path = resource_path(filename)
    if not qss_path.exists():
        return ""
    return qss_path.read_text(encoding="utf-8-sig")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(load_stylesheet("styles.qss"))

    window = UtilityCalculator(
        default_norm=norm,
        default_tarif_heat=tarif_heat,
        default_tarif_gvs=tarif_hot_water,
    )
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
