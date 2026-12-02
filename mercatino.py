import json
from pathlib import Path
import time
from urllib.parse import quote_plus, unquote
import pandas as pd
import pydeck as pdk
import requests
import streamlit as st
from geopy.distance import geodesic
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim
from streamlit_js_eval import get_geolocation

st.set_page_config(
    page_title="Distanze Negozi - Provincia di Roma",
    page_icon="📍",
    layout="wide",
)

# Coordinate salvate direttamente nello script:
# Inserisci latitudine e longitudine per evitare la geocodifica ad ogni avvio.
STORES = [
    {
        "id": 1,
        "citta": "Roma Garbatella",
        "provincia": "RM",
        "indirizzo": "Via Manfredo Camperio 25",
        "telefono": "06 5748288",
        "lat": 41.868547,
        "lon": 12.490442
    },
    {
        "id": 2,
        "citta": "Roma Gregorio VII",
        "provincia": "RM",
        "indirizzo": "Via Ludovico Micara 32",
        "telefono": "06 39388832",
        "lat": 41.893661,
        "lon": 12.438564
    },
    {
        "id": 3,
        "citta": "Roma Appia",
        "provincia": "RM",
        "indirizzo": "Via Appia Nuova 595",
        "telefono": "0633974792",
        "lat": 41.868472,
        "lon": 12.530148
    },
    {
        "id": 4,
        "citta": "Guidonia Montecelio",
        "provincia": "RM",
        "indirizzo": "Via Lamarmora 7-17",
        "telefono": "0774689593",
        "lat": 41.957263,
        "lon": 12.757238
    },
    {
        "id": 5,
        "citta": "Roma Talenti",
        "provincia": "RM",
        "indirizzo": "Via Matteo Bandello 13",
        "telefono": "06/87186086",
        "lat": 41.944794,
        "lon": 12.542405
    },
    {
        "id": 6,
        "citta": "Roma Porta Maggiore",
        "provincia": "RM",
        "indirizzo": "Via Sebastiano Grandis 7",
        "telefono": "067024299 - WHATSAPP WEB 3476536685",
        "lat": 41.889541,
        "lon": 12.514536
    },
    {
        "id": 7,
        "citta": "Roma Zona Marconi",
        "provincia": "RM",
        "indirizzo": "Via Antonio Roiti 46",
        "telefono": "0655301827 - 3332368739",
        "lat": 41.862251,
        "lon": 12.468924
    },
    {
        "id": 8,
        "citta": "Ciampino",
        "provincia": "RM",
        "indirizzo": "Via Mura dei Francesi 162",
        "telefono": "067963716",
        "lat": 41.788054,
        "lon": 12.618129
    },
    {
        "id": 9,
        "citta": "Roma-AXA-Casal Palocco",
        "provincia": "RM",
        "indirizzo": "Via Carneade 11",
        "telefono": "0683606157",
        "lat": 41.756117,
        "lon": 12.370269
    },
    {
        "id": 10,
        "citta": "Roma EUR",
        "provincia": "RM",
        "indirizzo": "Piazza Beata Vergine del Carmelo 1/A",
        "telefono": "0697603111 - Roma Sud",
        "lat": 41.808285,
        "lon": 12.44449
    },
    {
        "id": 11,
        "citta": "Roma Monteverde",
        "provincia": "RM",
        "indirizzo": "Viale dei Quattro Venti 77",
        "telefono": "06/5895258",
        "lat": 41.882276,
        "lon": 12.459104
    },
    {
        "id": 12,
        "citta": "Colleferro",
        "provincia": "RM",
        "indirizzo": "Via Fontana dell'Oste snc",
        "telefono": "0697235264",
        "lat": 41.728374,
        "lon": 13.013851
    },
    {
        "id": 13,
        "citta": "Roma Tiburtina",
        "provincia": "RM",
        "indirizzo": "Via dei Monti Tiburtini 760",
        "telefono": "06 98930632",
        "lat": 41.913606,
        "lon": 12.551724
    },
    {
        "id": 14,
        "citta": "Roma Portonaccio",
        "provincia": "RM",
        "indirizzo": "Via di Portonaccio 186",
        "telefono": "06/43598589",
        "lat": 41.897855,
        "lon": 12.53921
    },
    {
        "id": 15,
        "citta": "Roma Cinecittà",
        "provincia": "RM",
        "indirizzo": "Via Statilio Ottato 29",
        "telefono": "067478061",
        "lat": 41.855298,
        "lon": 12.566912
    },
    {
        "id": 16,
        "citta": "Roma Montemario",
        "provincia": "RM",
        "indirizzo": "Via Trionfale 8004",
        "telefono": "063014301",
        "lat": 41.96006,
        "lon": 12.411173
    },
    {
        "id": 17,
        "citta": "Civitavecchia",
        "provincia": "RM",
        "indirizzo": "Viale Palmiro Togliatti 5",
        "telefono": "076633360",
        "lat": 42.091531,
        "lon": 11.804481
    },
    {
        "id": 18,
        "citta": "Roma Casalotti",
        "provincia": "RM",
        "indirizzo": "Via di Casalotti 34",
        "telefono": "06 61566450",
        "lat": 41.918289,
        "lon": 12.376754
    },
    {
        "id": 19,
        "citta": "Tivoli",
        "provincia": "RM",
        "indirizzo": "Via Lago di Albano 16",
        "telefono": "0774532367",
        "lat": 41.951602,
        "lon": 12.761881
    },
    {
        "id": 20,
        "citta": "Pomezia",
        "provincia": "RM",
        "indirizzo": "Largo Urbino 9",
        "telefono": "06 3105 4327",
        "lat": 41.679995,
        "lon": 12.501737
    },
    {
        "id": 21,
        "citta": "Roma Somalia",
        "provincia": "RM",
        "indirizzo": "Viale Somalia 178",
        "telefono": "068602437",
        "lat": 41.935829,
        "lon": 12.516132
    },
    {
        "id": 22,
        "citta": "Roma Tor Tre Teste",
        "provincia": "RM",
        "indirizzo": "Via Pietro Fumaroli 20/A",
        "telefono": "3895615661",
        "lat": 41.891531,
        "lon": 12.589098
    },
    {
        "id": 23,
        "citta": "Roma Rebibbia",
        "provincia": "RM",
        "indirizzo": "Via Anticoli Corrado 1-3",
        "telefono": "0659873514",
        "lat": 41.933912,
        "lon": 12.595246
    },
    {
        "id": 24,
        "citta": "Roma Parioli",
        "provincia": "RM",
        "indirizzo": "Via Velletri 30",
        "telefono": "0639732986",
        "lat": 41.748171,
        "lon": 12.894037
    },
    {
        "id": 25,
        "citta": "Roma Re di Roma",
        "provincia": "RM",
        "indirizzo": "Viale Castrense 16",
        "telefono": "06 69326565 WHATSAPP 3518859633",
        "lat": 41.887165,
        "lon": 12.513747
    },
    {
        "id": 26,
        "citta": "Roma Viale Tirreno",
        "provincia": "RM",
        "indirizzo": "Viale Tirreno 75",
        "telefono": "0683911265",
        "lat": 41.939872,
        "lon": 12.529164
    },
    {
        "id": 27,
        "citta": "Roma Ostia",
        "provincia": "RM",
        "indirizzo": "Via Giuseppe Renato Bellot, 12",
        "telefono": "065430602",
        "lat": 41.721048,
        "lon": 12.307023
    },
    {
        "id": 28,
        "citta": "Roma Torrevecchia",
        "provincia": "RM",
        "indirizzo": "Via di Torrevecchia 841",
        "telefono": "068542799",
        "lat": 41.932654,
        "lon": 12.419766
    },
    {
        "id": 29,
        "citta": "Roma Casilina",
        "provincia": "RM",
        "indirizzo": "Via Casilina 413",
        "telefono": "0631051492",
        "lat": 41.881034,
        "lon": 12.540373
    },
    {
        "id": 30,
        "citta": "Roma Porta di Roma",
        "provincia": "RM",
        "indirizzo": "Via Agliana 26",
        "telefono": "0688809430",
        "lat": 41.957883,
        "lon": 12.516036
    }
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


def load_stores_dataframe(stores: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(stores).copy()
    if "id" not in df.columns:
        df.insert(0, "id", range(1, len(df) + 1))
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    df["gmaps_url"] = df.apply(_build_gmaps_url, axis=1)
    df["waze_url"] = df.apply(_build_waze_url, axis=1)
    return df


def fetch_and_export_coords(stores: list[dict]) -> str:
    """Eseguibile una tantum per ottenere STORES con lat/lon da incollare nello script."""
    geolocator = Nominatim(user_agent="streamlit_roma_store_locator_2026_seed")
    updated = []
    progress = st.progress(0, text="Recupero coordinate una tantum...")

    for idx, s in enumerate(stores):
        item = dict(s)
        if item.get("lat") is None or item.get("lon") is None:
            city_query = _clean_city_for_query(s["citta"])
            query = f"{s['indirizzo']}, {city_query}, {s['provincia']}, Italy"
            try:
                loc = geolocator.geocode(query, timeout=10)
                if loc:
                    item["lat"] = round(float(loc.latitude), 6)
                    item["lon"] = round(float(loc.longitude), 6)
            except (GeocoderTimedOut, GeocoderServiceError):
                pass
            time.sleep(1.05)
        updated.append(item)
        progress.progress((idx + 1) / len(stores), text=f"Elaborato {idx + 1}/{len(stores)}: {s['citta']}")

    progress.empty()
    return "STORES = " + json.dumps(updated, indent=4, ensure_ascii=False)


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
                err_msg = (
                    loc.get("message", "Permesso negato o posizione non disponibile.")
                    if isinstance(loc, dict)
                    else str(loc)
                )
                st.session_state.gps_error = unquote(err_msg)

    #with st.expander("Inserimento manuale coordinate / Generatore lista coordinate"):
        #c1, c2 = st.columns(2)
        #default_lat = st.session_state.user_coords[0] if st.session_state.user_coords else 41.8902
        #default_lon = st.session_state.user_coords[1] if st.session_state.user_coords else 12.4922
        #m_lat = c1.number_input("Latitudine", value=float(default_lat), format="%.6f")
        #m_lon = c2.number_input("Longitudine", value=float(default_lon), format="%.6f")
        #if st.button("Usa queste coordinate"):
            #st.session_state.user_coords = (m_lat, m_lon)
            #st.session_state.gps_error = None

        #st.divider()
        #st.caption("Vuoi popolare `STORES` una volta sola e incollarlo nel codice?")
        #if st.button("Genera codice STORES con coordinate"):
        #st.session_state.generated_stores_code = fetch_and_export_coords(STORES)

        #if "generated_stores_code" in st.session_state:
            #st.code(st.session_state.generated_stores_code, language="python")

    if st.session_state.gps_error:
        st.error(f"Errore GPS: {st.session_state.gps_error}")

    if st.session_state.user_coords:
        lat, lon = st.session_state.user_coords
        st.success(f"Posizione attiva: **{lat:.6f}, {lon:.6f}**")
        return lat, lon, None

    return None, None, "Rileva la posizione GPS o inserisci le coordinate per calcolare le distanze stradali."


def render_header():
    logo_path = Path("logo.png")
    if logo_path.exists():
        st.image(str(logo_path), width=180)
    st.title("📍 Trova Negozi più Vicini — Provincia di Roma")


def render_highlighted_map(
    user_lat: float | None,
    user_lon: float | None,
    df_points: pd.DataFrame,
    selected_id: int | None,
):
    layers = []
    view_lat, view_lon = 41.8902, 12.4922

    if not df_points.empty:
        valid = df_points.dropna(subset=["lat", "lon"]).copy()
        if not valid.empty:
            valid["is_selected"] = valid["id"] == selected_id
            valid["color"] = valid["is_selected"].apply(
                lambda sel: [239, 68, 68, 230] if sel else [148, 163, 184, 170]
            )
            valid["radius"] = valid["is_selected"].apply(lambda sel: 260 if sel else 140)
            valid["tooltip_text"] = valid.apply(
                lambda r: ("🎯 SELEZIONATO: " if r["is_selected"] else "Negozio: ")
                + f"{r['citta']} — {r['indirizzo']}",
                axis=1,
            )

            chosen_rows = valid[valid["is_selected"]]
            if not chosen_rows.empty:
                view_lat = float(chosen_rows.iloc[0]["lat"])
                view_lon = float(chosen_rows.iloc[0]["lon"])
            elif user_lat is not None and user_lon is not None:
                view_lat, view_lon = user_lat, user_lon
            else:
                view_lat = float(valid.iloc[0]["lat"])
                view_lon = float(valid.iloc[0]["lon"])

            layers.append(
                pdk.Layer(
                    "ScatterplotLayer",
                    data=valid,
                    get_position=["lon", "lat"],
                    get_fill_color="color",
                    get_radius="radius",
                    pickable=True,
                )
            )

    if user_lat is not None and user_lon is not None:
        user_df = pd.DataFrame([
            {
                "lat": user_lat,
                "lon": user_lon,
                "tooltip_text": "📡 La tua posizione GPS",
            }
        ])
        layers.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=user_df,
                get_position=["lon", "lat"],
                get_fill_color=[37, 99, 235, 240],
                get_radius=240,
                pickable=True,
            )
        )
        if df_points.empty or df_points.dropna(subset=["lat", "lon"]).empty:
            view_lat, view_lon = user_lat, user_lon

    if layers:
        st.subheader("3. Mappa")
        st.caption("🔵 Tu  |  🔴 Negozio selezionato  |  ⚪ Altri negozi")
        deck = pdk.Deck(
            map_style=None,
            initial_view_state=pdk.ViewState(
                latitude=view_lat,
                longitude=view_lon,
                zoom=11,
                pitch=0,
            ),
            layers=layers,
            tooltip={"text": "{tooltip_text}"},
        )
        st.pydeck_chart(deck, use_container_width=True)


