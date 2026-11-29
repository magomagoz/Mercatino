from urllib.parse import quote_plus, unquote
from streamlit_js_eval import get_geolocation
from pathlib import Path
import time
from urllib.parse import quote_plus
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from geopy.distance import geodesic
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim

# Deve essere sempre la prima chiamata Streamlit nello script
st.set_page_config(
    page_title="Distanze Negozi - Provincia di Roma",
    page_icon="📍",
    layout="wide",
)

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
    if citta.lower().startswith("roma"):
        return "Roma"
    return citta


def _build_gmaps_url(row: pd.Series) -> str:
    if pd.notna(row["lat"]) and pd.notna(row["lon"]):
        return f"https://www.google.com/maps/dir/?api=1&destination={row['lat']},{row['lon']}&travelmode=driving"
    dest = quote_plus(f"{row['indirizzo']}, {_clean_city_for_query(row['citta'])}, RM, Italy")
    return f"https://www.google.com/maps/dir/?api=1&destination={dest}&travelmode=driving"


def _build_waze_url(row: pd.Series) -> str:
    if pd.notna(row["lat"]) and pd.notna(row["lon"]):
        return f"https://waze.com/ul?ll={row['lat']},{row['lon']}&navigate=yes"
    dest = quote_plus(f"{row['indirizzo']}, {_clean_city_for_query(row['citta'])}, RM, Italy")
    return f"https://waze.com/ul?q={dest}&navigate=yes"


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
        time.sleep(1.05)

    df = pd.DataFrame(rows)
    df["gmaps_url"] = df.apply(_build_gmaps_url, axis=1)
    df["waze_url"] = df.apply(_build_waze_url, axis=1)
    return df


@st.cache_data(ttl=600, show_spinner="Calcolo percorsi stradali reali...")
def compute_road_distances(user_lat: float, user_lon: float, df_stores: pd.DataFrame) -> pd.DataFrame:
    df = df_stores.copy()
    valid = df.dropna(subset=["lat", "lon"]).copy()

    air_distances = []
    for _, row in df.iterrows():
        if pd.notna(row["lat"]) and pd.notna(row["lon"]):
            air_distances.append(round(geodesic((user_lat, user_lon), (row["lat"], row["lon"])).kilometers, 2))
        else:
            air_distances.append(None)
    df["aria_km"] = air_distances
    df["strada_km"] = None
    df["durata_min"] = None

    if valid.empty:
        return df

    coords_list = [f"{user_lon:.6f},{user_lat:.6f}"] + [
        f"{row['lon']:.6f},{row['lat']:.6f}" for _, row in valid.iterrows()
    ]
    coords_str = ";".join(coords_list)
    dest_indices = ";".join(str(i) for i in range(1, len(valid) + 1))

    url = (
        f"https://router.project-osrm.org/table/v1/driving/{coords_str}"
        f"?sources=0&destinations={dest_indices}&annotations=distance,duration"
    )

    try:
        resp = requests.get(url, timeout=12)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") == "Ok":
            distances_m = data["distances"][0]
            durations_s = data["durations"][0]
            for idx_pos, store_df_idx in enumerate(valid.index):
                d_m = distances_m[idx_pos]
                t_s = durations_s[idx_pos]
                if d_m is not None:
                    df.at[store_df_idx, "strada_km"] = round(d_m / 1000.0, 2)
                if t_s is not None:
                    df.at[store_df_idx, "durata_min"] = round(t_s / 60.0)
    except Exception:
        pass

    return df


def gps_widget() -> tuple[float | None, float | None, str | None]:
    st.subheader("1. Posizione GPS")

    if "user_coords" not in st.session_state:
        st.session_state.user_coords = None
    if "gps_error" not in st.session_state:
        st.session_state.gps_error = None
    if "ask_gps" not in st.session_state:
        st.session_state.ask_gps = False

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("📡 Rileva posizione GPS", type="primary", use_container_width=True):
            st.session_state.ask_gps = True
            st.session_state.gps_error = None

    with col_info:
        st.caption(
            "Autorizza la geolocalizzazione nel browser. Su smartphone i pulsanti **Maps** e **Waze** "
            "aprono direttamente le rispettive app se installate."
        )

    if st.session_state.ask_gps:
        loc = get_geolocation(component_key="get_user_gps")
        if loc is not None:
            st.session_state.ask_gps = False
            if isinstance(loc, dict) and "coords" in loc:
                lat_val = float(loc["coords"]["latitude"])
                lon_val = float(loc["coords"]["longitude"])
                st.session_state.user_coords = (lat_val, lon_val)
                st.session_state.gps_error = None
            else:
                err_msg = loc.get("message", "Permesso negato o posizione non disponibile.") if isinstance(loc, dict) else str(loc)
                st.session_state.gps_error = unquote(err_msg)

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

