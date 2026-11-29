from datetime import date, timedelta
from pathlib import Path
import json
import os

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "streak-guardian-demo-key-change-before-production")

START = date(2026, 12, 5)
END = date(2027, 2, 1)
DATA_FILE = Path(__file__).with_name("activity.json")


def load_days():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return set(data if isinstance(data, list) else [])
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_days(days):
    DATA_FILE.write_text(
        json.dumps(sorted(days), indent=2),
        encoding="utf-8"
    )


def period_dates():
    days = []
    current = START
    while current <= END:
        days.append(current)
        current += timedelta(days=1)
    return days


@app.route("/")
def home():
    registered = load_days()
    today = date.today()
    dates = period_dates()
    total = len(dates)
    valid_registered = {
        value for value in registered
        if START.isoformat() <= value <= END.isoformat()
    }
    count = len(valid_registered)
    progress = round((count / total) * 100, 1) if total else 0

    months = []
    for year, month in [(2026, 12), (2027, 1), (2027, 2)]:
        month_days = [
            d for d in dates if d.year == year and d.month == month
        ]
        months.append({
            "year": year,
            "month": month,
            "name": [
                "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
                "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE",
                "NOVIEMBRE", "DICIEMBRE"
            ][month - 1],
            "days": month_days,
        })

    if today < START:
        status = f"COMIENZA EN {(START - today).days} DÍAS"
    elif today <= END:
        status = f"DÍA {(today - START).days + 1} DE {total}"
    else:
        status = "PERIODO FINALIZADO"

    return render_template(
        "index.html",
        months=months,
        registered=valid_registered,
        today=today.isoformat(),
        count=count,
        total=total,
        progress=progress,
        status=status,
    )


@app.post("/toggle")
def toggle():
    value = request.form.get("day", "")
    try:
        selected = date.fromisoformat(value)
    except ValueError:
        flash("Fecha no válida.", "error")
        return redirect(url_for("home"))

    if not START <= selected <= END:
        flash("La fecha está fuera del periodo del proyecto.", "error")
        return redirect(url_for("home"))

    if selected > date.today():
        flash("No puedes confirmar una fecha futura.", "error")
        return redirect(url_for("home"))

    days = load_days()
    if value in days:
        days.remove(value)
        flash("Registro eliminado.", "success")
    else:
        days.add(value)
        flash(
            "Registro guardado. Marca solo si hubo intercambio real "
            "y TikTok reconoció la racha.",
            "success"
        )
    save_days(days)
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
