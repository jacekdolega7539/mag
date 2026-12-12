import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn Elektroniczny", page_icon="📦")
st.title("📦 System WMS – Magazyn Elektroniczny")

# Inicjalizacja danych tylko raz na początku sesji użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych (przyjęcie / wydanie)
with st.form("formularz_operacji", clear_on_submit=True):
    st.subheader("Rejestracja ruchu magazynowego")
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

    zatwierdz = st.form_submit_button("Wykonaj operację")

# Obsługa logiki po kliknięciu przycisku w formularzu
if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Przyjęto na stan: {nazwa_towaru} ({ilosc} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Wydano z magazynu: {nazwa_towaru} ({ilosc} szt.).")
    except ValueError as blad:
        st.error(str(blad))

st.divider()

# Dodatkowa funkcja: filtrowanie niskich stanów magazynowych
st.subheader("Aktualny stan magazynowy")
col_filtr1, col_filtr2 = st.columns([2, 2])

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

df_do_wyswietlenia = st.session_state["towary"]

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
        "liczba": st.column_config.NumberColumn("Stan (szt.)", format="%d"),
    },
)
