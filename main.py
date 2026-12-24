import sys
from decimal import Decimal, getcontext
from pathlib import Path

from PySide6.QtWidgets import QApplication

from qt_part import UtilityCalculator

# Точность вычислений Decimal (до 50 значащих цифр)
getcontext().prec = 50

# Значения по умолчанию (можно менять здесь)
norm = Decimal("0.00074")
tarif_heat = Decimal("3239.59")
tarif_hot_water = Decimal("72.07")


def load_stylesheet(filename: str = "styles.qss") -> str:
    qss_path = Path(__file__).resolve().parent / filename
    if not qss_path.exists():
        print(f"Предупреждение: файл {qss_path} не найден")
        return ""
    return qss_path.read_text(encoding="utf-8")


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