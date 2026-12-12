import pandas as pd
import streamlit as st
from magazyn import (
    generuj_towary,
    przyjecie,
    wydanie,
    aktualizuj_towar,
    zaksieguj_koszyk,
)

st.set_page_config(page_title="Magazyn Elektroniczny", page_icon="📦")
st.title("📦 System WMS – Magazyn Elektroniczny")

# Inicjalizacja danych tylko raz na początku sesji użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Przechowywanie listy kategorii w pamięci sesji
if "kategorie" not in st.session_state:
    st.session_state["kategorie"] = sorted(
        st.session_state["towary"]["kategoria"].unique().tolist()
    )

for kat in st.session_state["towary"]["kategoria"].unique().tolist():
    if kat and kat not in st.session_state["kategorie"]:
        st.session_state["kategorie"].append(kat)

kategorie_lista = sorted(st.session_state["kategorie"])

# Inicjalizacja koszyka w pamięci sesji
if "koszyk" not in st.session_state:
    st.session_state["koszyk"] = []

# Podział wszystkich funkcji aplikacji na zakładki
tab_stan, tab_koszyk, tab_operacje, tab_edycja, tab_kategorie = st.tabs(
    [
        "📊 Stan i filtry",
        "🛒 Koszyk",
        "📥 Ruch magazynowy",
        "✏️ Ceny i kategorie",
        "🗂️ Nowa kategoria",
    ]
)

# --- ZAKŁADKA 1: STAN MAGAZYNOWY I FILTROWANIE ---
with tab_stan:
    st.subheader("Aktualny stan magazynowy")

    col_kat, col_filtr1, col_filtr2 = st.columns([2, 2, 2])
    with col_kat:
        wybrana_kategoria = st.selectbox(
            "Filtruj po kategorii",
            options=["Wszystkie"] + kategorie_lista,
        )
    with col_filtr1:
        tylko_niskie = st.checkbox("Pokaż tylko niskie stany magazynowe")
    with col_filtr2:
        prog_niskiego_stanu = st.number_input(
            "Próg niskiego stanu (szt. lub mniej)",
            min_value=0,
            value=5,
            step=1,
            disabled=not tylko_niskie,
        )

    df_do_wyswietlenia = st.session_state["towary"].copy()
    df_do_wyswietlenia["wartosc"] = (
        df_do_wyswietlenia["liczba"] * df_do_wyswietlenia["cena"]
    )

    if wybrana_kategoria != "Wszystkie":
        df_do_wyswietlenia = df_do_wyswietlenia[
            df_do_wyswietlenia["kategoria"] == wybrana_kategoria
        ]

    if tylko_niskie:
        df_do_wyswietlenia = df_do_wyswietlenia[
            df_do_wyswietlenia["liczba"] <= prog_niskiego_stanu
        ]

    st.dataframe(
        df_do_wyswietlenia,
        use_container_width=True,
        hide_index=True,
        column_config={
            "nazwa": st.column_config.TextColumn("Nazwa towaru"),
            "kategoria": st.column_config.TextColumn("Kategoria"),
            "liczba": st.column_config.NumberColumn("Stan (szt.)", format="%d"),
            "cena": st.column_config.NumberColumn("Cena (PLN)", format="%.2f zł"),
            "wartosc": st.column_config.NumberColumn(
                "Wartość pozycji (PLN)", format="%.2f zł"
            ),
        },
    )

