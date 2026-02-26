import streamlit as st
from geopy.distance import geodesic

def render_hospital_finder(df_raw, sub_text):
    st.markdown('<div class="card-header" style="font-size: 2.5rem; margin-bottom: 20px;">Precision Facility Finder</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    search_mode = st.radio("Search Context", ["Coordinates (GPS)", "District Name", "Pincode"], horizontal=True)

    if search_mode == "Coordinates (GPS)":
        col1, col2, col3 = st.columns(3)
        with col1: lat = st.number_input("Latitude", value=28.6139, format="%.4f")
        with col2: lon = st.number_input("Longitude", value=77.2090, format="%.4f")
        with col3: radius = st.number_input("Search Radius (km)", value=50, min_value=1, max_value=500)
        
        if st.button("Query Nearby Facilities", use_container_width=True):
            user_loc = (lat, lon)
            def calculate_dist(row):
                try: return geodesic(user_loc, (row["lat"], row["lon"])).km
                except: return float("inf")
            df_search = df_raw.copy()
            df_search["distance"] = df_search.apply(calculate_dist, axis=1)
            results = df_search[df_search["distance"] <= radius].sort_values("distance")
            if len(results) == 0:
                st.warning("No facilities located within the specified radius.")
            else:
                st.success(f"Located {len(results)} facilities within {radius} km.")
                st.markdown("### Strategic Facility List")
                for _, row in results.head(10).iterrows():
                    with st.expander(f"{row.get('Hospital_Name', 'Unnamed')} ({row['distance']:.1f} km)"):
                        st.markdown(f"**District:** {row.get('District', 'N/A')}")
                        st.markdown(f"**Category:** {row.get('Hospital_Category', 'N/A')}")
                        st.markdown(f"**Beds:** {row.get('Total_Num_Beds', 'N/A')}")
                        st.markdown(f"**Specialties:** {row.get('Specialties', 'N/A')}")
                st.markdown("### Complete Result Matrix")
                st.dataframe(results, use_container_width=True)
                st.download_button("Download Search Results (CSV)", results.to_csv(index=False), "hospital_search.csv", "text/csv")

    elif search_mode == "District Name":
        district_query = st.text_input("Enter District Keyword (e.g., Pune, Lucknow)")
        if district_query:
            matches = df_raw[df_raw["District"].str.contains(district_query, case=False, na=False)]
            if len(matches) == 0:
                st.warning("No matching districts found in the registry.")
            else:
                st.success(f"Found {len(matches)} facilities in {district_query}")
                st.dataframe(matches, use_container_width=True)
                st.download_button("Download District Data (CSV)", matches.to_csv(index=False), "district_search.csv", "text/csv")

    elif search_mode == "Pincode":
        pincode_query = st.text_input("Enter 6-Digit Pincode")
        if pincode_query:
            matches = df_raw[df_raw["Pincode"].astype(str).str.contains(str(pincode_query), na=False)]
            if len(matches) == 0:
                st.warning("No facilities registered under this Pincode.")
            else:
                st.success(f"Found {len(matches)} facilities matching Pincode {pincode_query}")
                st.dataframe(matches, use_container_width=True)
                st.download_button("Download Pincode Data (CSV)", matches.to_csv(index=False), "pincode_search.csv", "text/csv")

    st.markdown('</div>', unsafe_allow_html=True)
