import streamlit as st

def show_navbar(app_name="CTI Platform"):
    st.markdown(f"""
    <style>
    .topbar {{display:flex; justify-content:space-between; align-items:center;}}
    .brand {{font-size:22px; font-weight:700;}}
    </style>
    <div class="topbar">
        <div class="brand">{app_name}</div>
        <div>
            <a href="#" style="margin-right:12px;">Docs</a>
            <a href="#" style="margin-right:12px;">About</a>
        </div>
    </div>
    """, unsafe_allow_html=True)
