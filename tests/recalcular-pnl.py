"""Recalcula en Decimal cada P&L, usando los supuestos demo introducidos como datos."""
import csv
import io
import json
import sys
from decimal import Decimal as D

COUNTRIES = ("AR", "CL", "PE", "EC", "PA", "CO", "MX", "VE")
# Ventas, margen, OPEX, TC inicial, alícuota, D&A, interés neto, perfil.
SCALES = (
    ("14500 48 27.5 1120 35 4 -2.2", "X"),
    ("13000 46 24.5 960 27 3.6 -.9", "D"),
    ("11500 45.5 24 3.74 29.5 3.5 -.6", "D"),
    ("7500 44 24 1 25 3.4 -.8", "D"),
    ("6500 50 23 1 25 3 -.5", "X"),
    ("12000 44.5 25 4180 35 3.8 -1.2", "D"),
    ("21000 47 24.5 19.80 30 3.8 -1", "X"),
    ("6000 43 26.5 52 34 4.5 -3", "I"),
)
LOCAL = {"X": (".15", ".75", ".85"), "D": (".90", ".80", ".90"), "I": (".85", ".20", ".80")}
# Inflación, devaluación, brecha, traslado, salarios, posición monetaria.
MACRO = {
    "base": (
        "32 24 8 80 0 8", "3.8 3 0 85 0 0", "2.5 1.5 0 85 0 0", "2.2 0 0 85 0 0",
        "1.8 0 0 85 0 0", "5.2 4.5 0 80 0 0", "4.2 3.5 0 85 0 0", "48 42 15 75 0 10",
    ),
    "hiper_lag": (
        "48 16 18 70 3.5 8", "3.9 3.2 0 85 0 0", "2.6 1.5 0 85 0 0", "2.4 0 0 85 0 0",
        "1.9 0 0 85 0 0", "5.4 5 0 80 .5 0", "4.3 3.8 0 85 0 0", "72 35 32 65 4 10",
    ),
    "fx_shock": (
        "35 28 12 80 .5 8", "5.2 14 0 75 1 0", "3.4 7.5 0 80 .5 0", "2.8 0 0 80 .5 0",
        "2.2 0 0 85 0 0", "7.8 18 0 70 1.5 0", "6 16 0 75 1 0", "55 50 20 75 1 10",
    ),
    "stress": (
        "62 22 28 65 4.5 8", "6 15 0 70 1.5 0", "4 8 0 75 1 0", "4.2 0 0 75 1.5 0",
        "3.2 0 0 80 1 0", "8.5 20 0 68 2 0", "6.8 18 0 72 1.5 0", "95 55 45 60 5 10",
    ),
}
ROWS = (
    "Ingresos", "Costo de Ventas", "Margen Bruto", "OPEX", "Adj. Manual",
    "EBITDA", "D&A", "EBIT", "Resultado Financiero / RECPAM", "Resultado financiero base",
    "RECPAM estimado", "EBT", "Impuesto a las Ganancias estimado", "Resultado Neto",
)


def rates(c, opening, deval, gap, mode):
    if c in ("EC", "PA"):
        return D(1)
    if c in ("AR", "VE"):
        closing = opening * (1 + deval)
        return closing * (1 + gap) if mode == "parallel" else closing
    return (opening + opening * (1 + deval)) / 2


