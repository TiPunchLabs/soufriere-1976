"""Weather of the crisis (Nov 1975 - Jun 1977) -> data/meteo.<hash>.json, read by soufriere-1976.html.

run: python3 tools/prep_meteo.py <input-dir>   (from the repository root; standard library only)
Inputs, downloaded beforehand into <input-dir>:
  H_971_1970-1979.csv.gz, Q_971_previous-1950-2024_RR-T-Vent.csv.gz, Q_971_previous-1950-2024_autres-parametres.csv.gz
      Météo-France, "données climatologiques de base" (Licence Ouverte 2.0), hourly file in UTC
  era5_full.json   Open-Meteo archive API, ERA5 at 16.045 N 61.664 W, America/Guadeloupe time, wind in m/s
  wE.json, wW.json Open-Meteo marine API, era5_ocean at 16 N 61 W (Atlantic) and 16 N 62 W (Caribbean), GMT

Everything is put on one axis of local time (UTC-4), as the page does. `h`: 3-hourly columns, one byte per
value (base64), from 1975-11-01 01:00. `d`: daily values. 255 = missing.
"""
import base64
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import pathlib
import sys
from collections.abc import Iterator

SRC = pathlib.Path(sys.argv[1])
START, DAYS = dt.datetime(1975, 11, 1), 608
UTC_OFFSET = dt.timedelta(hours=4)
RAIZET = "97101015"
# Rain gauges around the volcano that ran during the crisis, and Le Raizet for reference
GAUGES = {"bt": "97105002", "vh": "97134001", "nf": "97107002", "rz": RAIZET}
# Heavy rain on the massif reported by the IPGP chronology or the SEAN bulletins, which lowland gauges can miss
DOCUMENTED_RAIN = ["1976-08-13", "1976-08-17", "1976-08-22", "1976-09-23", "1976-10-06", "1976-10-07", "1976-10-08"]
DOCUMENTED_MM = 40


