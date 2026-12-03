from datetime import date, timedelta
import json
import os
import urllib.request
import urllib.parse
import urllib.error

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "streak-guardian-demo-key-change-before-production"
)

START = date(2026, 12, 5)
END = date(2027, 2, 1)

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")

print("SUPABASE_URL cargada:", bool(SUPABASE_URL))
print("SUPABASE_KEY cargada:", bool(SUPABASE_KEY))

def supabase_request(method, endpoint, payload=None):
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Faltan las variables de conexión de Supabase en Render.")

    url = f"{SUPABASE_URL}/rest/v1/{endpoint}"

    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
        "Prefer": "return=minimal"
    }

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            result = response.read()
            return json.loads(result.decode("utf-8")) if result else None

    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        print("Error de Supabase:", error.code, detail)
        raise RuntimeError(
            f"Supabase respondió con el error HTTP {error.code}."
        ) from error

    except urllib.error.URLError as error:
        print("Error de conexión:", error)
        raise RuntimeError("No se pudo conectar con Supabase.") from error


def load_days():
    rows = supabase_request(
        "GET",
        "streak_days?select=day"
    )

    return {
        row["day"]
        for row in rows
        if "day" in row
    }


def save_day(value):
    endpoint = "streak_days?on_conflict=day"

    headers_payload = {"day": value}

    # Evita duplicar una fecha ya registrada.
    url = f"{SUPABASE_URL}/rest/v1/{endpoint}"

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Faltan las variables de conexión de Supabase.")

    req = urllib.request.Request(
        url,
        data=json.dumps(headers_payload).encode("utf-8"),
        headers={
            "apikey": SUPABASE_KEY,
            "Content-Type": "application/json",
            "Prefer": "resolution=ignore-duplicates,return=minimal"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            response.read()
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        print("Error al guardar:", error.code, detail)
        raise RuntimeError(
            f"No se pudo guardar el registro (HTTP {error.code})."
        ) from error
    except urllib.error.URLError as error:
        raise RuntimeError("No se pudo conectar con Supabase.") from error


def delete_day(value):
    query = urllib.parse.urlencode({
        "day": f"eq.{value}"
    })

    supabase_request(
        "DELETE",
        f"streak_days?{query}"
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
    try:
        registered = load_days()
    except RuntimeError as error:
        registered = set()
        flash(str(error), "error")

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
            d for d in dates
            if d.year == year and d.month == month
        ]

        months.append({
            "year": year,
            "month": month,
            "name": [
                "ENERO", "FEBRERO", "MARZO", "ABRIL",
                "MAYO", "JUNIO", "JULIO", "AGOSTO",
                "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE",
                "DICIEMBRE"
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

    try:
        days = load_days()

        if value in days:
            delete_day(value)
            flash("Registro eliminado correctamente.", "success")
        else:
            save_day(value)
            flash(
                "Registro guardado correctamente. "
                "Marca solo si hubo intercambio real "
                "y TikTok reconoció la racha.",
                "success"
            )

    except RuntimeError as error:
        flash(f"Error al guardar el registro: {error}", "error")

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
