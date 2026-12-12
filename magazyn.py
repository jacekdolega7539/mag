import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu elektronicznego.
    Używa obiektu random.Random(seed) dla pełnej powtarzalności wyników.
    """
    rng = random.Random(seed)
    produkty = [
        "Monitor 27 cali IPS",
        "Klawiatura mechaniczna RGB",
        "Mysz bezprzewodowa",
        "Dysk SSD NVMe 1TB",
        "Pamięć RAM DDR5 16GB",
        "Kabel HDMI 2.1 2m",
        "Stacja dokująca USB-C",
        "Słuchawki z ANC",
    ]

    dane = [
        {"nazwa": produkt, "liczba": rng.randint(0, 25)}
        for produkt in produkty
    ]

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Przyjmuje n sztuk towaru na magazyn.
    Jeśli towar istnieje, zwiększa jego stan. Jeśli nie – dopisuje nową pozycję.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba przyjmowanych sztuk musi być większa od zera.")

    nowy_df = df.copy()
    # Szukamy towaru bez względu na wielkość liter
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Bezpieczna modyfikacja w pandas 3.x za pomocą .loc
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_czysta, "liczba": int(n)}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Wydaje n sztuk towaru z magazynu.
    Zgłasza ValueError, gdy towaru nie ma lub stan jest niewystarczający.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Podaj nazwę towaru do wydania.")
    if n <= 0:
        raise ValueError("Liczba wydawanych sztuk musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czysta}' nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])

    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nazwa_czysta}'. Dostępne: {aktualny_stan} szt., próba wydania: {n} szt."
        )

    # Aktualizacja stanu – przy stanie 0 wiersz pozostaje w tabeli
    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df
