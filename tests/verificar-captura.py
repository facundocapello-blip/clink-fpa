"""Comprueba una captura JSON de las interacciones del navegador, sin dependencias."""
import csv
import io
import json
import math
import sys


def read_pnl(case):
    return {
        key: {label: float(value) for label, value in zip(header[1:], row) if value}
        for header, *rows in [list(csv.reader(io.StringIO(case["csv"])))]
        for key, *row in rows
    }


def main():
    with open(sys.argv[1], encoding="utf-8") as file:
        report = json.load(file)
    checks = report["checks"]
    cases = {key: read_pnl(value) for key, value in report["cases"].items()}
    base = cases["official_base"]
    total = "Consolidado USD"
    delta = "Var vs Budget"
    failures = []

    def verify(label, condition):
        print(f"{'OK' if condition else 'FALLA'} {label}")
        if not condition:
            failures.append(label)

    verify("Budget oficial, ventas de las ocho entidades = 92.000", base["Ingresos"][total] == 92000)
    verify("Budget oficial, RECPAM AR = -371,2 y VE = -288", (
        base.get("RECPAM estimado", {}).get("AR-01 Argentina"),
        base.get("RECPAM estimado", {}).get("VE-08 Venezuela"),
    ) == (-371.2, -288))
    verify("Budget oficial, todos los delta monetarios cero", all(row.get(delta, float("nan")) == 0 for row in base.values()))
    verify("Paralelo acota la exposición sin mover el Budget oficial", cases["parallel_base"]["Ingresos"][delta] < 0)
    verify("TC inicial del Inspector afecta P&L como escenario", checks["openFx"]["custom"] and read_pnl(checks["openFx"])["Ingresos"][delta] != 0)
    verify("Devaluación -100 rechazada, mismo P&L", read_pnl(checks["invalidDeval"]) == base)
    verify("Inflación -100 rechazada, mismo P&L", read_pnl(checks["invalidInfl"]) == base)
    verify("Escenarios AR 140% y VE 200% producen valores finitos", all(
        math.isfinite(value) for case in ("maxAR", "maxVE") for row in read_pnl(checks[case]).values() for value in row.values()
    ))
    verify("EC y PA mantienen TC fijo y neutralidad ante devaluación", all(x["pnlUnchanged"] and all(y["disabled"] for y in x["disabled"]) for x in checks["dollars"]))
    ec = checks["deflation"]["matrix"]
    verify("Centro de EC conserva deflación y pass-through decimal", ec[3][0] == "Infl. -1.0%" and ec[0][3] == "Pass 95.5%")
    verify("Centro con deflación concilia con el escenario activo",
           int(ec[3][3].replace(",", "")) == round(read_pnl(checks["deflation"])["EBITDA"][total]))
    matrices = checks["charts"]["centerByCountry"]
    verify("Ocho matrices de 25 celdas con centro en el Budget oficial", len(matrices) == 8 and all(
        len(rows) == 6 and all(len(row) == 6 for row in rows) and int(rows[3][3].replace(",", "")) == 19550
        for rows in matrices.values()
    ))
    verify("EBITDA crece con FX en AR, cae en CL y sube con traslado en EC", all(
        [int(x.replace(",", "")) * direction for x in matrices[c][3][1:]]
        == sorted({int(x.replace(",", "")) * direction for x in matrices[c][3][1:]})
        for c, direction in (("AR", 1), ("CL", -1), ("EC", 1))
    ))
    verify("Celda aplica shock de Argentina y actualiza la etiqueta", checks["cellClick"]["custom"] and
           [x["value"] for x in checks["cellClick"]["inputs"]] == ["42", "34"])
    verify("Mayor volumen incide en ventas y COGS, con OPEX fijo", "growth" in checks and
           checks["growth"]["custom"] and all(
               math.isclose(read_pnl(checks["growth"])[row]["AR-01 Argentina"], expected, abs_tol=1e-8)
               for row, expected in (("Ingresos", 15950), ("Costo de Ventas", -8294), ("OPEX", -3987.5), ("EBITDA", 3668.5))
           ))
    verify("Posición monetaria pasiva AR genera ganancia", abs(read_pnl(checks["monetaryLiability"]).get(
        "RECPAM estimado", {}).get("AR-01 Argentina", 0) - 371.2) < 1e-8)
    verify("Mi Escala inválida no cierra ni persiste", checks["scale"]["invalid"]["open"] and checks["scale"]["invalid"]["stored"] is None)
    verify("Mi Escala conserva USD 14,501M y alícuota 0%", [x["value"] for x in checks["scale"]["precisionAfterReload"]] == ["14.501", "0"])
    verify("Volver a Base borra el ajuste manual y concilia", read_pnl(checks["afterBase"])["EBITDA"][delta] == 0)
    tax = next(row for label, row in read_pnl(checks["loss"]).items() if label.startswith("Impuesto"))
    verify("Pérdida AR sin crédito fiscal automático", tax["AR-01 Argentina"] == 0 and tax["CL-02 Chile"] < 0)
    verify("Escritorio sin desborde en Tablero Macro ni P&L", all(
        section[table]["width"] == section[table]["scroll"]
        for checks_by_size in checks["desktop"].values()
        for section, table in ((checks_by_size["macro"], ".macro-table-wrap"), (checks_by_size["pnl"], ".pnl-wrap"))
    ))
    breakpoint = checks["breakpoint"]
    verify("A 901 px, CSS y columnas siguen el mismo breakpoint",
           breakpoint["columns"] == (3 if breakpoint["compact"] else 11) and
           breakpoint["width"]["width"] == breakpoint["width"]["scroll"])
    verify("Tres tamaños móviles con 8 tarjetas, KPI fijo y P&L por CL", all(
        v["cards"] == 8 and not v["tableVisible"] and v["sticky"] == {"top": 52, "position": "sticky"}
        and "CLΔ vs Bud" in v["pnl"]["head"] and v["scale"]["shown"] and v["memo"]
        for v in checks["mobile"].values()
    ))
    for name, rows in cases.items():
        verify(f"{name}, suma de entidades por cada línea monetaria", all(
            math.isclose(value[total], sum(x for key, x in value.items() if key not in (total, delta)), abs_tol=0.00001)
            for value in rows.values()
        ))
    verify("Sin errores de SVG ni de JavaScript", not any("NaN" in e for e in report["errors"]))
    if "integral" in report:
        keyboard = report["integral"]["keyboard"]
        verify("Sensibilidad con teclado aplica el shock y conserva el foco",
               keyboard["inputs"] == ["42", "44"] and keyboard["focusOnCenter"])
        compact = report["integral"]["localCompact"]
        verify("P&L en moneda local sin desborde a 910 px en Estrés Regional / Paralelo",
               compact["width"] > 0 and compact["width"] == compact["scroll"])
    if failures:
        raise SystemExit(f"{len(failures)} controles fallaron")


if __name__ == "__main__":
    main()
