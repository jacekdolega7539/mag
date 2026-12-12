import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu elektronicznego z podziałem na kategorie i cenami.
    Używa obiektu random.Random(seed) dla pełnej powtarzalności wyników.
    """
    rng = random.Random(seed)
    produkty = [
        {"nazwa": "Monitor 27 cali IPS", "kategoria": "Monitory", "cena": 1199.00},
        {"nazwa": "Klawiatura mechaniczna RGB", "kategoria": "Peryferia", "cena": 349.00},
        {"nazwa": "Mysz bezprzewodowa", "kategoria": "Peryferia", "cena": 159.00},
        {"nazwa": "Dysk SSD NVMe 1TB", "kategoria": "Komponenty", "cena": 299.00},
        {"nazwa": "Pamięć RAM DDR5 16GB", "kategoria": "Komponenty", "cena": 249.00},
        {"nazwa": "Kabel HDMI 2.1 2m", "kategoria": "Akcesoria", "cena": 59.00},
        {"nazwa": "Stacja dokująca USB-C", "kategoria": "Akcesoria", "cena": 499.00},
        {"nazwa": "Słuchawki z ANC", "kategoria": "Audio", "cena": 649.00},
    ]

    dane = [
        {
            "nazwa": produkt["nazwa"],
            "kategoria": produkt["kategoria"],
            "liczba": rng.randint(0, 25),
            "cena": produkt["cena"],
        }
        for produkt in produkty
    ]

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype(str)
    df["kategoria"] = df["kategoria"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    df["cena"] = df["cena"].astype(float)
    return df


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    kategoria: str = "Akcesoria",
    cena: float | None = None,
) -> pd.DataFrame:
    """
    Przyjmuje n sztuk towaru na magazyn.
    Jeśli towar istnieje, zwiększa jego stan (opcjonalnie aktualizuje cenę).
    Jeśli towaru nie ma – dopisuje nową pozycję przez pd.concat.
    """
    nazwa_czysta = nazwa.strip()
    kategoria_czysta = kategoria.strip() or "Akcesoria"

    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba przyjmowanych sztuk musi być większa od zera.")
    if cena is not None and cena < 0:
        raise ValueError("Cena towaru nie może być ujemna.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
        if cena is not None:
            nowy_df.loc[maska, "cena"] = float(cena)
    else:
        cena_nowego = float(cena) if cena is not None else 0.0
        nowy_wiersz = pd.DataFrame(
            [
                {
                    "nazwa": nazwa_czysta,
                    "kategoria": kategoria_czysta,
                    "liczba": int(n),
                    "cena": cena_nowego,
                }
            ]
        )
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

    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def aktualizuj_towar(
    df: pd.DataFrame,
    nazwa: str,
    kategoria: str,
    cena: float,
) -> pd.DataFrame:
    """
    Aktualizuje kategorię oraz cenę jednostkową istniejącego towaru.
    Zwraca nowy DataFrame na kopii wejściowego df.
    """
    nazwa_czysta = nazwa.strip()
    kategoria_czysta = kategoria.strip()

    if not nazwa_czysta:
        raise ValueError("Wybierz lub wpisz nazwę towaru do edycji.")
    if not kategoria_czysta:
        raise ValueError("Kategoria towaru nie może być pusta.")
    if cena < 0:
        raise ValueError("Cena towaru nie może być ujemna.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czysta}' nie istnieje w magazynie.")

    nowy_df.loc[maska, "kategoria"] = kategoria_czysta
    nowy_df.loc[maska, "cena"] = float(cena)
    return nowy_df


def zaksieguj_koszyk(
    df: pd.DataFrame,
    pozycje_koszyka: list[dict],
    tryb: str = "Wydanie",
) -> pd.DataFrame:
    """
    Księguje wszystkie pozycje z koszyka na kopii DataFrame ("Wydanie" lub "Przyjęcie").
    Sprawdza całość przed zmianą stanu, aby przy błędzie nie zostawić częściowych zmian.
    """
    if not pozycje_koszyka:
        raise ValueError("Koszyk jest pusty.")

    roboczy_df = df.copy()

    # Najpierw walidujemy i księgujemy na kopii roboczej – jeśli coś zawiedzie,
    # st.session_state["towary"] pozostanie nienaruszone.
    for poz in pozycje_koszyka:
        nazwa = str(poz["nazwa"])
        ilosc = int(poz["ilosc"])
        if tryb == "Wydanie":
            roboczy_df = wydanie(roboczy_df, nazwa, ilosc)
        elif tryb == "Przyjęcie":
            roboczy_df = przyjecie(
                roboczy_df,
                nazwa,
                ilosc,
                kategoria=str(poz.get("kategoria", "Akcesoria")),
                cena=float(poz["cena"]) if poz.get("cena") is not None else None,
            )
        else:
            raise ValueError(f"Nieznany tryb księgowania: {tryb}")

    return roboczy_df
