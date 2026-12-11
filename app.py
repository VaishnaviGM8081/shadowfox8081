from pathlib import Path

import pandas as pd
import streamlit as st

from triage import decide


st.title("Failed Delivery Triage")

try:
    csv_path = Path(__file__).parent / "p1_delivery_attempts.csv"
    attempts_df = pd.read_csv(csv_path)
    triage_df = decide(attempts_df)
    hubs = (
        attempts_df["hub"]
        .fillna("")
        .astype(str)
        .str.strip()
        .replace("", "UNKNOWN")
        .unique()
    )
except (OSError, pd.errors.ParserError, KeyError, ValueError) as error:
    st.error(f"Could not load or process the delivery attempts CSV: {error}")
    st.stop()
except Exception as error:
    st.error(f"An application error occurred: {error}")
    st.stop()

hub_options = ["All", *sorted(hubs)]
selected_hub = st.selectbox("Hub", hub_options)

filtered_df = (
    triage_df if selected_hub == "All" else triage_df[triage_df["hub"] == selected_hub]
)

metric_columns = st.columns(3)
for column, decision in zip(
    metric_columns,
    ("retry tomorrow", "return to seller", "escalate to support"),
):
    column.metric(decision, int(filtered_df["decision"].eq(decision).sum()))

st.dataframe(filtered_df, use_container_width=True, hide_index=True)