def entity(idx, scenario, mode, legacy, shocks=None):
    country = COUNTRIES[idx]
    values, profile = SCALES[idx]
    sales, margin, op_ratio, opening, tax, da_ratio, fin_ratio = map(D, values.split())
    inputs = dict(zip(("infl", "deval", "gap", "pass", "sal", "monPos"), map(D, MACRO[scenario][idx].split())))
    inputs.update(shocks or {})
    inflation, deval, gap, pt, wage, exposure = (inputs[key] / 100 for key in ("infl", "deval", "gap", "pass", "sal", "monPos"))
    i0, d0, g0, p0, _, _ = (D(x) / 100 for x in MACRO["base"][idx].split())
    sales_loc, cost_loc, op_loc = map(D, LOCAL[profile])
    costs = sales * (1 - margin / 100)
    expense = sales * op_ratio / 100
    hyper = country in ("AR", "VE")
    fin = sales * fin_ratio / 100

    if legacy:
        use_gap = hyper and mode == "parallel"
        usd_index = (1 + inflation) / ((1 + deval) * (1 + gap if use_gap else 1))
        usd_base = (1 + i0) / ((1 + d0) * (1 + g0 if use_gap else 1))
        drift = usd_index / usd_base - 1
        local_price = max(D(".2"), 1 + drift * pt + (pt - p0) * max(D(".02"), abs(usd_index - 1)) * D(".35"))
        local_cogs = max(D(".2"), 1 + drift + wage / 2)
        local_opex = max(D(".2"), 1 + drift + wage * D(".7"))
        dep = sales * da_ratio / 100 * (1 + drift / 2 if hyper else 1)
        recpam = -sales * exposure * inflation / 4 if hyper else D(0)
        fin -= sales * (deval - d0) * D(".015")
        rev = sales * (1 - sales_loc) + sales * sales_loc * local_price
        cogs = costs * (1 - cost_loc) + costs * cost_loc * local_cogs
        opex = expense * (1 - op_loc) + expense * op_loc * local_opex
    else:
        fixed_rate = rates(country, opening, d0, g0, "official")
        scenario_rate = rates(country, opening, deval, gap, mode)
        cost_index = (1 + inflation) / (1 + i0)
        # Primero recuperar importes locales de Budget y luego cotizar cada exposición.
        local_sales = sales * sales_loc * fixed_rate * (1 + inflation * pt) / (1 + i0 * p0)
        local_cogs = costs * cost_loc * fixed_rate * cost_index * (1 + wage / 2)
        local_opex = expense * op_loc * fixed_rate * cost_index * (1 + wage * D(".7"))
        dep = (sales * da_ratio / 100 * fixed_rate / scenario_rate) * (cost_index if hyper else 1)
        recpam = -(sales * fixed_rate * exposure) * inflation / scenario_rate if hyper else D(0)
        rev = sales * (1 - sales_loc) + local_sales / scenario_rate
        cogs = costs * (1 - cost_loc) + local_cogs / scenario_rate
        opex = expense * (1 - op_loc) + local_opex / scenario_rate

    gross = rev - cogs
    ebitda = gross - opex
    ebit = ebitda - dep
    ebt = ebit + fin + recpam
    income_tax = -max(ebt, 0) * tax / 100
    return dict(zip(ROWS, (rev, -cogs, gross, -opex, D(0), ebitda, -dep, ebit, fin + recpam,
                           fin, recpam, ebt, income_tax, ebt + income_tax)))


# Límites de política del Inspector y escalones de la matriz.
INFLATION = ((5, 140), (0, 15), (0, 12), (-1, 12), (-1, 10), (1, 18), (1, 15), (10, 200))
DEVALUATION = ((0, 140), (-15, 30), (-10, 20), (0, 0), (0, 0), (-15, 35), (-15, 35), (0, 200))
COUNTRY_SCOPES = {
    "hiperinflacion": ("AR", "VE"),
    "flotantes": ("CL", "PE", "CO", "MX"),
    "dolarizados": ("EC", "PA"),
    "entidad": ("VE",),
}


def displayed_amount(text):
    return D(text.strip().replace(",", "").replace("(", "-").replace(")", ""))


def axis(center, step, bounds):
    min_value, max_value = map(D, bounds)
    return [min(max_value, max(min_value, center + step * offset)) for offset in (-2, -1, 0, 1, 2)]


