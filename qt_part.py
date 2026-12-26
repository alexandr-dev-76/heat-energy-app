from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

from PySide6.QtCore import QRegularExpression, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QRegularExpressionValidator
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QFrame, QPushButton,
    QGraphicsDropShadowEffect, QPlainTextEdit,
    QFileDialog, QMessageBox
)

from solving import qsum, qprom, norm_miss, mGVS, res_sum
from export_to_docx import export_last_calculation_docx


def add_shadow(widget, blur=24, y_offset=4, alpha=18):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, y_offset)
    effect.setColor(QColor(15, 23, 42, alpha))
    widget.setGraphicsEffect(effect)


def resource_path(filename: str) -> Path:
    base = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return Path(base) / filename


class UtilityCalculator(QWidget):
    def __init__(self,
                 default_norm=Decimal("0"),
                 default_tarif_heat=Decimal("0"),
                 default_tarif_gvs=Decimal("0")):
        super().__init__()
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setWindowTitle("Расчёт тепла и ГВС")
        self.setMinimumSize(1240, 720)

        self.calc_history = []
        self.last_calculation = None

        self.history_timer = QTimer(self)
        self.history_timer.setSingleShot(True)
        self.history_timer.setInterval(800)
        self.history_timer.timeout.connect(self._record_history)

        self.setup_ui()

        self.in_norm.setText(str(default_norm))
        self.in_tarif_heat.setText(str(default_tarif_heat))
        self.in_tarif_gvs.setText(str(default_tarif_gvs))

        self.recalculate()

    # --- Фабрики полей ---
    def make_input(self, placeholder="0"):
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        edit.setAlignment(Qt.AlignRight)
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

        export_btn = QPushButton("Экспорт в DOCX")
        export_btn.setObjectName("exportBtn")
        export_btn.setCursor(Qt.PointingHandCursor)
        export_btn.clicked.connect(self.export_docx)
        header.addWidget(export_btn, alignment=Qt.AlignTop)

        reset_btn = QPushButton("Сбросить поля")
        reset_btn.setObjectName("resetBtn")
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self.reset_fields)
        header.addWidget(reset_btn, alignment=Qt.AlignTop)

        root.addLayout(header)

        # Основная область
        content_row = QHBoxLayout()
        content_row.setSpacing(18)

        left_col = QVBoxLayout()
        left_col.setSpacing(16)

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
        left_col.addLayout(cards_row)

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

        left_col.addWidget(total_card)
        content_row.addLayout(left_col, 3)

        # --- Правая панель ---
        log_card = QFrame()
        log_card.setObjectName("card")
        add_shadow(log_card)

        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(18, 16, 18, 18)
        log_layout.setSpacing(10)

        log_title = QLabel("Прозрачность вычислений")
        log_title.setObjectName("sectionTitle")
        log_layout.addWidget(log_title)

        live_title = QLabel("Текущая подстановка")
        live_title.setObjectName("fieldLabel")
        log_layout.addWidget(live_title)

        self.live_log = QPlainTextEdit()
        self.live_log.setObjectName("calcLog")
        self.live_log.setReadOnly(True)
        self.live_log.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.live_log.setMinimumHeight(190)
        log_layout.addWidget(self.live_log, 2)

        hist_header = QHBoxLayout()
        hist_title = QLabel("История расчётов (строковый журнал)")
        hist_title.setObjectName("fieldLabel")
        hist_header.addWidget(hist_title)
        hist_header.addStretch()

        clear_hist_btn = QPushButton("Очистить")
        clear_hist_btn.setObjectName("smallBtn")
        clear_hist_btn.setCursor(Qt.PointingHandCursor)
        clear_hist_btn.clicked.connect(self.clear_history)
        hist_header.addWidget(clear_hist_btn)
        log_layout.addLayout(hist_header)

        self.history_log = QPlainTextEdit()
        self.history_log.setObjectName("calcLog")
        self.history_log.setReadOnly(True)
        self.history_log.setLineWrapMode(QPlainTextEdit.NoWrap)
        log_layout.addWidget(self.history_log, 3)

        content_row.addWidget(log_card, 2)
        root.addLayout(content_row, 1)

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

    @staticmethod
    def fmt(val: Decimal) -> str:
        return f"{val:f}"

    @staticmethod
    def _render_steps_text(steps: list[dict]) -> str:
        lines = []
        for st in steps:
            lines.append(st["title"])
            lines.append(f"   Формула:     {st['formula']}")
            lines.append(f"   Подстановка: {st['substitution']}")
            lines.append(f"   Результат:   {st['result']}")
            lines.append("")
        return "\n".join(lines).strip()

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

        self.out_norm_miss.setText(self.fmt(nm))
        self.out_qprom.setText(self.fmt(qp))
        self.out_qsum.setText(self.fmt(qs))
        self.out_mgvs.setText(self.fmt(mg))
        self.out_total.setText(self.fmt(total))

        steps = [
            {
                "title": "Шаг 1. norm_miss — тепло по нормативу",
                "formula": "norm_miss = days * norm * 24",
                "substitution": f"{self.fmt(days)} * {self.fmt(norm)} * 24",
                "result": self.fmt(nm),
            },
            {
                "title": "Шаг 2. qprom — промежуточная величина",
                "formula": "qprom = norm_miss + Q",
                "substitution": f"{self.fmt(nm)} + {self.fmt(q_val)}",
                "result": self.fmt(qp),
            },
            {
                "title": "Шаг 3. qsum — стоимость отопления",
                "formula": "qsum = qprom * tarif_heat",
                "substitution": f"{self.fmt(qp)} * {self.fmt(tarif_heat)}",
                "result": self.fmt(qs),
            },
            {
                "title": "Шаг 4. mGVS — стоимость ГВС",
                "formula": "mGVS = m1m2 * 1.0227 * tarif_hot_water",
                "substitution": f"{self.fmt(m1m2)} * 1.0227 * {self.fmt(tarif_gvs)}",
                "result": self.fmt(mg),
            },
            {
                "title": "Шаг 5. res_sum — итоговая сумма",
                "formula": "res_sum = qsum + mGVS",
                "substitution": f"{self.fmt(qs)} + {self.fmt(mg)}",
                "result": self.fmt(total),
            },
        ]

        self.last_calculation = {
            "timestamp": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "inputs": [
                ("Дни (days)", self.fmt(days)),
                ("Норматив (norm)", self.fmt(norm)),
                ("Q", self.fmt(q_val)),
                ("Тариф отопления", self.fmt(tarif_heat)),
                ("Объём (m1m2)", self.fmt(m1m2)),
                ("Тариф ГВС", self.fmt(tarif_gvs)),
            ],
            "results": [
                ("norm_miss", self.fmt(nm)),
                ("qprom", self.fmt(qp)),
                ("qsum", self.fmt(qs)),
                ("mGVS", self.fmt(mg)),
                ("res_sum (Итого)", self.fmt(total)),
            ],
            "steps": steps,
        }

        self.live_log.setPlainText(self._render_steps_text(steps))

        if any(x != 0 for x in (days, norm, q_val, tarif_heat, m1m2, tarif_gvs)):
            self.history_timer.start()
        else:
            self.history_timer.stop()

    def export_docx(self):
        if not self.last_calculation:
            QMessageBox.warning(self, "Экспорт", "Нет данных для экспорта.")
            return

        default_name = f"Расчет_ГВС_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.docx"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить расчёт в DOCX",
            default_name,
            "Документ Word (*.docx)"
        )
        if not file_path:
            return

        try:
            saved_path = export_last_calculation_docx(file_path, self.last_calculation)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка экспорта", f"Не удалось сохранить DOCX:\n{e}")
            return

        QMessageBox.information(
            self,
            "Экспорт выполнен",
            f"Последний расчёт сохранён:\n{saved_path}"
        )

    def _record_history(self):
        snapshot = self.live_log.toPlainText().strip()
        if not snapshot:
            return

        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"=== {stamp} ===\n{snapshot}"

        if self.calc_history and self.calc_history[-1].endswith(snapshot):
            return

        self.calc_history.append(entry)
        self.history_log.appendPlainText(entry + "\n")
        self.history_log.verticalScrollBar().setValue(
            self.history_log.verticalScrollBar().maximum()
        )

        try:
            log_file = resource_path("calc_history.txt")
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(entry + "\n\n")
        except OSError:
            pass

    def clear_history(self):
        self.calc_history.clear()
        self.history_log.clear()

    def reset_fields(self):
        self.history_timer.stop()
        for edit in (self.in_days, self.in_norm, self.in_q,
                     self.in_tarif_heat, self.in_m1m2, self.in_tarif_gvs):
            edit.clear()
        self.recalculate()