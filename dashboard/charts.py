"""Plotly chart builders for the enriched dashboard."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

NAVY = "#102A43"
INK = "#183B56"
MUTED = "#6B7C93"
ICE = "#D9F0F7"
CYAN = "#2AA7C9"
ORANGE = "#F28C28"
CORAL = "#E35D5D"
GREEN = "#28A87D"
GOLD = "#E8B44F"
VIOLET = "#8B6FB1"
PAPER = "rgba(0,0,0,0)"

STATUS_COLORS = {
    "Closed": GREEN,
    "Open": ORANGE,
    "In Progress": CYAN,
    "Pending": GOLD,
}
PRIORITY_COLORS = {
    "Critical": CORAL,
    "High": ORANGE,
    "Medium": CYAN,
    "Low": "#8FA9BC",
}
SEASON_COLORS = {"Peak": ORANGE, "Shoulder": CYAN, "Low": "#8FA9BC"}
SHIFT_COLORS = {"Morning": CYAN, "Evening": ORANGE, "Night": NAVY}
TEAM_COLORS = [NAVY, CYAN, ORANGE, GREEN, GOLD, VIOLET, CORAL]


def _style_figure(
    figure: go.Figure, *, height: int = 360, show_legend: bool = False
) -> go.Figure:
    # Bütün grafiklerde aynı görünümü kullanmak için ortak ayarları tek
    # fonksiyonda topladım.
    figure.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=16, b=16),
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        font=dict(family="Bahnschrift, Trebuchet MS, sans-serif", color=INK),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title=None,
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#D9E2EC",
            font=dict(color=INK, family="Bahnschrift, sans-serif"),
        ),
    )
    figure.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#D9E2EC",
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED),
    )
    figure.update_yaxes(
        gridcolor="rgba(159, 179, 200, 0.22)",
        zeroline=False,
        linecolor="#D9E2EC",
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED),
    )
    return figure


def monthly_ticket_trend(frame: pd.DataFrame) -> go.Figure:
    # Grafik aylık ticket sayısını gösterirken tooltip içinde çözüm süresi ve
    # SLA gecikmesi de görülebilsin diye üç metriği birlikte hazırlıyorum.
    monthly = (
        frame.groupby(["month", "month_name", "season"], as_index=False)
        .agg(
            Tickets=("ticket_id", "size"),
            Average_Resolution=("resolution_hours", "mean"),
            SLA_Breaches=("sla_status", lambda values: values.eq("Breached").sum()),
        )
        .sort_values("month")
    )
    figure = px.bar(
        monthly,
        x="month_name",
        y="Tickets",
        color="season",
        color_discrete_map=SEASON_COLORS,
        text="Tickets",
        custom_data=["Average_Resolution", "SLA_Breaches"],
        category_orders={"month_name": monthly["month_name"].tolist()},
        labels={"month_name": "Month / Ay", "season": "Season / Sezon"},
    )
    figure.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>Tickets: %{y:,}"
            "<br>Avg. resolution: %{customdata[0]:.2f} h"
            "<br>SLA breaches: %{customdata[1]:,}<extra></extra>"
        ),
    )
    figure.update_xaxes(title=None)
    figure.update_yaxes(title="Tickets")
    return _style_figure(figure, height=360, show_legend=True)


def tickets_by_category(frame: pd.DataFrame) -> go.Figure:
    counts = (
        frame["category"]
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Tickets")
        .sort_values("Tickets")
    )
    figure = px.bar(
        counts,
        x="Tickets",
        y="Category",
        orientation="h",
        color="Tickets",
        color_continuous_scale=[ICE, CYAN, NAVY],
        text="Tickets",
    )
    figure.update_traces(
        textposition="outside",
        marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Tickets: %{x:,}<extra></extra>",
    )
    figure.update_coloraxes(showscale=False)
    figure.update_xaxes(title=None)
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=420)


def status_distribution(frame: pd.DataFrame) -> go.Figure:
    order = ["Closed", "Open", "In Progress", "Pending"]
    counts = (
        frame["status"]
        .value_counts()
        .reindex(order)
        .dropna()
        .rename_axis("Status")
        .reset_index(name="Tickets")
    )
    figure = px.pie(
        counts,
        names="Status",
        values="Tickets",
        hole=0.68,
        color="Status",
        color_discrete_map=STATUS_COLORS,
    )
    figure.update_traces(
        textinfo="percent",
        textposition="inside",
        hovertemplate="<b>%{label}</b><br>Tickets: %{value:,}<br>%{percent}<extra></extra>",
        marker=dict(line=dict(color="#FFFFFF", width=3)),
    )
    figure.add_annotation(
        text=f"<b>{len(frame):,}</b><br><span style='font-size:11px'>TICKETS</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(color=NAVY, size=20),
    )
    return _style_figure(figure, height=420, show_legend=True)


def sla_breaches_by_category(frame: pd.DataFrame) -> go.Figure:
    # Açık ticketların SLA sonucu henüz belli olmadığı için bu grafikte yalnız
    # sonuçlanmış ticketları kullanıyorum.
    closed = frame.loc[frame["sla_status"].isin(["Met", "Breached"])]
    summary = (
        closed.groupby("category", as_index=False)
        .agg(
            Tickets=("ticket_id", "size"),
            Breaches=("sla_status", lambda values: values.eq("Breached").sum()),
        )
        .assign(
            Breach_Rate=lambda data: data["Breaches"] / data["Tickets"] * 100
        )
        .sort_values("Breaches")
    )
    figure = px.bar(
        summary,
        x="Breaches",
        y="category",
        orientation="h",
        text="Breaches",
        color="Breach_Rate",
        color_continuous_scale=["#FCE8D5", ORANGE, CORAL],
        custom_data=["Breach_Rate", "Tickets"],
    )
    figure.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>Breaches: %{x:,}"
            "<br>Breach rate: %{customdata[0]:.1f}%"
            "<br>Closed tickets: %{customdata[1]:,}<extra></extra>"
        ),
    )
    figure.update_coloraxes(colorbar=dict(title="Breach %", thickness=10))
    figure.update_xaxes(title=None)
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=440)


def resolution_by_department(frame: pd.DataFrame) -> go.Figure:
    closed = frame.loc[
        frame["status"].eq("Closed") & frame["resolution_hours"].notna()
    ]
    averages = (
        closed.groupby("department", as_index=False)
        .agg(
            Average_Hours=("resolution_hours", "mean"),
            Tickets=("ticket_id", "size"),
            Criticality=("department_business_criticality", "first"),
        )
        .sort_values("Average_Hours")
    )
    figure = px.bar(
        averages,
        x="Average_Hours",
        y="department",
        orientation="h",
        color="Average_Hours",
        color_continuous_scale=[ICE, CYAN, NAVY],
        text_auto=".1f",
        custom_data=["Tickets", "Criticality"],
    )
    figure.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>Average: %{x:.2f} hours"
            "<br>Resolved tickets: %{customdata[0]:,}"
            "<br>Business criticality: %{customdata[1]}<extra></extra>"
        ),
    )
    figure.update_coloraxes(showscale=False)
    figure.update_xaxes(title="Hours / Saat")
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=440)


def first_response_by_team(frame: pd.DataFrame) -> go.Figure:
    summary = (
        frame.groupby("assigned_team", as_index=False)
        .agg(
            Compliance=(
                "first_response_met",
                lambda values: values.eq("Yes").mean() * 100,
            ),
            Average_Minutes=("first_response_minutes", "mean"),
            Tickets=("ticket_id", "size"),
        )
        .sort_values("Compliance")
    )
    figure = px.bar(
        summary,
        x="Compliance",
        y="assigned_team",
        orientation="h",
        color="Compliance",
        color_continuous_scale=["#FCE8D5", GOLD, GREEN],
        text_auto=".1f",
        custom_data=["Average_Minutes", "Tickets"],
    )
    figure.update_traces(
        texttemplate="%{x:.1f}%",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>Target met: %{x:.1f}%"
            "<br>Avg. response: %{customdata[0]:.1f} min"
            "<br>Tickets: %{customdata[1]:,}<extra></extra>"
        ),
    )
    figure.update_coloraxes(showscale=False)
    figure.update_xaxes(title="First response target met / İlk yanıt hedefi (%)")
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=390)


def root_cause_distribution(frame: pd.DataFrame) -> go.Figure:
    resolved = frame.loc[
        frame["status"].eq("Closed") & frame["root_cause"].ne("Not resolved")
    ]
    counts = (
        resolved["root_cause"]
        .value_counts()
        .rename_axis("Root Cause")
        .reset_index(name="Tickets")
        .sort_values("Tickets")
    )
    figure = px.bar(
        counts,
        x="Tickets",
        y="Root Cause",
        orientation="h",
        color="Tickets",
        color_continuous_scale=[ICE, VIOLET, NAVY],
        text="Tickets",
    )
    figure.update_traces(
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Tickets: %{x:,}<extra></extra>",
    )
    figure.update_coloraxes(showscale=False)
    figure.update_xaxes(title=None)
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=390)


def escalation_by_level(frame: pd.DataFrame) -> go.Figure:
    escalated = frame.loc[frame["escalated"].eq("Yes")].copy()
    escalated["Level"] = "L" + escalated["escalation_level"].astype("Int64").astype(
        "string"
    )
    summary = (
        escalated.groupby(["Level", "priority"], as_index=False)
        .size()
        .rename(columns={"size": "Tickets"})
    )
    figure = px.bar(
        summary,
        x="Level",
        y="Tickets",
        color="priority",
        barmode="stack",
        color_discrete_map=PRIORITY_COLORS,
        category_orders={
            "Level": ["L1", "L2", "L3"],
            "priority": ["Critical", "High", "Medium", "Low"],
        },
    )
    figure.update_traces(
        hovertemplate="<b>%{x}</b><br>Priority: %{fullData.name}<br>Tickets: %{y:,}<extra></extra>"
    )
    figure.update_xaxes(title="Escalation level / Eskalasyon seviyesi")
    figure.update_yaxes(title="Tickets")
    return _style_figure(figure, height=390, show_legend=True)


def terminal_workload_matrix(frame: pd.DataFrame) -> go.Figure:
    # Satırlarda terminalleri, sütunlarda departmanları göstermek için önce
    # basit bir çapraz tablo oluşturuyorum.
    matrix = pd.crosstab(frame["terminal_name"], frame["department"])
    figure = px.imshow(
        matrix,
        labels=dict(
            x="Department / Departman",
            y="Terminal",
            color="Tickets",
        ),
        color_continuous_scale=["#F4F9FC", ICE, CYAN, NAVY],
        aspect="auto",
        text_auto=True,
    )
    figure.update_traces(
        hovertemplate="<b>%{y}</b><br>%{x}<br>Tickets: %{z:,}<extra></extra>"
    )
    figure.update_coloraxes(
        colorbar=dict(title="Tickets", thickness=10, len=0.7)
    )
    figure.update_xaxes(side="bottom", tickangle=-30)
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=470)


def passenger_volume_vs_resolution(frame: pd.DataFrame) -> go.Figure:
    # 10.000 noktanın tamamı üst üste binebildiği için grafikte örneklem
    # gösteriliyor. Trend hesabı aşağıda yine filtrelenmiş tüm veriyi kullanıyor.
    closed = _closed_sample(frame)
    figure = px.scatter(
        closed,
        x="passenger_volume_day",
        y="resolution_hours",
        color="season",
        color_discrete_map=SEASON_COLORS,
        opacity=0.38,
        custom_data=["ticket_id", "terminal_name", "category"],
        labels={
            "passenger_volume_day": "Daily passenger volume / Günlük yolcu",
            "resolution_hours": "Resolution hours / Çözüm saati",
            "season": "Season / Sezon",
        },
    )
    figure.update_traces(
        marker=dict(size=6),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>Terminal: %{customdata[1]}"
            "<br>Category: %{customdata[2]}<br>Passengers: %{x:,}"
            "<br>Resolution: %{y:.2f} h<extra></extra>"
        ),
    )
    _add_linear_trend(
        figure,
        frame.loc[frame["resolution_hours"].notna()],
        "passenger_volume_day",
        "resolution_hours",
    )
    return _style_figure(figure, height=410, show_legend=True)


def asset_age_vs_resolution(frame: pd.DataFrame) -> go.Figure:
    # Yolcu yoğunluğu grafiğinde olduğu gibi burada da okunabilirlik için aynı
    # sabit örnekleme yöntemini kullanıyorum.
    closed = _closed_sample(frame)
    figure = px.scatter(
        closed,
        x="asset_age_months",
        y="resolution_hours",
        color="warranty_status",
        color_discrete_map={
            "Under Warranty": GREEN,
            "Out of Warranty": ORANGE,
        },
        opacity=0.4,
        custom_data=["ticket_id", "asset_type", "vendor"],
        labels={
            "asset_age_months": "Asset age (months) / Varlık yaşı (ay)",
            "resolution_hours": "Resolution hours / Çözüm saati",
            "warranty_status": "Warranty / Garanti",
        },
    )
    figure.update_traces(
        marker=dict(size=6),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>Asset: %{customdata[1]}"
            "<br>Vendor: %{customdata[2]}<br>Age: %{x} months"
            "<br>Resolution: %{y:.2f} h<extra></extra>"
        ),
    )
    _add_linear_trend(
        figure,
        frame.loc[frame["resolution_hours"].notna()],
        "asset_age_months",
        "resolution_hours",
    )
    return _style_figure(figure, height=410, show_legend=True)


def vendor_performance(frame: pd.DataFrame) -> go.Figure:
    closed = frame.loc[
        frame["status"].eq("Closed") & frame["resolution_hours"].notna()
    ]
    summary = (
        closed.groupby("vendor", as_index=False)
        .agg(
            Average_Hours=("resolution_hours", "mean"),
            SLA_Compliance=(
                "sla_status",
                lambda values: values.eq("Met").mean() * 100,
            ),
            CSAT=("customer_satisfaction", "mean"),
            Tickets=("ticket_id", "size"),
        )
        .sort_values("Average_Hours")
    )
    figure = px.bar(
        summary,
        x="Average_Hours",
        y="vendor",
        orientation="h",
        color="SLA_Compliance",
        color_continuous_scale=[CORAL, GOLD, GREEN],
        range_color=[0, 100],
        text_auto=".1f",
        custom_data=["SLA_Compliance", "CSAT", "Tickets"],
    )
    figure.update_traces(
        texttemplate="%{x:.1f} h",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>Avg. resolution: %{x:.2f} h"
            "<br>SLA compliance: %{customdata[0]:.1f}%"
            "<br>CSAT: %{customdata[1]:.2f}/5"
            "<br>Resolved tickets: %{customdata[2]:,}<extra></extra>"
        ),
    )
    figure.update_coloraxes(colorbar=dict(title="SLA %", thickness=10))
    figure.update_xaxes(title="Average resolution hours / Ortalama çözüm saati")
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=390)


def critical_incidents_by_shift(frame: pd.DataFrame) -> go.Figure:
    critical = frame.loc[frame["priority"].eq("Critical")]
    summary = (
        critical.groupby(["shift", "season"], as_index=False)
        .size()
        .rename(columns={"size": "Tickets"})
    )
    figure = px.bar(
        summary,
        x="shift",
        y="Tickets",
        color="season",
        barmode="group",
        color_discrete_map=SEASON_COLORS,
        text="Tickets",
        category_orders={
            "shift": ["Morning", "Evening", "Night"],
            "season": ["Peak", "Shoulder", "Low"],
        },
        labels={"shift": "Shift / Vardiya", "season": "Season / Sezon"},
    )
    figure.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>Season: %{fullData.name}"
            "<br>Critical incidents: %{y:,}<extra></extra>"
        ),
    )
    figure.update_xaxes(title=None)
    figure.update_yaxes(title="Critical tickets / Kritik ticket")
    return _style_figure(figure, height=390, show_legend=True)


def operational_impact_by_category(frame: pd.DataFrame) -> go.Figure:
    summary = (
        frame.groupby("category", as_index=False)
        .agg(
            Cost=("cost_estimate_eur", "sum"),
            Flights=("flights_affected", "sum"),
            Users=("impacted_users", "sum"),
        )
        .sort_values("Cost")
    )
    figure = px.bar(
        summary,
        x="Cost",
        y="category",
        orientation="h",
        color="Flights",
        color_continuous_scale=[ICE, ORANGE, CORAL],
        custom_data=["Flights", "Users"],
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>Estimated cost: €%{x:,.0f}"
            "<br>Flights affected: %{customdata[0]:,}"
            "<br>Users impacted: %{customdata[1]:,}<extra></extra>"
        )
    )
    figure.update_coloraxes(colorbar=dict(title="Flights", thickness=10))
    figure.update_xaxes(title="Estimated cost (EUR) / Tahmini maliyet")
    figure.update_yaxes(title=None)
    return _style_figure(figure, height=420)


def _closed_sample(frame: pd.DataFrame, max_points: int = 2500) -> pd.DataFrame:
    closed = frame.loc[
        frame["status"].eq("Closed") & frame["resolution_hours"].notna()
    ]
    if len(closed) <= max_points:
        return closed
    # random_state sabit olduğu için uygulama her yenilendiğinde aynı noktalar
    # seçiliyor ve grafik gereksiz yere değişmiyor.
    return closed.sample(max_points, random_state=42)


def _add_linear_trend(
    figure: go.Figure, frame: pd.DataFrame, x_column: str, y_column: str
) -> None:
    clean = frame[[x_column, y_column]].dropna()
    if len(clean) < 2 or clean[x_column].nunique() < 2:
        return
    # Basit doğrusal eğilim çizgisi için birinci dereceden polinom kullanıyorum.
    # Korelasyon değeri de ilişkinin yönünü ve gücünü hızlıca okumayı sağlıyor.
    slope, intercept = np.polyfit(clean[x_column], clean[y_column], 1)
    x_values = np.array([clean[x_column].min(), clean[x_column].max()])
    correlation = clean[x_column].corr(clean[y_column])
    figure.add_trace(
        go.Scatter(
            x=x_values,
            y=slope * x_values + intercept,
            mode="lines",
            name=f"Trend (r={correlation:.2f})",
            line=dict(color=CORAL, width=3, dash="dash"),
            hoverinfo="skip",
        )
    )
