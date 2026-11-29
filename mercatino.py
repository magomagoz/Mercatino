import json
import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from geopy.distance import geodesic
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim
from pathlib import Path

def main():
    logo_path = Path("logo.png")  # oppure Path("assets/logo.png")
    if logo_path.exists():
        st.image(str(logo_path), width=180)  # regola width in pixel come preferisci

    st.title("📍 Trova Negozi più Vicini — Provincia di Roma")

STORES = [
    {"citta": "Roma Garbatella", "provincia": "RM", "indirizzo": "Via Manfredo Camperio 25", "telefono": "06 5748288"},
    {"citta": "Roma Gregorio VII", "provincia": "RM", "indirizzo": "Via Ludovico Micara 32", "telefono": "06 39388832"},
    {"citta": "Roma Appia", "provincia": "RM", "indirizzo": "Via Appia Nuova 595", "telefono": "0633974792"},
    {"citta": "Guidonia Montecelio", "provincia": "RM", "indirizzo": "Via Lamarmora 7-17", "telefono": "0774689593"},
    {"citta": "Roma Talenti", "provincia": "RM", "indirizzo": "Via Matteo Bandello 13", "telefono": "06/87186086"},
    {"citta": "Roma Porta Maggiore", "provincia": "RM", "indirizzo": "Via Sebastiano Grandis 7", "telefono": "067024299 - WHATSAPP WEB 3476536685"},
    {"citta": "Roma Zona Marconi", "provincia": "RM", "indirizzo": "Via Antonio Roiti 46", "telefono": "0655301827 - 3332368739"},
    {"citta": "Ciampino", "provincia": "RM", "indirizzo": "Via Mura dei Francesi 162", "telefono": "067963716"},
    {"citta": "Roma-AXA-Casal Palocco", "provincia": "RM", "indirizzo": "Via Carneade 11", "telefono": "0683606157"},
    {"citta": "Roma EUR", "provincia": "RM", "indirizzo": "Piazza Beata Vergine del Carmelo 1/A", "telefono": "0697603111 - Roma Sud"},
    {"citta": "Roma Monteverde", "provincia": "RM", "indirizzo": "Viale dei Quattro Venti 77", "telefono": "06/5895258"},
    {"citta": "Colleferro", "provincia": "RM", "indirizzo": "Via Fontana dell'Oste snc", "telefono": "0697235264"},
    {"citta": "Roma Tiburtina", "provincia": "RM", "indirizzo": "Via dei Monti Tiburtini 760", "telefono": "06 98930632"},
    {"citta": "Roma Portonaccio", "provincia": "RM", "indirizzo": "Via di Portonaccio 186", "telefono": "06/43598589"},
    {"citta": "Roma Cinecittà", "provincia": "RM", "indirizzo": "Via Statilio Ottato 29", "telefono": "067478061"},
    {"citta": "Roma Montemario", "provincia": "RM", "indirizzo": "Via Trionfale 8004", "telefono": "063014301"},
    {"citta": "Civitavecchia", "provincia": "RM", "indirizzo": "Viale Palmiro Togliatti 5", "telefono": "076633360"},
    {"citta": "Roma Casalotti", "provincia": "RM", "indirizzo": "Via di Casalotti 34", "telefono": "06 61566450"},
    {"citta": "Tivoli", "provincia": "RM", "indirizzo": "Via Lago di Albano 16", "telefono": "0774532367"},
    {"citta": "Pomezia", "provincia": "RM", "indirizzo": "Largo Urbino 9", "telefono": "06 3105 4327"},
    {"citta": "Roma Somalia", "provincia": "RM", "indirizzo": "Viale Somalia 178", "telefono": "068602437"},
    {"citta": "Roma Tor Tre Teste", "provincia": "RM", "indirizzo": "Via Pietro Fumaroli 20/A", "telefono": "3895615661"},
    {"citta": "Roma Rebibbia", "provincia": "RM", "indirizzo": "Via Anticoli Corrado 1-3", "telefono": "0659873514"},
    {"citta": "Roma Parioli", "provincia": "RM", "indirizzo": "Via Velletri 30", "telefono": "0639732986"},
    {"citta": "Roma Re di Roma", "provincia": "RM", "indirizzo": "Viale Castrense 16", "telefono": "06 69326565 WHATSAPP 3518859633"},
    {"citta": "Roma Viale Tirreno", "provincia": "RM", "indirizzo": "Viale Tirreno 75", "telefono": "0683911265"},
    {"citta": "Roma Ostia", "provincia": "RM", "indirizzo": "Via Giuseppe Renato Bellot, 12", "telefono": "065430602"},
    {"citta": "Roma Torrevecchia", "provincia": "RM", "indirizzo": "Via di Torrevecchia 841", "telefono": "068542799"},
    {"citta": "Roma Casilina", "provincia": "RM", "indirizzo": "Via Casilina 413", "telefono": "0631051492"},
    {"citta": "Roma Porta di Roma", "provincia": "RM", "indirizzo": "Via Agliana 26", "telefono": "0688809430"},
]


