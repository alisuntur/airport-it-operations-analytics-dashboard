"""Airport IT Ticket Analytics Dashboard entry point."""

from pathlib import Path

import streamlit as st

from dashboard.data import DataValidationError, apply_filters, load_data
from dashboard.pages import (
    render_department_terminal,
    render_overview,
    render_sla_analysis,
)
from dashboard.ui import inject_styles, render_footer, render_sidebar_filters

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "airport_it_tickets_10000.csv"

st.set_page_config(
    page_title="Airport IT Control Desk",
    page_icon="A1",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "Airport IT ticket dashboard built with synthetic data."
        )
    },
)

inject_styles()


@st.cache_data(show_spinner=False)
def get_ticket_data():
    # Streamlit her filtre değişiminde dosyayı baştan çalıştırdığı için
    # CSV'yi tekrar tekrar okumamak adına veriyi cache içinde tutuyorum.
    return load_data(DATA_PATH)


try:
    tickets = get_ticket_data()
except DataValidationError as exc:
    st.error(
        "The ticket data could not be loaded / Ticket verisi yüklenemedi\n\n"
        f"`{exc}`"
    )
    st.stop()

selected_filters = render_sidebar_filters(tickets)
# Filtreyi sayfa seçilmeden önce uyguladığım için üç sayfa da aynı veri
# kümesini kullanıyor ve sayfa geçişlerinde sonuçlar tutarlı kalıyor.
filtered_tickets = apply_filters(tickets, selected_filters)

pages = [
    st.Page(
        lambda: render_overview(filtered_tickets),
        title="Operations Overview / Operasyon",
        icon=":material/space_dashboard:",
        url_path="operations",
        default=True,
    ),
    st.Page(
        lambda: render_sla_analysis(filtered_tickets),
        title="SLA & Service / SLA ve Hizmet",
        icon=":material/timer:",
        url_path="sla-resolution",
    ),
    st.Page(
        lambda: render_department_terminal(filtered_tickets),
        title="Assets & Impact / Varlık ve Etki",
        icon=":material/hub:",
        url_path="department-terminal",
    ),
]

navigation = st.navigation(pages, position="sidebar", expanded=True)
navigation.run()
render_footer()
