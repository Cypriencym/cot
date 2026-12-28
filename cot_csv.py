"""Crée cot.csv (US30 et XAUUSD) depuis la CFTC, Legacy futures seuls."""
import pandas as pd
import requests

URL = "https://publicreporting.cftc.gov/resource/6dca-aqww.json"
MARCHES = {"xau": "088691", "us30": "124603"}
CHAMPS = {
    "long": "noncomm_positions_long_all",
    "short": "noncomm_positions_short_all",
    "oi": "open_interest_all",
}


def telecharger(prefixe, code):
    r = requests.get(URL, params={
        "$where": f"cftc_contract_market_code='{code}'",
        "$order": "report_date_as_yyyy_mm_dd DESC",
        "$limit": 157,
    }, timeout=30)
    r.raise_for_status()
    brut = pd.DataFrame(r.json())
    df = pd.DataFrame({"report": pd.to_datetime(brut["report_date_as_yyyy_mm_dd"])})
    for nom, champ in CHAMPS.items():
        df[f"{prefixe}_{nom}"] = pd.to_numeric(brut[champ])
    df = df.sort_values("report")
    for nom in CHAMPS:
        df[f"{prefixe}_{nom}_prev"] = df[f"{prefixe}_{nom}"].shift(1)
    return df.dropna()


def main():
    xau, us30 = (telecharger(p, c) for p, c in MARCHES.items())
    df = xau.merge(us30, on="report")
    if df.empty:
        raise SystemExit("Aucune donnée : cot.csv n'est pas modifié.")
    # Rapport du mardi, publié en principe le vendredi
    publication = df["report"] + pd.Timedelta(days=3, hours=21)
    df.insert(0, "time", publication.dt.strftime("%Y-%m-%dT%H:%M:%SZ"))
    df["report"] = df["report"].dt.strftime("%Y-%m-%d")
    df.to_csv("cot.csv", index=False)
    print(df.tail(1).T)


if __name__ == "__main__":
    main()