def _clean_city_for_query(citta: str) -> str:
    # Semplifica eventuali nomi composti per migliorare il matching su Nominatim
    if citta.lower().startswith("roma"):
        return "Roma"
    return citta


@st.cache_data(show_spinner="Geocodifica degli indirizzi in corso...")
def geocode_stores(stores: list[dict]) -> pd.DataFrame:
    geolocator = Nominatim(user_agent="streamlit_roma_store_locator_2026")
    rows = []

    for idx, s in enumerate(stores):
        city_query = _clean_city_for_query(s["citta"])
        query = f"{s['indirizzo']}, {city_query}, {s['provincia']}, Italy"
        lat, lon = None, None

        try:
            loc = geolocator.geocode(query, timeout=10)
            if loc:
                lat, lon = loc.latitude, loc.longitude
        except (GeocoderTimedOut, GeocoderServiceError):
            lat, lon = None, None

        rows.append({
            "id": idx + 1,
            "citta": s["citta"],
            "provincia": s["provincia"],
            "indirizzo": s["indirizzo"],
            "telefono": s["telefono"],
            "lat": lat,
            "lon": lon,
        })
        # Rispetta il limite di 1 richiesta/secondo di Nominatim
        time.sleep(1.05)

    return pd.DataFrame(rows)


def gps_widget() -> tuple[float | None, float | None, str | None]:
    st.subheader("1. Posizione GPS")
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        request_gps = st.button("📡 Rileva posizione GPS", type="primary", use_container_width=True)

    if "user_coords" not in st.session_state:
        st.session_state.user_coords = None
    if "gps_error" not in st.session_state:
        st.session_state.gps_error = None

    with col_info:
        st.caption(
            "Il browser ti chiederà il permesso di accedere alla posizione. "
            "In produzione serve **HTTPS** (su `localhost` funziona anche in HTTP)."
        )

    if request_gps:
        # Piccolo componente HTML/JS che legge la geolocalizzazione e aggiorna la query string
        components.html(
            """
            <script>
            if (!navigator.geolocation) {
                const url = new URL(window.parent.location);
                url.searchParams.set("gps_err", encodeURIComponent("Geolocalizzazione non supportata dal browser."));
                window.parent.history.replaceState({}, "", url);
                window.parent.location.reload();
            } else {
                navigator.geolocation.getCurrentPosition(
                    (pos) => {
                        const url = new URL(window.parent.location);
                        url.searchParams.set("lat", pos.coords.latitude.toFixed(6));
                        url.searchParams.set("lon", pos.coords.longitude.toFixed(6));
                        url.searchParams.delete("gps_err");
                        window.parent.history.replaceState({}, "", url);
                        window.parent.location.reload();
                    },
                    (err) => {
                        const url = new URL(window.parent.location);
                        url.searchParams.set("gps_err", encodeURIComponent(err.message || "Permesso negato."));
                        window.parent.history.replaceState({}, "", url);
                        window.parent.location.reload();
                    },
                    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
                );
            }
            </script>
            """,
            height=0,
        )

    qp = st.query_params
    if "lat" in qp and "lon" in qp:
        try:
            lat_val = float(qp["lat"])
            lon_val = float(qp["lon"])
            st.session_state.user_coords = (lat_val, lon_val)
            st.session_state.gps_error = None
        except ValueError:
            pass

    if "gps_err" in qp:
        st.session_state.gps_error = qp["gps_err"]

    with st.expander("Inserimento manuale coordinate (opzionale / test)"):
        c1, c2 = st.columns(2)
        default_lat = st.session_state.user_coords[0] if st.session_state.user_coords else 41.8902
        default_lon = st.session_state.user_coords[1] if st.session_state.user_coords else 12.4922
        m_lat = c1.number_input("Latitudine", value=float(default_lat), format="%.6f")
        m_lon = c2.number_input("Longitudine", value=float(default_lon), format="%.6f")
        if st.button("Usa queste coordinate"):
            st.session_state.user_coords = (m_lat, m_lon)
            st.session_state.gps_error = None

    if st.session_state.gps_error:
        st.error(f"Errore GPS: {st.session_state.gps_error}")

    if st.session_state.user_coords:
        lat, lon = st.session_state.user_coords
        st.success(f"Posizione attiva: **{lat:.6f}, {lon:.6f}**")
        return lat, lon, None

    return None, None, "Rileva la posizione GPS o inserisci le coordinate per calcolare le distanze."

    col_logo, col_title = st.columns([1, 5], vertical_alignment="center")
    with col_logo:
        if Path("logo.png").exists():
            st.image("logo.png", width=120)
    with col_title:
        st.title("Trova Negozi più Vicini — Provincia di Roma")

