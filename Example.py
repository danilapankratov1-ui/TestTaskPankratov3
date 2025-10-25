import streamlit as st
import pandas as pd
import numpy as np
from io import StringIO
import os

# --- Configuration ---
st.set_page_config(
    page_title="CSV Explorer",
    page_icon="📊",
    layout="wide"
)

# --- Session State Initialization ---
if 'df' not in st.session_state:
    st.session_state.df = None
if 'filtered_df' not in st.session_state:
    st.session_state.filtered_df = None
if 'filename' not in st.session_state:
    st.session_state.filename = None

# --- Helper Functions ---
@st.cache_data
def load_csv(_file_content, nrows=None):
    """Load CSV from string content."""
    return pd.read_csv(StringIO(_file_content), nrows=nrows)

def apply_filters(df, filters):
    """Apply filters to dataframe."""
    filtered = df.copy()
    for col, val in filters.items():
        if val:
            if df[col].dtype == 'object':
                filtered = filtered[filtered[col].astype(str).str.contains(val, na=False, case=False)]
            else:
                try:
                    # Attempt numeric comparison if possible
                    num_val = float(val)
                    filtered = filtered[filtered[col] == num_val]
                except ValueError:
                    # Fallback to string contains for non-numeric
                    filtered = filtered[filtered[col].astype(str).str.contains(val, na=False, case=False)]
    return filtered

# --- Main App ---
st.title("📊 CSV Explorer")
st.markdown("**Upload, search, and explore large CSV files.**")

# --- File Uploader ---
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None:
    # Load file content
    stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
    file_content = stringio.read()

    # Load DataFrame
    try:
        # Initial load with a sample to get column info quickly
        df_sample = load_csv(file_content, nrows=1000)
        total_rows = len(load_csv(file_content)) # Get total rows without caching the full DF

        if st.session_state.filename != uploaded_file.name:
            st.session_state.df = load_csv(file_content) # Load full DF on first access
            st.session_state.filename = uploaded_file.name
            st.session_state.filters = {col: "" for col in st.session_state.df.columns}
            st.rerun()

        df = st.session_state.df
        st.success(f"Loaded {total_rows:,} rows from '{uploaded_file.name}'")

        # --- Search Filters ---
        st.subheader("🔍 Search")
        cols = st.columns(len(df.columns))
        filters = st.session_state.filters.copy()

        for i, col in enumerate(df.columns):
            with cols[i % len(cols)]:
                filters[col] = st.text_input(f"Search {col}:", value=filters[col], key=f"filter_{col}")

        if filters != st.session_state.filters:
            st.session_state.filters = filters
            # Apply filters only when they change
            st.session_state.filtered_df = apply_filters(df, filters)

        # Display filtered results
        display_df = st.session_state.filtered_df if st.session_state.filtered_df is not None else df

        st.subheader(f"📋 Data Preview ({len(display_df):,} rows matching)")
        st.dataframe(display_df, use_container_width=True, height=600)

    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV file is empty.")
    except Exception as e:
        st.error(f"An error occurred while loading the file: {e}")

else:
    st.info("Please upload a CSV file to get started.")