def render_header():
    logo_path = Path("logo.png")  # oppure Path("assets/logo.png")
    if logo_path.exists():
        st.image(str(logo_path), width=180)
    st.title("📍 Trova Negozi più Vicini — Provincia di Roma")


def main():
    render_header()

    user_lat, user_lon, status_msg = gps_widget()
    df = geocode_stores(STORES)

    missing_count = int(df["lat"].isna().sum())
    if missing_count > 0:
        st.warning(
            f"{missing_count} indirizzi su {len(df)} non sono stati geocodificati esattamente da Nominatim "
            "(es. `snc`): per quei negozi i link Maps e Waze useranno comunque l'indirizzo testuale."
        )

        # Menu a tendina per scegliere il negozio da raggiungere con Maps o Waze
        options_map = {}
        option_labels = []
        for idx, r in filtered.iterrows():
            dist_val = r.get(sort_col)
            dur_val = r.get("durata_min")
            dist_txt = f"{dist_val:.2f} km" if pd.notna(dist_val) else "dist. N/D"
            dur_txt = f" (~{int(dur_val)} min)" if pd.notna(dur_val) else ""
            label = f"{r['citta']} — {r['indirizzo']} [{dist_txt}{dur_txt}]"
            option_labels.append(label)
            options_map[label] = r

        if option_labels:
            st.markdown("**Seleziona il negozio di destinazione:**")
            selected_label = st.selectbox(
                "Scegli un negozio",
                options=option_labels,
                index=0,
                label_visibility="collapsed",
            )
            chosen = options_map[selected_label]
            chosen_dist = chosen.get(sort_col)
            chosen_dur = chosen.get("durata_min")

            st.info(
                f"🎯 **Destinazione selezionata:** {chosen['citta']} — {chosen['indirizzo']}"
                + (f" — **{chosen_dist:.2f} km**" if pd.notna(chosen_dist) else "")
                + (f" (~**{int(chosen_dur)} min**)" if pd.notna(chosen_dur) else "")
                + (f" — Tel: {chosen['telefono']}" if chosen.get("telefono") else "")
            )

            nav1, nav2, _ = st.columns([1, 1, 3])
            nav1.link_button("🗺️ Apri in Google Maps", chosen["gmaps_url"], use_container_width=True)
            nav2.link_button("🚗 Apri in Waze", chosen["waze_url"], use_container_width=True)

    
    st.subheader("2. Elenco Negozi, Distanze e Navigazione")

    if user_lat is not None and user_lon is not None:
        df_dist = compute_road_distances(user_lat, user_lon, df)

        sort_col = "strada_km" if df_dist["strada_km"].notna().any() else "aria_km"
        df_sorted = df_dist.sort_values(by=sort_col, ascending=True, na_position="last").reset_index(drop=True)

        nearest = df_sorted.iloc[0]
        if pd.notna(nearest[sort_col]):
            st.info(
                f"🏆 **Negozio più vicino:** {nearest['citta']} — {nearest['indirizzo']} "
                f"(**{nearest[sort_col]:.2f} km**"
                + (f", ~**{int(nearest['durata_min'])} min**" if pd.notna(nearest["durata_min"]) else "")
                + ")"
            )
            nav1, nav2, _ = st.columns([1, 1, 3])
            nav1.link_button("🗺️ Apri in Google Maps", nearest["gmaps_url"], use_container_width=True)
            nav2.link_button("🚗 Apri in Waze", nearest["waze_url"], use_container_width=True)

        max_km = st.slider(
            "Filtra per distanza massima (km)",
            min_value=1.0,
            max_value=120.0,
            value=120.0,
            step=1.0,
        )
        filtered = df_sorted[df_sorted[sort_col].isna() | (df_sorted[sort_col] <= max_km)]

        st.dataframe(
            filtered[[
                "strada_km",
                "durata_min",
                "aria_km",
                "citta",
                "indirizzo",
                "telefono",
                "gmaps_url",
                "waze_url",
            ]],
            column_config={
                "strada_km": st.column_config.NumberColumn("Strada (km)", format="%.2f km"),
                "durata_min": st.column_config.NumberColumn("Tempo auto", format="%d min"),
                "aria_km": st.column_config.NumberColumn("Linea d'aria", format="%.2f km"),
                "citta": "Città",
                "indirizzo": "Indirizzo",
                "telefono": "Telefono",
                "gmaps_url": st.column_config.LinkColumn("Google Maps", display_text="Apri Maps"),
                "waze_url": st.column_config.LinkColumn("Waze", display_text="Apri Waze"),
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
            df[["citta", "provincia", "indirizzo", "telefono", "gmaps_url", "waze_url"]],
            column_config={
                "citta": "Città",
                "provincia": "Prov.",
                "indirizzo": "Indirizzo",
                "telefono": "Telefono",
                "gmaps_url": st.column_config.LinkColumn("Google Maps", display_text="Apri Maps"),
                "waze_url": st.column_config.LinkColumn("Waze", display_text="Apri Waze"),
            },
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