st.set_page_config(
    page_title="Distanze Negozi - Provincia di Roma",
    page_icon="📍",
    layout="wide",
)

def main():
    st.title("📍 Trova Negozi più Vicini — Provincia di Roma")

    user_lat, user_lon, status_msg = gps_widget()
    df = geocode_stores(STORES)

    missing_count = int(df["lat"].isna().sum())
    if missing_count > 0:
        st.warning(
            f"{missing_count} indirizzi su {len(df)} non sono stati trovati automaticamente da Nominatim "
            "(ad es. `snc` o numeri civici particolari). Puoi comunque visualizzare quelli trovati."
        )

    st.subheader("2. Elenco Negozi e Distanze")

    if user_lat is not None and user_lon is not None:
        user_point = (user_lat, user_lon)
        distances = []
        for _, row in df.iterrows():
            if pd.notna(row["lat"]) and pd.notna(row["lon"]):
                d_km = geodesic(user_point, (row["lat"], row["lon"])).kilometers
                distances.append(round(d_km, 2))
            else:
                distances.append(None)

        df["distanza_km"] = distances
        df_sorted = df.sort_values(by="distanza_km", ascending=True, na_position="last").reset_index(drop=True)

        max_km = st.slider(
            "Filtra per distanza massima (km)",
            min_value=1.0,
            max_value=100.0,
            value=100.0,
            step=1.0,
        )
        filtered = df_sorted[df_sorted["distanza_km"].isna() | (df_sorted["distanza_km"] <= max_km)]

        st.dataframe(
            filtered[["distanza_km", "citta", "provincia", "indirizzo", "telefono"]],
            column_config={
                "distanza_km": st.column_config.NumberColumn("Distanza (km)", format="%.2f km"),
                "citta": "Città",
                "provincia": "Prov.",
                "indirizzo": "Indirizzo",
                "telefono": "Telefono",
            },
            use_container_width=True,
            hide_index=True,
        )

        map_points = filtered.dropna(subset=["lat", "lon"])[["lat", "lon"]].copy()
        user_df = pd.DataFrame([{"lat": user_lat, "lon": user_lon}])
        if not map_points.empty:
            st.subheader("3. Mappa")
            st.map(pd.concat([user_df, map_points], ignore_index=True))
    else:
        st.info(status_msg)
        st.dataframe(
            df[["citta", "provincia", "indirizzo", "telefono"]],
            column_config={
                "citta": "Città",
                "provincia": "Prov.",
                "indirizzo": "Indirizzo",
                "telefono": "Telefono",
            },
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