def rows(name: str) -> Iterator[dict[str, str]]:
    """Rows of a Météo-France gzip CSV with stripped values."""
    with gzip.open(SRC / name, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            yield {k: (v or "").strip() for k, v in r.items()}


def byte(v: float | None, k: float = 1.0) -> int:
    """v * k as a byte, 255 when missing."""
    return 255 if v is None else max(0, min(254, round(v * k)))


def series(name: str, shift: dt.timedelta) -> dict[dt.datetime, dict[str, float]]:
    """Hourly Open-Meteo file, keyed by local time."""
    h = json.loads((SRC / name).read_text())["hourly"]
    keys = [k for k in h if k != "time"]
    return {dt.datetime.fromisoformat(t) - shift: {k: h[k][i] for k in keys} for i, t in enumerate(h["time"])}


def num(row: dict[str, str], key: str) -> float | None:
    """Numeric field of a row, None when empty."""
    return float(row[key]) if row.get(key) else None


def day_mean(column: bytearray, j: int, scale: float) -> float:
    """Mean of a 3-hourly column over the daytime of day j (07:00 to 16:00), missing values left out."""
    v = [x for x in column[j * 8 + 2 : j * 8 + 6] if x < 255]
    return round(sum(v) / max(1, len(v)) * scale, 2)


def mean_dir(pairs: list[tuple[float, float]]) -> tuple[float, float]:
    """Vector mean of (direction the wind comes from, speed): resulting direction and mean speed."""
    x = sum(s * math.sin(math.radians(d)) for d, s in pairs)
    y = sum(s * math.cos(math.radians(d)) for d, s in pairs)
    return math.degrees(math.atan2(x, y)) % 360, sum(s for _, s in pairs) / len(pairs)


def main() -> None:
    """Read the inputs, resample them and write the fingerprinted file."""
    obs = {}
    for r in rows("H_971_1970-1979.csv.gz"):
        if r["NUM_POSTE"] == RAIZET and r["N"]:
            obs[dt.datetime.strptime(r["AAAAMMJJHH"], "%Y%m%d%H") - UTC_OFFSET] = r
    rain = {k: {} for k in GAUGES}
    for r in rows("Q_971_previous-1950-2024_RR-T-Vent.csv.gz"):
        for k, station in GAUGES.items():
            if r["NUM_POSTE"] == station and r["RR"]:
                rain[k][r["AAAAMMJJ"]] = float(r["RR"])
    storm = {r["AAAAMMJJ"] for r in rows("Q_971_previous-1950-2024_autres-parametres.csv.gz")
             if r["NUM_POSTE"] == RAIZET and r["ORAG"] == "1"}
    era, east, west = series("era5_full.json", dt.timedelta(0)), series("wE.json", UTC_OFFSET), series("wW.json", UTC_OFFSET)

    names = ["wd", "ws", "n", "vv", "ww", "u", "lc", "cc", "r3", "he", "hw", "de", "dw"]
    h = {k: bytearray() for k in names}
    hour, last = dt.timedelta(hours=1), max(east)
    for i in range(DAYS * 8):
        t = START + hour * (1 + 3 * i)
        o, e = obs.get(t, {}), era[t]
        a, b = east[min(t, last)], west[min(t, last)]
        rr = [era[t + hour * k]["precipitation"] for k in (-1, 0, 1) if t + hour * k in era]
        for k, v in {
            "wd": byte(e["wind_direction_100m"], 1 / 1.5), "ws": byte(e["wind_speed_100m"], 10),
            "n": byte(num(o, "N")), "vv": byte(num(o, "VV"), 1 / 200), "ww": byte(num(o, "WW")), "u": byte(num(o, "U")),
            "lc": byte(e["cloud_cover_low"]), "cc": byte(e["cloud_cover"]), "r3": byte(sum(rr), 10),
            "he": byte(a["wave_height"], 50), "hw": byte(b["wave_height"], 50),
            "de": byte(a["wave_direction"], 1 / 1.5), "dw": byte(b["wave_direction"], 1 / 1.5),
        }.items():
            h[k].append(v)

    d = {k: [] for k in ["bt", "vh", "nf", "rz", "rm", "run", "st", "n", "vv", "lc", "wd", "ws", "he", "hw"]}
    run = 0.0
    for j in range(DAYS):
        day = START + dt.timedelta(days=j)
        key = day.strftime("%Y%m%d")
        for k in GAUGES:
            d[k].append(rain[k].get(key))
        south = [rain[k][key] for k in ("bt", "vh", "nf") if key in rain[k]]
        rm = max(south, default=0.0)
        if day.strftime("%Y-%m-%d") in DOCUMENTED_RAIN:
            rm = max(rm, DOCUMENTED_MM)
        run = run * 0.55 + rm / 30      # wet ground and running water: today's rain, and less and less of the days before
        d["rm"].append(rm)
        d["run"].append(round(run, 2))
        d["st"].append(int(key in storm))
        d["n"].append(day_mean(h["n"], j, 1))
        d["vv"].append(day_mean(h["vv"], j, 0.2))
        d["lc"].append(day_mean(h["lc"], j, 1))
        d["he"].append(day_mean(h["he"], j, 0.02))
        d["hw"].append(day_mean(h["hw"], j, 0.02))
        wd, ws = mean_dir([(h["wd"][i] * 1.5, h["ws"][i] / 10) for i in range(j * 8, j * 8 + 8)])
        d["wd"].append(round(wd))
        d["ws"].append(round(ws, 1))
    out = json.dumps({"h": {k: base64.b64encode(v).decode() for k, v in h.items()}, "d": d}, separators=(",", ":"))
    dst = pathlib.Path("data") / f"meteo.{hashlib.sha256(out.encode()).hexdigest()[:10]}.json"
    dst.write_text(out)
    miss = {k: sum(x == 255 for x in v) for k, v in h.items()}
    print(dst, len(out), "gzip", len(gzip.compress(out.encode())), "missing", miss,
          "gauge days", {k: sum(x is not None for x in d[k]) for k in GAUGES}, "storm days", sum(d["st"]))


main()
