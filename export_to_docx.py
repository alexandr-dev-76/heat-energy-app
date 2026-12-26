from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor


def _set_run_font(run, name="Calibri", size=None, bold=None, color=None):
    run.font.name = name
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def export_last_calculation_docx(file_path: str, calc_data: dict) -> Path:
    """
    Экспортирует последний расчёт (все шаги + итог) в .docx.
    calc_data — структура из UtilityCalculator.last_calculation:
        {
            "timestamp": "...",
            "inputs": [(name, value_str), ...],
            "results": [(name, value_str), ...],
            "steps": [
                {
                    "title": "...",
                    "formula": "...",
                    "substitution": "...",
                    "result": "...",
                }, ...
            ]
        }
    """
    doc = Document()

    # Базовый шрифт документа
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # Заголовок
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_p.add_run("Расчёт коммунальных платежей\n(Отопление и ГВС)")
    _set_run_font(title_run, name="Calibri", size=16, bold=True, color=(31, 41, 55))

    # Дата/время
    ts_p = doc.add_paragraph()
    ts_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ts = calc_data.get("timestamp") or datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    ts_run = ts_p.add_run(f"Дата и время расчёта: {ts}")
    _set_run_font(ts_run, name="Calibri", size=10, color=(107, 114, 128))

    doc.add_paragraph()

    # 1. Исходные данные
    h1 = doc.add_paragraph()
    h1_run = h1.add_run("1. Исходные данные")
    _set_run_font(h1_run, name="Calibri", size=13, bold=True, color=(13, 110, 253))

    inputs = calc_data.get("inputs", [])
    if inputs:
        table = doc.add_table(rows=len(inputs) + 1, cols=2)
        table.style = "Table Grid"

        hdr = table.rows[0].cells
        hdr[0].text = "Параметр"
        hdr[1].text = "Значение"
        for cell in hdr:
            for p in cell.paragraphs:
                for r in p.runs:
                    _set_run_font(r, bold=True, size=10)

        for i, (name, val) in enumerate(inputs, start=1):
            row = table.rows[i].cells
            row[0].text = str(name)
            row[1].text = str(val)
            for cell in row:
                for p in cell.paragraphs:
                    for r in p.runs:
                        _set_run_font(r, size=10)

    doc.add_paragraph()

    # 2. Пошаговые вычисления
    h2 = doc.add_paragraph()
    h2_run = h2.add_run("2. Пошаговые вычисления")
    _set_run_font(h2_run, name="Calibri", size=13, bold=True, color=(13, 110, 253))

    steps = calc_data.get("steps", [])
    for step in steps:
        p_title = doc.add_paragraph()
        r_title = p_title.add_run(step.get("title", ""))
        _set_run_font(r_title, name="Calibri", size=11, bold=True, color=(31, 41, 55))

        p_form = doc.add_paragraph()
        p_form.paragraph_format.left_indent = Pt(18)
        r1 = p_form.add_run("Формула: ")
        _set_run_font(r1, bold=True, size=10)
        r2 = p_form.add_run(step.get("formula", ""))
        _set_run_font(r2, name="Consolas", size=10)

        p_sub = doc.add_paragraph()
        p_sub.paragraph_format.left_indent = Pt(18)
        r1 = p_sub.add_run("Подстановка: ")
        _set_run_font(r1, bold=True, size=10)
        r2 = p_sub.add_run(step.get("substitution", ""))
        _set_run_font(r2, name="Consolas", size=10)

        p_res = doc.add_paragraph()
        p_res.paragraph_format.left_indent = Pt(18)
        r1 = p_res.add_run("Результат: ")
        _set_run_font(r1, bold=True, size=10)
        r2 = p_res.add_run(step.get("result", ""))
        _set_run_font(r2, name="Consolas", size=10, bold=True, color=(15, 81, 50))

        doc.add_paragraph()

    # 3. Итог
    h3 = doc.add_paragraph()
    h3_run = h3.add_run("3. Итог")
    _set_run_font(h3_run, name="Calibri", size=13, bold=True, color=(13, 110, 253))

    results = calc_data.get("results", [])
    total_val = ""
    for name, val in results:
        if "res_sum" in name or "Итого" in name:
            total_val = val
            break

    total_p = doc.add_paragraph()
    r_lbl = total_p.add_run("Итоговая сумма (res_sum): ")
    _set_run_font(r_lbl, size=12, bold=True)
    r_val = total_p.add_run(total_val or "0")
    _set_run_font(r_val, size=13, bold=True, color=(13, 110, 253))

    # Остальные результаты (кратко)
    if results:
        doc.add_paragraph()
        for name, val in results:
            if name == "res_sum (Итого)":
                continue
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(18)
            r1 = p.add_run(f"{name}: ")
            _set_run_font(r1, size=10)
            r2 = p.add_run(str(val))
            _set_run_font(r2, name="Consolas", size=10)

    # Подпись
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f_run = footer.add_run("Документ сформирован приложением «Расчёт тепла и ГВС»")
    _set_run_font(f_run, size=9, color=(107, 114, 128))

    out_path = Path(file_path)
    if out_path.suffix.lower() != ".docx":
        out_path = out_path.with_suffix(".docx")
    doc.save(out_path)
    return out_path