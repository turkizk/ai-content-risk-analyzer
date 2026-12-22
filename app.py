import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("ANALYZER_API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="AI Content Risk Analyzer", page_icon="🛡️")
st.title("🛡️ AI Content Risk Analyzer")
st.caption("Local-first screening with API review for potentially risky content.")

note = st.text_area("Text / note", placeholder="Enter a sample note...")
address = st.text_area("Address (optional)", placeholder="Enter an address description...")
items_raw = st.text_area(
    "Item descriptions (optional)",
    placeholder="Enter one item description per line.",
)

if st.button("Analyze content", type="primary"):
    if not any([note.strip(), address.strip(), items_raw.strip()]):
        st.warning("Enter at least one text field.")
    else:
        payload = {
            "note": note,
            "address": address,
            "item_descriptions": [line.strip() for line in items_raw.splitlines() if line.strip()],
        }
        try:
            with st.spinner("Analyzing..."):
                response = requests.post(f"{API_URL}/analyze", json=payload, timeout=30)
            if response.ok:
                result = response.json()
                risk = result.get("risk", "UNKNOWN")
                if risk == "HIGH":
                    st.error(f"Risk: {risk}")
                elif risk == "MEDIUM":
                    st.warning(f"Risk: {risk}")
                else:
                    st.success(f"Risk: {risk}")
                st.json(result)
            else:
                st.error(f"API error ({response.status_code}): {response.text}")
        except requests.RequestException as exc:
            st.error(f"Could not connect to the analysis API: {exc}")

st.divider()
st.caption("Demo only. Do not enter real personal, customer, or confidential data.")
