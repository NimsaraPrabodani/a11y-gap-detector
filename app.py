import tempfile
import pandas as pd
import streamlit as st
from detector.pipeline import scan

st.set_page_config(page_title="Accessibility Gap Detector", layout="wide")
st.title("AI-Powered Interface Accessibility Gap Detector")

mode = st.radio("Input", ["URL", "HTML file"], horizontal=True)
source = None
if mode == "URL":
    source = st.text_input("Page URL", "https://")
else:
    up = st.file_uploader("HTML file", type=["html", "htm"])
    if up:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
        tmp.write(up.read()); tmp.close()
        source = tmp.name

if st.button("Scan", type="primary") and source:
    with st.spinner("Rendering and checking the page..."):
        st.session_state["res"] = scan(source)

res = st.session_state.get("res")
if res:
    c1, c2 = st.columns([1, 3])
    c1.metric("Overall score", f"{res.overall}", f"Grade {res.grade}", delta_color="off")
    with c2:
        cols = st.columns(len(res.categories) or 1)
        for col, (cat, s) in zip(cols, res.categories.items()):
            col.metric(cat.capitalize(), f"{s:.0f}")

    st.subheader("Issues")
    st.dataframe(pd.DataFrame([{
        "#": i.number, "Severity": i.severity, "Status": i.status, "Category": i.category,
        "Rule": i.rule, "WCAG": i.wcag, "Problem": i.message, "Source": i.source,
    } for i in res.issues]), use_container_width=True, hide_index=True)

    st.subheader("Issues marked on the page")
    st.image(res.screenshot, use_container_width=True)