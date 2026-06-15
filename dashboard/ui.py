"""Reusable Streamlit user-interface components."""

from __future__ import annotations

from datetime import date
from html import escape
from typing import Iterable

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.data import FilterSelection, KPIValues

CSS = """
<style>
:root {
  --navy: #102a43;
  --ink: #183b56;
  --muted: #6b7c93;
  --ice: #d9f0f7;
  --cyan: #2aa7c9;
  --orange: #f28c28;
  --paper: #ffffff;
  --line: #d9e2ec;
}

.stApp {
  background:
    radial-gradient(circle at 92% 4%, rgba(42, 167, 201, 0.12), transparent 25rem),
    linear-gradient(180deg, #f4f9fc 0%, #edf4f8 100%);
  color: var(--ink);
}

[data-testid="stHeader"] {
  background: rgba(244, 249, 252, 0.8);
  backdrop-filter: blur(12px);
}

[data-testid="stSidebar"] {
  background:
    linear-gradient(165deg, rgba(16, 42, 67, 0.99), rgba(24, 59, 86, 0.98)),
    repeating-linear-gradient(90deg, transparent 0 24px, rgba(255,255,255,.025) 24px 25px);
  border-right: 1px solid rgba(217, 240, 247, 0.16);
}

[data-testid="stSidebar"] * {
  color: #f4f9fc;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #bed5e4 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(217, 240, 247, 0.22);
}

[data-testid="stSidebar"] hr {
  border-color: rgba(217, 240, 247, 0.16);
}

[data-testid="stNavigation"] {
  background: rgba(255,255,255,.72);
  border: 1px solid rgba(217, 226, 236, .9);
  border-radius: 16px;
  padding: 6px;
  box-shadow: 0 10px 30px rgba(16,42,67,.06);
}

.block-container {
  max-width: 1440px;
  padding-top: 1.35rem;
  padding-bottom: 2rem;
}

h1, h2, h3, p, div, label {
  font-family: Bahnschrift, "Trebuchet MS", sans-serif;
}

.airport-mark {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 2px 0 22px;
}

.airport-mark__icon {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  color: #102a43 !important;
  background: #f28c28;
  border-radius: 13px 13px 13px 4px;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: -1px;
}

.airport-mark__eyebrow {
  color: #8fcfe1 !important;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.8px;
  text-transform: uppercase;
}

.airport-mark__title {
  color: #ffffff !important;
  font-size: 17px;
  font-weight: 700;
  line-height: 1.1;
}

.filter-heading {
  color: #ffffff !important;
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
  margin: 4px 0 2px;
}

.page-hero {
  position: relative;
  overflow: hidden;
  padding: 26px 30px;
  margin: 4px 0 22px;
  color: #ffffff;
  background:
    linear-gradient(110deg, rgba(16,42,67,.98), rgba(24,59,86,.94)),
    repeating-linear-gradient(90deg, transparent 0 42px, rgba(255,255,255,.02) 42px 43px);
  border-radius: 24px 24px 24px 7px;
  box-shadow: 0 18px 45px rgba(16,42,67,.16);
}

.page-hero::after {
  content: "";
  position: absolute;
  right: -45px;
  top: -70px;
  width: 240px;
  height: 240px;
  border: 1px solid rgba(217,240,247,.25);
  border-radius: 50%;
  box-shadow: 0 0 0 30px rgba(217,240,247,.04), 0 0 0 65px rgba(217,240,247,.03);
}

.page-hero__eyebrow {
  color: #8fcfe1;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.page-hero h1 {
  position: relative;
  z-index: 1;
  margin: 7px 0 5px;
  color: #ffffff;
  font-size: clamp(28px, 4vw, 46px);
  line-height: 1.05;
  letter-spacing: -1.2px;
}

.page-hero p {
  position: relative;
  z-index: 1;
  max-width: 760px;
  margin: 0;
  color: #c9dde8;
  font-size: 14px;
}

.page-hero__signal {
  display: inline-block;
  width: 8px;
  height: 8px;
  margin-right: 7px;
  background: #35d09f;
  border-radius: 50%;
  box-shadow: 0 0 0 5px rgba(53,208,159,.13);
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
  margin: 0 0 18px;
}

.metric-card {
  position: relative;
  overflow: hidden;
  min-height: 124px;
  padding: 18px 18px 15px;
  background: rgba(255,255,255,.94);
  border: 1px solid rgba(217,226,236,.95);
  border-radius: 18px 18px 18px 5px;
  box-shadow: 0 10px 28px rgba(16,42,67,.07);
}

.metric-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: var(--accent, #2aa7c9);
}

.metric-card__label {
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: .7px;
  line-height: 1.25;
  text-transform: uppercase;
}

.metric-card__value {
  margin-top: 13px;
  color: var(--navy);
  font-size: 31px;
  font-weight: 750;
  line-height: 1;
  letter-spacing: -1px;
}

.metric-card__note {
  margin-top: 8px;
  color: #829ab1;
  font-size: 11px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(255,255,255,.92);
  border-color: rgba(217,226,236,.95) !important;
  border-radius: 20px 20px 20px 6px !important;
  box-shadow: 0 10px 28px rgba(16,42,67,.06);
}

.chart-kicker {
  color: var(--orange);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.5px;
  text-transform: uppercase;
}

.chart-title {
  margin: 2px 0 0;
  color: var(--navy);
  font-size: 17px;
  font-weight: 750;
}

.insight-strip {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0 0 18px;
  padding: 13px 16px;
  color: #244e68;
  background: linear-gradient(90deg, rgba(217,240,247,.9), rgba(255,255,255,.84));
  border-left: 4px solid var(--orange);
  border-radius: 4px 14px 14px 4px;
  font-size: 13px;
}

.empty-state {
  display: grid;
  place-items: center;
  min-height: 270px;
  padding: 28px;
  color: var(--muted);
  background: repeating-linear-gradient(135deg, #f7fafc 0 12px, #f2f7fa 12px 24px);
  border: 1px dashed #b8cad6;
  border-radius: 15px;
  text-align: center;
}

.empty-state strong {
  display: block;
  margin-bottom: 5px;
  color: var(--navy);
  font-size: 16px;
}

.dashboard-footer {
  margin-top: 28px;
  padding: 16px 0 4px;
  color: #829ab1;
  border-top: 1px solid #d9e2ec;
  font-size: 11px;
  text-align: center;
}

@media (max-width: 680px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  .page-hero { padding: 22px 20px; border-radius: 19px 19px 19px 6px; }
  .metric-grid { grid-template-columns: repeat(2, minmax(130px, 1fr)); }
  .metric-card { min-height: 112px; padding: 16px 14px 13px; }
  .metric-card__value { font-size: 26px; }
}
</style>
"""