# --- ZAKŁADKA 2: KOSZYK ---
with tab_koszyk:
    st.subheader("Koszyk kompletacji / ruchu")
    nazwy_dostepne = st.session_state["towary"]["nazwa"].tolist()

    with st.form("formularz_koszyka", clear_on_submit=True):
        col_kosz1, col_kosz2, col_kosz3 = st.columns([3, 1, 2])
        with col_kosz1:
            produkt_koszyk = st.selectbox(
                "Produkt z magazynu",
                options=nazwy_dostepne if nazwy_dostepne else [""],
            )
        with col_kosz2:
            ilosc_koszyk = st.number_input("Ilość", min_value=1, step=1, value=1)
        with col_kosz3:
            st.write("")
            st.write("")
            dodaj_do_koszyka = st.form_submit_button("Dodaj do koszyka")

    if dodaj_do_koszyka:
        if not produkt_koszyk:
            st.error("Brak produktów w magazynie do dodania do koszyka.")
        else:
            wiersz_prod = st.session_state["towary"][
                st.session_state["towary"]["nazwa"] == produkt_koszyk
            ].iloc[0]
            cena_prod = float(wiersz_prod["cena"])
            kat_prod = str(wiersz_prod["kategoria"])

            znaleziono = False
            for poz in st.session_state["koszyk"]:
                if poz["nazwa"].lower() == produkt_koszyk.lower():
                    poz["ilosc"] = int(poz["ilosc"]) + int(ilosc_koszyk)
                    znaleziono = True
                    break

            if not znaleziono:
                st.session_state["koszyk"].append(
                    {
                        "nazwa": produkt_koszyk,
                        "kategoria": kat_prod,
                        "ilosc": int(ilosc_koszyk),
                        "cena": cena_prod,
                    }
                )
            st.success(f"Dodano do koszyka: {produkt_koszyk} ({ilosc_koszyk} szt.).")

    if st.session_state["koszyk"]:
        df_koszyk = pd.DataFrame(st.session_state["koszyk"])
        df_koszyk["wartosc"] = df_koszyk["ilosc"] * df_koszyk["cena"]

        st.dataframe(
            df_koszyk,
            use_container_width=True,
            hide_index=True,
            column_config={
                "nazwa": st.column_config.TextColumn("Produkt"),
                "kategoria": st.column_config.TextColumn("Kategoria"),
                "ilosc": st.column_config.NumberColumn("Ilość (szt.)", format="%d"),
                "cena": st.column_config.NumberColumn(
                    "Cena jedn. (PLN)", format="%.2f zł"
                ),
                "wartosc": st.column_config.NumberColumn(
                    "Wartość (PLN)", format="%.2f zł"
                ),
            },
        )

        suma_szt_koszyk = int(df_koszyk["ilosc"].sum())
        suma_pln_koszyk = float(df_koszyk["wartosc"].sum())
        st.caption(
            f"Pozycji w koszyku: {len(df_koszyk)} | Łączna liczba sztuk: {suma_szt_koszyk} | Łączna wartość: {suma_pln_koszyk:.2f} PLN"
        )

        col_akcja1, col_akcja2, col_akcja3 = st.columns([2, 2, 2])
        with col_akcja1:
            tryb_ksiegowania = st.radio(
                "Typ operacji dla koszyka",
                ["Wydanie", "Przyjęcie"],
                horizontal=True,
            )
        with col_akcja2:
            st.write("")
            if st.button("Zaksięguj koszyk"):
                try:
                    st.session_state["towary"] = zaksieguj_koszyk(
                        st.session_state["towary"],
                        st.session_state["koszyk"],
                        tryb=tryb_ksiegowania,
                    )
                    st.session_state["koszyk"] = []
                    st.success(f"Zaksięgowano koszyk jako: {tryb_ksiegowania}.")
                    st.rerun()
                except ValueError as blad:
                    st.error(str(blad))
        with col_akcja3:
            st.write("")
            if st.button("Wyczyść koszyk"):
                st.session_state["koszyk"] = []
                st.rerun()
    else:
        st.info("Koszyk jest pusty. Wybierz produkt i ilość powyżej, aby dodać pozycję.")