def compare_integral(capture, budget):
    matrices, scopes, local_pnl = (capture["integral"][key] for key in ("matrices", "scopes", "localCurrency"))
    combinations = {f"{mode}_{scenario}" for mode in ("official", "parallel") for scenario in MACRO}
    assert matrices.keys() == local_pnl.keys() == combinations
    assert set(scopes) == {
        f"{scope}:{mode}:{scenario}"
        for scope in COUNTRY_SCOPES for mode in ("official", "parallel") for scenario in MACRO
    }
    totals = {"celdas": 0, "encabezados": 0, "moneda y Δ": 0, "importes filtrados": 0}

    def close(actual, expected, tolerance, context, category):
        assert abs(actual - expected) <= tolerance, (context, actual, expected, tolerance)
        totals[category] += 1

    for case, observations in matrices.items():
        mode, scenario = case.split("_", 1)
        active_values = [entity(i, scenario, mode, False) for i in range(len(COUNTRIES))]
        active_ebitda = sum(pnl["EBITDA"] for pnl in active_values)
        assert tuple(observations) == COUNTRIES
        for idx, country in enumerate(COUNTRIES):
            hyp = country in ("AR", "VE")
            usd = country in ("EC", "PA")
            i0, d0, gap, p0, _, _ = map(D, MACRO[scenario][idx].split())
            opening = D(SCALES[idx][0].split()[3])
            inflation_axis = axis(i0, 10 if hyp else 1 if usd else 2, INFLATION[idx])
            col_axis = axis(p0, 10, (30, 105)) if usd else axis(
                d0, 10 if hyp else 2 if country == "PE" else 4, DEVALUATION[idx]
            )
            cells = observations[country]["cells"]
            headers = observations[country]["headers"]
            assert len(cells) == 25 and len(headers) == 5
            for header, c_value in zip(headers, col_axis):
                key = (case, country, header)
                if usd:
                    assert header.startswith("Pass ")
                    close(D(header[5:-1]), c_value, 0, key, "encabezados")
                else:
                    formatted_rate, percentage = header.split(" (")
                    assert D(percentage[:-2]) == c_value, key
                    decimals = D(".5") if country in ("AR", "CL", "CO") else D(".005")
                    expected = rates(country, opening, c_value / 100, gap / 100, mode)
                    close(displayed_amount(formatted_rate), expected, decimals + D("1e-10"), key, "encabezados")
            fixed_ebitda = active_ebitda - active_values[idx]["EBITDA"]
            field = "pass" if usd else "deval"
            for cell, (i_value, c_value) in zip(cells, ((i, c) for i in inflation_axis for c in col_axis)):
                observed_i, observed_c, observed_ebitda = cell
                context = (case, country, i_value, c_value)
                assert (D(observed_i), D(observed_c)) == (i_value, c_value), context
                impacted = entity(idx, scenario, mode, False, {"infl": i_value, field: c_value})
                close(displayed_amount(observed_ebitda), fixed_ebitda + impacted["EBITDA"],
                      D(".50000001"), context, "celdas")
            close(displayed_amount(cells[12][2]), active_ebitda, D(".50000001"), (case, country, "centro"), "moneda y Δ")

        required = set(ROWS) | {"Margen Bruto %", "Margen EBITDA %"}
        for label, *cells in local_pnl[case]:
            name = label.lstrip("▾▸ ").replace("Imp. Ganancias", "Impuesto a las Ganancias")
            if name.startswith("Adj. Manual"):
                name = "Adj. Manual"
                assert not any(cells[:-2]), (case, "Ajustes en cero")
            if name not in required:
                continue
            required.remove(name)
            assert len(cells) == 10, (case, name, cells)
            budget_rev = sum(b["Ingresos"] for b in budget)
            scenario_rev = sum(v["Ingresos"] for v in active_values)
            if name.endswith("%"):
                num = name.removesuffix(" %")
                if num == "Margen EBITDA":
                    num = "EBITDA"
                expected_cons = sum(v[num] for v in active_values) * 100 / scenario_rev
                expected_delta = expected_cons - sum(b[num] for b in budget) * 100 / budget_rev
                pairs = [
                    (D(cells[i][:-1]), active_values[i][num] * 100 / active_values[i]["Ingresos"])
                    for i in range(len(COUNTRIES))
                ] + [(D(cells[-2][:-1]), expected_cons), (D(cells[-1].removesuffix(" pp")), expected_delta)]
                tolerance = D(".05000001")
            else:
                expected_cons = sum(v[name] for v in active_values)
                expected_delta = expected_cons - sum(b[name] for b in budget)
                pairs = []
                if name != "Adj. Manual":
                    for idx, country in enumerate(COUNTRIES):
                        _, deval, gap, _, _, _ = map(D, MACRO[scenario][idx].split())
                        start = D(SCALES[idx][0].split()[3])
                        divisor = 1000 if country in ("AR", "CL", "CO") else 1
                        local = active_values[idx][name] * rates(country, start, deval / 100, gap / 100, mode) / divisor
                        pairs.append((displayed_amount(cells[idx]), local))
                pairs += [(displayed_amount(cells[-2]), expected_cons), (displayed_amount(cells[-1]), expected_delta)]
                tolerance = D(".50000001")
            for actual, expected in pairs:
                close(actual, expected, tolerance, (case, name), "moneda y Δ")
        assert not required, (case, required)

    for key, observed in scopes.items():
        scope, mode, scenario = key.split(":")
        countries = COUNTRY_SCOPES[scope]
        idxs = [COUNTRIES.index(c) for c in countries]
        values = [entity(i, scenario, mode, False) for i in idxs]
        header, *table = list(csv.reader(io.StringIO(observed["csv"])))
        assert tuple(item[:2] for item in header[1:-2]) == countries, key
        assert tuple(line[0] for line in table) == ROWS, key
        assert observed["reconcile"].endswith("$0"), key
        for metric, *observations in table:
            expected_sum = sum(item[metric] for item in values)
            expected_delta = expected_sum - sum(budget[i][metric] for i in idxs)
            expected = [row[metric] for row in values] + [expected_sum, expected_delta]
            assert len(expected) == len(observations), (key, metric)
            for actual, expected_value in zip(observations, expected):
                close(D(actual), expected_value, D("1e-8"), (key, metric), "importes filtrados")
    print("OK integral: " + ", ".join(f"{num} {name}" for name, num in totals.items()))


