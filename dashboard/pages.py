"""Streamlit page renderers for the enriched analytics experience."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard import charts
from dashboard.data import calculate_kpis
from dashboard.ui import (
    overview_cards,
    render_chart,
    render_insight,
    render_kpi_cards,
    render_page_header,
    render_ticket_table,
)


def render_overview(frame: pd.DataFrame) -> None:
    render_page_header(
        "General view / Genel görünüm",
        "IT Operations Overview / IT Operasyon Özeti",
        (
            "See how ticket volume changes over time, which issues occur most often "
            "and when critical incidents are reported. / Ticket sayısının zaman "
            "içindeki değişimini, sık yaşanan sorunları ve kritik olayların hangi "
            "zamanlarda yoğunlaştığını inceleyin."
        ),
    )

    kpis = calculate_kpis(frame)
    render_kpi_cards(overview_cards(kpis))
    render_insight(_overview_insight(frame))

    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        render_chart(
            charts.monthly_ticket_trend(frame) if not frame.empty else None,
            kicker="Ticket volume / Ticket sayısı",
            title="Monthly Ticket Trend / Aylık Ticket Trendi",
            key="overview_monthly",
        )
    with right:
        render_chart(
            charts.status_distribution(frame) if not frame.empty else None,
            kicker="Current status / Güncel durum",
            title="Ticket Status Distribution / Ticket Durum Dağılımı",
            key="overview_status",
        )

    left, right = st.columns([1.45, 1], gap="medium")
    with left:
        render_chart(
            charts.tickets_by_category(frame) if not frame.empty else None,
            kicker="Common issues / Sık yaşanan sorunlar",
            title="Tickets by Category / Kategori Bazlı Ticketlar",
            key="overview_category",
        )
    with right:
        has_critical = frame["priority"].eq("Critical").any()
        render_chart(
            charts.critical_incidents_by_shift(frame) if has_critical else None,
            kicker="Critical tickets / Kritik ticketlar",
            title="Critical Incidents by Shift / Vardiya Bazlı Kritik Olaylar",
            key="overview_critical_shift",
            empty_message=(
                "No critical incidents in this selection / "
                "Bu seçimde kritik olay bulunmuyor"
            ),
        )


def render_sla_analysis(frame: pd.DataFrame) -> None:
    render_page_header(
        "Response and resolution / Yanıt ve çözüm",
        "SLA, Response & Root Cause / SLA, Yanıt ve Kök Neden",
        (
            "Review first-response times, SLA breaches, resolution times, root "
            "causes and escalated tickets together. / İlk yanıt sürelerini, SLA "
            "gecikmelerini, çözüm sürelerini, kök nedenleri ve eskale edilen "
            "ticketları birlikte inceleyin."
        ),
    )

    kpis = calculate_kpis(frame)
    render_kpi_cards(
        [
            (
                "SLA Compliance / SLA Başarı",
                _format_percentage(kpis.sla_compliance_pct),
                "Closed tickets only / Yalnız kapalı",
                "#28A87D",
            ),
            (
                "SLA Breached / SLA Geciken",
                f"{kpis.breached_tickets:,}",
                "Closed outside target / Hedef dışında",
                "#E35D5D",
            ),
            (
                "First Response / İlk Yanıt",
                _format_percentage(kpis.first_response_compliance_pct),
                "Target compliance / Hedef başarısı",
                "#2AA7C9",
            ),
            (
                "Avg. First Response / Ort. İlk Yanıt",
                _format_minutes(kpis.average_first_response_minutes),
                "All ticket statuses / Tüm ticketlar",
                "#102A43",
            ),
            (
                "Escalation Rate / Eskalasyon",
                _format_percentage(kpis.escalation_rate_pct),
                f"{kpis.escalated_tickets:,} escalated / eskale",
                "#F28C28",
            ),
            (
                "Reopened / Yeniden Açılan",
                f"{kpis.reopened_tickets:,}",
                "At least once / En az bir kez",
                "#8B6FB1",
            ),
        ]
    )
    render_insight(_service_insight(frame))

    # Filtre sonucu ilgili veri kalmadığında Plotly'ye boş tablo göndermek
    # yerine kullanıcıya açıklayıcı bir boş durum gösteriyorum.
    breached_exists = frame["sla_status"].eq("Breached").any()
    resolved_exists = (
        frame["status"].eq("Closed") & frame["resolution_hours"].notna()
    ).any()

    left, right = st.columns(2, gap="medium")
    with left:
        render_chart(
            charts.sla_breaches_by_category(frame) if breached_exists else None,
            kicker="Late resolutions / Geciken çözümler",
            title="SLA Breaches by Category / Kategori Bazlı SLA Gecikmeleri",
            key="service_sla_category",
            empty_message=(
                "No SLA breaches in this selection / "
                "Bu seçimde SLA gecikmesi bulunmuyor"
            ),
        )
    with right:
        render_chart(
            charts.resolution_by_department(frame) if resolved_exists else None,
            kicker="Department comparison / Departman karşılaştırması",
            title=(
                "Resolution Time by Department / "
                "Departman Bazlı Çözüm Süresi"
            ),
            key="service_department_resolution",
            empty_message=(
                "No resolved tickets in this selection / "
                "Bu seçimde çözülmüş ticket bulunmuyor"
            ),
        )

    left, right = st.columns(2, gap="medium")
    with left:
        render_chart(
            charts.first_response_by_team(frame) if not frame.empty else None,
            kicker="First response / İlk yanıt",
            title="First Response by IT Team / IT Ekibi İlk Yanıt Performansı",
            key="service_first_response",
        )
    with right:
        render_chart(
            charts.root_cause_distribution(frame) if resolved_exists else None,
            kicker="Why issues happen / Sorun nedenleri",
            title="Root Cause Distribution / Kök Neden Dağılımı",
            key="service_root_cause",
        )

    render_chart(
        charts.escalation_by_level(frame)
        if frame["escalated"].eq("Yes").any()
        else None,
        kicker="Escalated tickets / Eskale ticketlar",
        title="Escalations by Level & Priority / Seviye ve Önceliğe Göre Eskalasyon",
        key="service_escalation",
        empty_message=(
            "No escalated tickets in this selection / "
            "Bu seçimde eskale ticket bulunmuyor"
        ),
    )

    _render_detail_section(frame, "service_ticket_table")


def render_department_terminal(frame: pd.DataFrame) -> None:
    render_page_header(
        "Assets and operations / Varlıklar ve operasyon",
        "Assets & Operational Impact / Varlıklar ve Operasyonel Etki",
        (
            "Compare terminal workload, passenger traffic, asset age and vendor "
            "results with resolution time and operational impact. / Terminal iş "
            "yükünü, yolcu trafiğini, varlık yaşını ve vendor sonuçlarını çözüm "
            "süresi ve operasyonel etkiyle karşılaştırın."
        ),
    )

    kpis = calculate_kpis(frame)
    render_kpi_cards(
        [
            (
                "Impacted Users / Etkilenen Kullanıcı",
                f"{kpis.impacted_users:,}",
                "Cumulative ticket impact / Toplam etki",
                "#2AA7C9",
            ),
            (
                "Flights Affected / Etkilenen Uçuş",
                f"{kpis.flights_affected:,}",
                "Operational disruption / Operasyon kesintisi",
                "#E35D5D",
            ),
            (
                "Passenger Delay / Yolcu Gecikmesi",
                _format_delay(kpis.passenger_delay_minutes),
                "Cumulative delay / Toplam gecikme",
                "#F28C28",
            ),
            (
                "Estimated Cost / Tahmini Maliyet",
                _format_currency(kpis.estimated_cost_eur),
                "Synthetic cost estimate / Sentetik tahmin",
                "#102A43",
            ),
            (
                "Customer Satisfaction / Memnuniyet",
                _format_rating(kpis.average_customer_satisfaction),
                "Closed tickets / Kapalı ticketlar",
                "#28A87D",
            ),
        ]
    )
    render_insight(_impact_insight(frame))

    render_chart(
        charts.terminal_workload_matrix(frame) if not frame.empty else None,
        kicker="Terminal workload / Terminal iş yükü",
        title="Terminal × Department Workload / Terminal × Departman İş Yükü",
        key="impact_terminal_matrix",
    )

    resolved_exists = (
        frame["status"].eq("Closed") & frame["resolution_hours"].notna()
    ).any()
    left, right = st.columns(2, gap="medium")
    with left:
        render_chart(
            charts.passenger_volume_vs_resolution(frame)
            if resolved_exists
            else None,
            kicker="Passenger traffic / Yolcu trafiği",
            title=(
                "Passenger Volume vs Resolution Time / "
                "Yolcu Yoğunluğu ve Çözüm Süresi"
            ),
            key="impact_passenger_resolution",
        )
    with right:
        render_chart(
            charts.asset_age_vs_resolution(frame) if resolved_exists else None,
            kicker="Asset age / Varlık yaşı",
            title=(
                "Asset Age vs Resolution Time / "
                "Varlık Yaşı ve Çözüm Süresi"
            ),
            key="impact_asset_resolution",
        )

    left, right = st.columns([1, 1.15], gap="medium")
    with left:
        render_chart(
            charts.vendor_performance(frame) if resolved_exists else None,
            kicker="Vendor comparison / Vendor karşılaştırması",
            title="Vendor Performance / Vendor Performansı",
            key="impact_vendor",
        )
    with right:
        render_chart(
            charts.operational_impact_by_category(frame)
            if not frame.empty
            else None,
            kicker="Operational impact / Operasyonel etki",
            title="Operational Impact by Category / Kategori Bazlı Operasyonel Etki",
            key="impact_category",
        )

    _render_detail_section(frame, "impact_ticket_table")


def _render_detail_section(frame: pd.DataFrame, key: str) -> None:
    with st.container(border=True):
        st.markdown(
            """
            <div class="chart-kicker">Operational detail / Operasyon detayı</div>
            <div class="chart-title">Filtered Ticket Register / Filtrelenmiş Ticket Listesi</div>
            """,
            unsafe_allow_html=True,
        )
        render_ticket_table(frame, key=key)


def _overview_insight(frame: pd.DataFrame) -> str:
    if frame.empty:
        return (
            "No tickets match the selected filters. / "
            "Seçilen filtrelere uygun ticket bulunamadı."
        )
    monthly = frame.groupby("month_name", sort=False).size()
    busiest_month = monthly.idxmax()
    top_category = frame["category"].value_counts().idxmax()
    return (
        f"The most tickets were opened in {busiest_month}. The most common category "
        f"is {top_category}. / En fazla ticket {busiest_month} ayında açıldı. "
        f"En sık görülen kategori {top_category}."
    )


def _service_insight(frame: pd.DataFrame) -> str:
    breached = frame.loc[frame["sla_status"].eq("Breached")]
    if breached.empty:
        return (
            "There are no SLA breaches in the selected records. / "
            "Seçilen kayıtlarda SLA gecikmesi bulunmuyor."
        )
    top_category = breached["category"].value_counts().idxmax()
    escalation_rate = frame["escalated"].eq("Yes").mean() * 100
    return (
        f"{top_category} has the highest number of SLA breaches. "
        f"{escalation_rate:.1f}% of tickets were escalated. / En fazla SLA "
        f"gecikmesi {top_category} kategorisinde. Ticketların "
        f"%{escalation_rate:.1f} kadarı eskale edildi."
    )


def _impact_insight(frame: pd.DataFrame) -> str:
    closed = frame.loc[frame["resolution_hours"].notna()]
    if closed.empty:
        return (
            "There are no resolved tickets in the selected records. / "
            "Seçilen kayıtlarda çözülmüş ticket bulunmuyor."
        )
    # Bu değerler yalnız ilişkiyi özetler; tek başına neden-sonuç anlamına
    # gelmediği için README'de de korelasyon olarak yorumlanıyor.
    passenger_corr = closed["passenger_volume_day"].corr(
        closed["resolution_hours"]
    )
    asset_corr = closed["asset_age_months"].corr(closed["resolution_hours"])
    return (
        f"Correlation with resolution time: passenger volume r={passenger_corr:.2f}, "
        f"asset age r={asset_corr:.2f}. / Çözüm süresiyle korelasyon: yolcu "
        f"yoğunluğu r={passenger_corr:.2f}, varlık yaşı r={asset_corr:.2f}."
    )


def _format_percentage(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.1f}%"


def _format_minutes(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.1f} min"


def _format_delay(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes:,} min"
    return f"{minutes / 60:,.1f} h"


def _format_currency(value: float) -> str:
    if value >= 1_000_000:
        return f"€{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"€{value / 1_000:.1f}K"
    return f"€{value:,.0f}"


def _format_rating(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.2f} / 5"
