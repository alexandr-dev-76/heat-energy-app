from decimal import Decimal, InvalidOperation

from PySide6.QtCore import QRegularExpression, Qt
from PySide6.QtGui import QColor, QFont, QRegularExpressionValidator
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QFrame, QPushButton, QGraphicsDropShadowEffect
)

from solving import qsum, qprom, norm_miss, mGVS, res_sum


def add_shadow(widget, blur=24, y_offset=4, alpha=18):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, y_offset)
    effect.setColor(QColor(15, 23, 42, alpha))
    widget.setGraphicsEffect(effect)


class UtilityCalculator(QWidget):
    def __init__(self,
                 default_norm=Decimal("0"),
                 default_tarif_heat=Decimal("0"),
                 default_tarif_gvs=Decimal("0")):
        super().__init__()
        self.setWindowTitle("Расчёт тепла и ГВС")
        self.setMinimumSize(860, 680)

        self.setup_ui()

        # Значения по умолчанию из main.py (все поля остаются редактируемыми)
        self.in_norm.setText(str(default_norm))
        self.in_tarif_heat.setText(str(default_tarif_heat))
        self.in_tarif_gvs.setText(str(default_tarif_gvs))

        self.recalculate()

    # --- Фабрики полей ---
    def make_input(self, placeholder="0"):
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        edit.setAlignment(Qt.AlignRight)
        # Разрешаем только цифры и один разделитель, любую длину дроби
        rx = QRegularExpression(r"^\d*[.,]?\d*$")
        edit.setValidator(QRegularExpressionValidator(rx, edit))
        edit.textChanged.connect(self.recalculate)
        return edit

    def make_result(self):
        lbl = QLabel("0")
        lbl.setObjectName("resultValue")
        lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl.setMinimumHeight(38)
        return lbl

    def field_label(self, text):
        lbl = QLabel(text)
        lbl.setObjectName("fieldLabel")
        return lbl

    # --- UI ---
    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 22)
        root.setSpacing(16)

        # Заголовок
        header = QHBoxLayout()
        title_box = QVBoxLayout()

        title = QLabel("Калькулятор коммунальных расчётов")
        title.setObjectName("mainTitle")
        subtitle = QLabel("Отопление и горячее водоснабжение (ГВС)")
        subtitle.setObjectName("subTitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()

        reset_btn = QPushButton("Сбросить")
        reset_btn.setObjectName("resetBtn")
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self.reset_fields)
        header.addWidget(reset_btn, alignment=Qt.AlignTop)
        root.addLayout(header)

        # Карточки: Отопление + ГВС
        cards_row = QHBoxLayout()
        cards_row.setSpacing(18)

        # --- Карточка ОТОПЛЕНИЕ ---
        heat_card = QFrame()
        heat_card.setObjectName("card")
        add_shadow(heat_card)

        heat_layout = QVBoxLayout(heat_card)
        heat_layout.setContentsMargins(20, 18, 20, 20)
        heat_layout.setSpacing(12)

        heat_title = QLabel("Отопление")
        heat_title.setObjectName("sectionTitle")
        heat_layout.addWidget(heat_title)

        grid_heat = QGridLayout()
        grid_heat.setHorizontalSpacing(12)
        grid_heat.setVerticalSpacing(10)

        self.in_days = self.make_input("кол-во дней")
        self.in_norm = self.make_input("норматив")
        self.in_q = self.make_input("Q")
        self.in_tarif_heat = self.make_input("тариф за ед.")

        grid_heat.addWidget(self.field_label("Дни (days)"), 0, 0)
        grid_heat.addWidget(self.in_days, 0, 1)
        grid_heat.addWidget(self.field_label("Норматив (norm)"), 1, 0)
        grid_heat.addWidget(self.in_norm, 1, 1)
        grid_heat.addWidget(self.field_label("Q"), 2, 0)
        grid_heat.addWidget(self.in_q, 2, 1)
        grid_heat.addWidget(self.field_label("Тариф отопления"), 3, 0)
        grid_heat.addWidget(self.in_tarif_heat, 3, 1)

        grid_heat.addWidget(self.field_label("norm_miss"), 4, 0)
        self.out_norm_miss = self.make_result()
        grid_heat.addWidget(self.out_norm_miss, 4, 1)

        grid_heat.addWidget(self.field_label("qprom"), 5, 0)
        self.out_qprom = self.make_result()
        grid_heat.addWidget(self.out_qprom, 5, 1)

        grid_heat.addWidget(self.field_label("qsum"), 6, 0)
        self.out_qsum = self.make_result()
        grid_heat.addWidget(self.out_qsum, 6, 1)

        heat_layout.addLayout(grid_heat)
        heat_layout.addStretch()

        # --- Карточка ГВС ---
        gvs_card = QFrame()
        gvs_card.setObjectName("card")
        add_shadow(gvs_card)

        gvs_layout = QVBoxLayout(gvs_card)
        gvs_layout.setContentsMargins(20, 18, 20, 20)
        gvs_layout.setSpacing(12)

        gvs_title = QLabel("Горячее водоснабжение (ГВС)")
        gvs_title.setObjectName("sectionTitle")
        gvs_layout.addWidget(gvs_title)

        grid_gvs = QGridLayout()
        grid_gvs.setHorizontalSpacing(12)
        grid_gvs.setVerticalSpacing(10)

        self.in_m1m2 = self.make_input("m1m2")
        self.in_tarif_gvs = self.make_input("тариф ГВС")

        grid_gvs.addWidget(self.field_label("Объём (m1m2)"), 0, 0)
        grid_gvs.addWidget(self.in_m1m2, 0, 1)
        grid_gvs.addWidget(self.field_label("Тариф ГВС"), 1, 0)
        grid_gvs.addWidget(self.in_tarif_gvs, 1, 1)

        grid_gvs.addWidget(self.field_label("mGVS"), 2, 0)
        self.out_mgvs = self.make_result()
        grid_gvs.addWidget(self.out_mgvs, 2, 1)

        gvs_layout.addLayout(grid_gvs)
        gvs_layout.addStretch()

        cards_row.addWidget(heat_card, 1)
        cards_row.addWidget(gvs_card, 1)
        root.addLayout(cards_row)

        # --- Итоговая карточка ---
        total_card = QFrame()
        total_card.setObjectName("totalCard")
        add_shadow(total_card, blur=28, y_offset=5, alpha=22)

        total_layout = QHBoxLayout(total_card)
        total_layout.setContentsMargins(22, 18, 22, 18)

        total_label = QLabel("Итоговая сумма (res_sum)")
        total_label.setFont(QFont("Segoe UI", 13, QFont.DemiBold))
        total_layout.addWidget(total_label)
        total_layout.addStretch()

        self.out_total = QLabel("0")
        self.out_total.setObjectName("totalValue")
        self.out_total.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.out_total.setMinimumWidth(180)
        total_layout.addWidget(self.out_total)

        root.addWidget(total_card)

    # --- Логика ---
    @staticmethod
    def parse(edit: QLineEdit) -> Decimal:
        text = edit.text().strip().replace(",", ".")
        if not text:
            return Decimal("0")
        try:
            return Decimal(text)
        except InvalidOperation:
            return Decimal("0")

    def recalculate(self):
        days = self.parse(self.in_days)
        norm = self.parse(self.in_norm)
        q_val = self.parse(self.in_q)
        tarif_heat = self.parse(self.in_tarif_heat)
        m1m2 = self.parse(self.in_m1m2)
        tarif_gvs = self.parse(self.in_tarif_gvs)

        nm = norm_miss(days, norm)
        qp = qprom(nm, q_val)
        qs = qsum(qp, tarif_heat)
        mg = mGVS(m1m2, tarif_gvs)
        total = res_sum(qs, mg)

        # :f — фиксированная запись без экспоненты и без округления
        self.out_norm_miss.setText(f"{nm:f}")
        self.out_qprom.setText(f"{qp:f}")
        self.out_qsum.setText(f"{qs:f}")
        self.out_mgvs.setText(f"{mg:f}")
        self.out_total.setText(f"{total:f}")

    def reset_fields(self):
        for edit in (self.in_days, self.in_norm, self.in_q,
                     self.in_tarif_heat, self.in_m1m2, self.in_tarif_gvs):
            edit.clear()
        self.recalculate()