def compare(path, legacy):
    with open(path, encoding="utf-8") as stream:
        capture = json.load(stream)
    total_checks = 0
    max_error = D(0)
    limit = D(".500000001") if legacy else D(".00000001")
    selected = {
        "official_hiper_lag": ("AR",),
        "official_fx_shock": ("CL",),
        "official_stress": ("EC",),
        "parallel_base": ("VE",),
    }
    for key, case in capture["cases"].items():
        mode, scenario = key.split("_", 1)
        entries = [entity(idx, scenario, mode, legacy) for idx in range(len(COUNTRIES))]
        budget = [entity(idx, "base", "official", legacy) for idx in range(len(COUNTRIES))]
        elim = {"Ingresos": -2300, "Margen Bruto": -2300, "OPEX": 2300} if legacy else {}
        header, *table = list(csv.reader(io.StringIO(case["csv"])))
        assert header[1:9] and tuple(x[:2] for x in header[1:9]) == COUNTRIES
        for label, *values in table:
            metric = label if label in ROWS else "Impuesto a las Ganancias estimado"
            expected_entities = [row[metric] for row in entries]
            expected_cons = sum(expected_entities) + elim.get(metric, 0)
            expected_delta = expected_cons - sum(row[metric] for row in budget) - elim.get(metric, 0)
            pairs = list(zip(expected_entities, values[:8])) + [(expected_cons, values[-2])]
            if values[-1] != "":
                pairs.append((expected_delta, values[-1]))
            for expected, observed in pairs:
                error = abs(expected - D(observed))
                assert error <= limit, (key, label, expected, observed)
                total_checks += 1
                max_error = max(max_error, error)
            for country in selected.get(key, ()):
                idx = COUNTRIES.index(country)
                print(f"{key}|{country}|{metric}|{expected_entities[idx]:.6f}|{values[idx]}")
            if key == "official_base":
                print(f"{key}|CONS|{metric}|{expected_cons:.6f}|{values[-2]}")
        for country in ("AR", "VE"):
            expected = entries[COUNTRIES.index(country)]["RECPAM estimado"]
            displayed = case[f"recpam{country}"].replace("$", "").replace("K", "").replace(",", "").replace("(", "-").replace(")", "")
            assert abs(expected - D(displayed)) <= D(".5"), (key, country, expected, displayed)
            total_checks += 1
    print(f"OK {total_checks} comparaciones, error máximo en CSV {max_error:.9f} USD miles")
    if "integral" in capture:
        assert not legacy, "La verificación integral requiere la versión corregida"
        compare_integral(capture, budget)


if __name__ == "__main__":
    compare(sys.argv[1], "--publicado" in sys.argv[2:])