def inject_styles() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def render_sidebar_filters(frame: pd.DataFrame) -> FilterSelection:
    """Render persistent dashboard-wide filters and return their values."""

    min_date = frame["opened_date"].min().date()
    max_date = frame["opened_date"].max().date()

    with st.sidebar:
        st.markdown(
            """
            <div class="airport-mark">
              <div class="airport-mark__icon">A1</div>
              <div>
                <div class="airport-mark__eyebrow">Airport Systems</div>
                <div class="airport-mark__title">IT Control Desk</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="filter-heading">Filters / Filtreler</div>',
            unsafe_allow_html=True,
        )
        st.caption("Selections apply to every page / Seçimler tüm sayfalara uygulanır")

        date_value = st.date_input(
            "Opened date / Açılış tarihi",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="global_date_range",
            format="DD.MM.YYYY",
        )
        start_date, end_date = _normalize_date_range(
            date_value, fallback_start=min_date, fallback_end=max_date
        )

        terminals = _multiselect(
            "Terminal",
            sorted(frame["terminal_name"].dropna().unique().tolist()),
            "global_terminals",
        )
        departments = _multiselect(
            "Department / Departman",
            sorted(frame["department"].dropna().unique().tolist()),
            "global_departments",
        )
        priorities = _multiselect(
            "Priority / Öncelik",
            _ordered_options(
                frame["priority"], ["Critical", "High", "Medium", "Low"]
            ),
            "global_priorities",
        )
        statuses = _multiselect(
            "Status / Durum",
            _ordered_options(
                frame["status"], ["Open", "In Progress", "Pending", "Closed"]
            ),
            "global_statuses",
        )

        with st.expander("Advanced filters / Gelişmiş filtreler"):
            categories = _multiselect(
                "Category / Kategori",
                sorted(frame["category"].dropna().unique().tolist()),
                "global_categories",
            )
            zones = _multiselect(
                "Zone / Bölge",
                sorted(frame["zone"].dropna().unique().tolist()),
                "global_zones",
            )
            shifts = _multiselect(
                "Shift / Vardiya",
                _ordered_options(frame["shift"], ["Morning", "Evening", "Night"]),
                "global_shifts",
            )
            seasons = _multiselect(
                "Season / Sezon",
                _ordered_options(frame["season"], ["Peak", "Shoulder", "Low"]),
                "global_seasons",
            )
            vendors = _multiselect(
                "Vendor / Tedarikçi",
                sorted(frame["vendor"].dropna().unique().tolist()),
                "global_vendors",
            )

        st.divider()
        active_groups = sum(
            bool(values)
            for values in (
                terminals,
                departments,
                priorities,
                statuses,
                categories,
                zones,
                shifts,
                seasons,
                vendors,
            )
        )
        st.caption(
            f"{active_groups} categorical filter groups active / "
            f"{active_groups} kategorik filtre grubu aktif"
        )

    return FilterSelection(
        start_date=start_date,
        end_date=end_date,
        terminals=tuple(terminals),
        zones=tuple(zones),
        departments=tuple(departments),
        categories=tuple(categories),
        priorities=tuple(priorities),
        statuses=tuple(statuses),
        shifts=tuple(shifts),
        seasons=tuple(seasons),
        vendors=tuple(vendors),
    )


def _multiselect(label: str, options: list[str], key: str) -> list[str]:
    return st.multiselect(
        label,
        options=options,
        default=[],
        key=key,
        placeholder="All / Tümü",
    )


def _ordered_options(series: pd.Series, preferred_order: list[str]) -> list[str]:
    available = set(series.dropna().tolist())
    ordered = [value for value in preferred_order if value in available]
    return ordered + sorted(available - set(ordered))


def _normalize_date_range(
    value: date | tuple[date, ...],
    *,
    fallback_start: date,
    fallback_end: date,
) -> tuple[date, date]:
    if isinstance(value, tuple):
        if len(value) == 2:
            return value[0], value[1]
        if len(value) == 1:
            return value[0], value[0]
        return fallback_start, fallback_end
    return value, value


def render_page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <section class="page-hero">
          <div class="page-hero__eyebrow">
            <span class="page-hero__signal"></span>{escape(eyebrow)}
          </div>
          <h1>{escape(title)}</h1>
          <p>{escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(cards: Iterable[tuple[str, str, str, str]]) -> None:
    """Render label, value, note, accent tuples in a responsive grid."""

    card_html = []
    for label, value, note, accent in cards:
        card_html.append(
            (
                f'<article class="metric-card" style="--accent:{escape(accent)}">'
                f'<div class="metric-card__label">{escape(label)}</div>'
                f'<div class="metric-card__value">{escape(value)}</div>'
                f'<div class="metric-card__note">{escape(note)}</div>'
                "</article>"
            )
        )
    # st.html kullanınca kart yapısı Markdown tarafından kod bloğu olarak
    # yorumlanmadan doğrudan HTML olarak gösteriliyor.
    st.html('<section class="metric-grid">' + "".join(card_html) + "</section>")


def overview_cards(kpis: KPIValues) -> list[tuple[str, str, str, str]]:
    return [
        (
            "Total Tickets / Toplam",
            f"{kpis.total_tickets:,}",
            "Tickets in this view / Bu görünümdeki ticketlar",
            "#2AA7C9",
        ),
        (
            "Active Tickets / Aktif",
            f"{kpis.active_tickets:,}",
            "Not yet closed / Henüz kapanmayan",
            "#F28C28",
        ),
        (
            "SLA Compliance / Başarı",
            _format_percentage(kpis.sla_compliance_pct),
            "Closed tickets only / Yalnız kapalı",
            "#28A87D",
        ),
        (
            "Avg. Resolution / Ort. Çözüm",
            _format_hours(kpis.average_resolution_hours),
            "Closed tickets only / Yalnız kapalı",
            "#102A43",
        ),
        (
            "First Response / İlk Yanıt",
            _format_percentage(kpis.first_response_compliance_pct),
            "Within response target / Hedef içinde",
            "#8B6FB1",
        ),
        (
            "Critical Tickets / Kritik",
            f"{kpis.critical_tickets:,}",
            "Critical priority / Kritik öncelik",
            "#E35D5D",
        ),
    ]


def render_insight(text: str) -> None:
    st.markdown(
        f'<div class="insight-strip"><strong>NOTE / NOT</strong> {escape(text)}</div>',
        unsafe_allow_html=True,
    )


def render_chart(
    figure: go.Figure | None,
    *,
    kicker: str,
    title: str,
    key: str,
    empty_message: str = "No records match the current filters / Filtrelerle eşleşen kayıt yok",
) -> None:
    with st.container(border=True):
        st.markdown(
            f"""
            <div class="chart-kicker">{escape(kicker)}</div>
            <div class="chart-title">{escape(title)}</div>
            """,
            unsafe_allow_html=True,
        )
        if figure is None:
            render_empty_state(empty_message)
        else:
            st.plotly_chart(
                figure,
                width="stretch",
                key=key,
                config={
                    "displaylogo": False,
                    "modeBarButtonsToRemove": [
                        "lasso2d",
                        "select2d",
                        "zoomIn2d",
                        "zoomOut2d",
                    ],
                },
            )


def render_empty_state(message: str) -> None:
    st.markdown(
        f"""
        <div class="empty-state">
          <div>
            <strong>No data / Veri yok</strong>
            {escape(message)}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_ticket_table(frame: pd.DataFrame, *, key: str) -> None:
    # Ana tabloda 53 kolon var. Detay ekranında okunabilirliği korumak için
    # analiz sırasında en sık ihtiyaç duyulan kolonları seçiyorum.
    columns = [
        "ticket_id",
        "opened_datetime",
        "terminal_name",
        "zone",
        "department",
        "category",
        "subcategory",
        "priority",
        "status",
        "assigned_team",
        "first_response_minutes",
        "resolution_hours",
        "sla_status",
        "asset_type",
        "vendor",
        "root_cause",
        "escalated",
        "flights_affected",
        "cost_estimate_eur",
    ]
    display = (
        frame.loc[:, columns]
        .sort_values("opened_datetime", ascending=False)
        .copy()
    )

    if display.empty:
        render_empty_state(
            "No ticket details to display / Gösterilecek ticket detayı yok"
        )
        return

    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        height=390,
        key=key,
        column_config={
            "ticket_id": st.column_config.TextColumn("Ticket ID"),
            "opened_datetime": st.column_config.DatetimeColumn(
                "Opened / Açılış", format="DD.MM.YYYY HH:mm"
            ),
            "terminal_name": st.column_config.TextColumn("Terminal"),
            "zone": st.column_config.TextColumn("Zone / Bölge"),
            "department": st.column_config.TextColumn("Department / Departman"),
            "category": st.column_config.TextColumn("Category / Kategori"),
            "subcategory": st.column_config.TextColumn("Subcategory / Alt Kategori"),
            "priority": st.column_config.TextColumn("Priority / Öncelik"),
            "status": st.column_config.TextColumn("Status / Durum"),
            "assigned_team": st.column_config.TextColumn("Assigned Team / IT Ekibi"),
            "first_response_minutes": st.column_config.NumberColumn(
                "First Response / İlk Yanıt", format="%.1f min"
            ),
            "resolution_hours": st.column_config.NumberColumn(
                "Resolution Hours / Çözüm Saati", format="%.2f h"
            ),
            "sla_status": st.column_config.TextColumn("SLA Status / SLA Durumu"),
            "asset_type": st.column_config.TextColumn("Asset / Varlık"),
            "vendor": st.column_config.TextColumn("Vendor / Tedarikçi"),
            "root_cause": st.column_config.TextColumn("Root Cause / Kök Neden"),
            "escalated": st.column_config.TextColumn("Escalated / Eskale"),
            "flights_affected": st.column_config.NumberColumn(
                "Flights / Uçuş", format="%d"
            ),
            "cost_estimate_eur": st.column_config.NumberColumn(
                "Estimated Cost / Tahmini Maliyet", format="€ %.2f"
            ),
        },
    )


def render_footer() -> None:
    st.markdown(
        """
        <footer class="dashboard-footer">
          Portfolio project built with synthetic data /
          Sentetik veriyle hazırlanmış portföy projesi
        </footer>
        """,
        unsafe_allow_html=True,
    )


def _format_percentage(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.1f}%"


def _format_hours(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.1f} h"