def main():
    render_header()

    user_lat, user_lon, status_msg = gps_widget()
    df = load_stores_dataframe(STORES)

    missing_count = int(df["lat"].isna().sum())
    if missing_count > 0:
        st.warning(
            f"{missing_count} negozi su {len(df)} non hanno ancora `lat` e `lon` salvate in `STORES`. "
            "Puoi generarle una volta dall'expander qui sopra e incollarle nello script."
        )

    st.subheader("2. Scelta Negozio e Navigazione")

    if user_lat is not None and user_lon is not None:
        df_dist = compute_road_distances(user_lat, user_lon, df)
        sort_col = "strada_km" if df_dist["strada_km"].notna().any() else "aria_km"
        df_sorted = df_dist.sort_values(by=sort_col, ascending=True, na_position="last").reset_index(drop=True)

        max_km = st.slider(
            "Filtra per distanza massima (km)",
            min_value=1.0,
            max_value=120.0,
            value=120.0,
            step=1.0,
        )
        filtered = df_sorted[df_sorted[sort_col].isna() | (df_sorted[sort_col] <= max_km)].copy()

        if filtered.empty:
            st.warning("Nessun negozio rientra nella distanza massima selezionata.")
            return

        options_map = {}
        option_labels = []
        for _, r in filtered.iterrows():
            dist_val = r.get(sort_col)
            dur_val = r.get("durata_min")
            dist_txt = f"{dist_val:.2f} km" if pd.notna(dist_val) else "dist. N/D"
            dur_txt = f" (~{int(dur_val)} min)" if pd.notna(dur_val) else ""
            label = f"{r['citta']} — {r['indirizzo']} [{dist_txt}{dur_txt}]"
            option_labels.append(label)
            options_map[label] = r

        st.markdown("**Seleziona il negozio:**")
        selected_label = st.selectbox(
            "Scegli un negozio",
            options=option_labels,
            index=0,
            label_visibility="collapsed",
        )
        chosen = options_map[selected_label]
        selected_id = int(chosen["id"])

        chosen_road = chosen.get("strada_km")
        chosen_air = chosen.get("aria_km")
        chosen_dur = chosen.get("durata_min")

        dettagli = [
            f"🎯 **{chosen['citta']} ({chosen['provincia']})** — {chosen['indirizzo']}",
            f"📞 **Telefono:** {chosen['telefono']}",
        ]
        if pd.notna(chosen_road):
            dettagli.append(f"🛣️ **Strada:** {chosen_road:.2f} km")
        if pd.notna(chosen_dur):
            dettagli.append(f"⏱️ **Tempo auto:** ~{int(chosen_dur)} min")
        if pd.notna(chosen_air):
            dettagli.append(f"📏 **Linea d'aria:** {chosen_air:.2f} km")

        st.info("  |  ".join(dettagli))

        nav1, nav2, _ = st.columns([1.2, 1.2, 3.6])
        nav1.link_button("🗺️ Apri in Google Maps", chosen["gmaps_url"], use_container_width=True)
        nav2.link_button("🚗 Apri in Waze", chosen["waze_url"], use_container_width=True)

        render_highlighted_map(user_lat, user_lon, filtered, selected_id)
    else:
        st.info(status_msg)
        options_map = {}
        option_labels = []
        for _, r in df.iterrows():
            label = f"{r['citta']} — {r['indirizzo']} ({r['telefono']})"
            option_labels.append(label)
            options_map[label] = r

        st.markdown("**Seleziona il negozio:**")
        selected_label = st.selectbox(
            "Scegli un negozio",
            options=option_labels,
            index=0,
            label_visibility="collapsed",
        )
        chosen = options_map[selected_label]
        selected_id = int(chosen["id"])

        st.info(
            f"🎯 **{chosen['citta']} ({chosen['provincia']})** — {chosen['indirizzo']}  |  "
            f"📞 **Telefono:** {chosen['telefono']}"
        )

        nav1, nav2, _ = st.columns([1.2, 1.2, 3.6])
        nav1.link_button("🗺️ Apri in Google Maps", chosen["gmaps_url"], use_container_width=True)
        nav2.link_button("🚗 Apri in Waze", chosen["waze_url"], use_container_width=True)

        render_highlighted_map(None, None, df, selected_id)


if __name__ == "__main__":
    main()