# --- ZAKŁADKA 3: RUCH MAGAZYNOWY (PRZYJĘCIE / WYDANIE) ---
with tab_operacje:
    st.subheader("Rejestracja ruchu magazynowego")
    with st.form("formularz_operacji", clear_on_submit=True):
        col1, col2, col3 = st.columns([3, 1, 2])

        with col1:
            nazwa_towaru = st.text_input(
                "Towar",
                placeholder="np. Monitor 27 cali IPS",
            )
        with col2:
            ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
        with col3:
            operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"], horizontal=True)

        col4, col5 = st.columns([2, 2])
        with col4:
            kategoria_wybrana = st.selectbox(
                "Kategoria (dla nowego lub przyjmowanego towaru)",
                options=kategorie_lista,
            )
        with col5:
            cena_produktu = st.number_input(
                "Cena jednostkowa (PLN)",
                min_value=0.0,
                step=10.0,
                value=100.0,
                format="%.2f",
            )

        zatwierdz = st.form_submit_button("Wykonaj operację")

    if zatwierdz:
        try:
            if operacja == "Przyjęcie":
                st.session_state["towary"] = przyjecie(
                    st.session_state["towary"],
                    nazwa_towaru,
                    int(ilosc),
                    kategoria=kategoria_wybrana,
                    cena=float(cena_produktu),
                )
                st.success(
                    f"Przyjęto na stan: {nazwa_towaru} ({ilosc} szt., kat. {kategoria_wybrana}, {cena_produktu:.2f} PLN)."
                )
            else:
                st.session_state["towary"] = wydanie(
                    st.session_state["towary"], nazwa_towaru, int(ilosc)
                )
                st.success(f"Wydano z magazynu: {nazwa_towaru} ({ilosc} szt.).")
        except ValueError as blad:
            st.error(str(blad))

# --- ZAKŁADKA 4: EDYCJA CENY I KATEGORII ---
with tab_edycja:
    st.subheader("Edycja kategorii i ceny towaru")
    nazwy_towarow = st.session_state["towary"]["nazwa"].tolist()

    with st.form("formularz_edycji"):
        col_ed1, col_ed2, col_ed3 = st.columns([3, 2, 2])

        with col_ed1:
            towar_do_edycji = st.selectbox(
                "Wybierz towar",
                options=nazwy_towarow if nazwy_towarow else [""],
            )

        aktualny_wiersz = st.session_state["towary"][
            st.session_state["towary"]["nazwa"] == towar_do_edycji
        ]
        domyslna_kat = (
            str(aktualny_wiersz["kategoria"].iloc[0])
            if not aktualny_wiersz.empty
            and str(aktualny_wiersz["kategoria"].iloc[0]) in kategorie_lista
            else kategorie_lista[0]
        )
        domyslna_cena = (
            float(aktualny_wiersz["cena"].iloc[0])
            if not aktualny_wiersz.empty
            else 0.0
        )

        with col_ed2:
            nowa_kategoria = st.selectbox(
                "Nowa kategoria",
                options=kategorie_lista,
                index=kategorie_lista.index(domyslna_kat),
            )
        with col_ed3:
            nowa_cena = st.number_input(
                "Nowa cena (PLN)",
                min_value=0.0,
                step=10.0,
                value=domyslna_cena,
                format="%.2f",
            )

        zapisz_zmiany = st.form_submit_button("Zapisz kategorię i cenę")

    if zapisz_zmiany:
        try:
            st.session_state["towary"] = aktualizuj_towar(
                st.session_state["towary"],
                towar_do_edycji,
                nowa_kategoria,
                float(nowa_cena),
            )
            st.success(
                f"Zaktualizowano '{towar_do_edycji}': kategoria '{nowa_kategoria}', cena {nowa_cena:.2f} PLN."
            )
        except ValueError as blad:
            st.error(str(blad))

# --- ZAKŁADKA 5: TWORZENIE NOWEJ KATEGORII ---
with tab_kategorie:
    st.subheader("Nowa kategoria")
    with st.form("formularz_nowej_kategorii", clear_on_submit=True):
        col_k1, col_k2 = st.columns([3, 1])
        with col_k1:
            nowa_kategoria_nazwa = st.text_input(
                "Nazwa nowej kategorii",
                placeholder="np. Sieci i Wi-Fi",
            )
        with col_k2:
            st.write("")
            st.write("")
            dodaj_kat = st.form_submit_button("Dodaj kategorię")

    if dodaj_kat:
        kat_czysta = nowa_kategoria_nazwa.strip()
        if not kat_czysta:
            st.error("Nazwa kategorii nie może być pusta.")
        elif any(k.lower() == kat_czysta.lower() for k in st.session_state["kategorie"]):
            st.error(f"Kategoria '{kat_czysta}' już istnieje.")
        else:
            st.session_state["kategorie"].append(kat_czysta)
            st.session_state["kategorie"] = sorted(st.session_state["kategorie"])
            kategorie_lista = st.session_state["kategorie"]
            st.success(f"Dodano kategorię: '{kat_czysta}'.")
