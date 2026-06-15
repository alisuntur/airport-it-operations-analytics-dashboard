"""Data loading, validation, filtering, and KPI calculations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Collection

import pandas as pd

REQUIRED_COLUMNS = (
    "ticket_id",
    "opened_datetime",
    "closed_datetime",
    "opened_date",
    "year",
    "month",
    "month_name",
    "day_of_week",
    "hour",
    "shift",
    "season",
    "terminal_id",
    "terminal_name",
    "zone",
    "department_id",
    "department",
    "department_business_criticality",
    "requester_role",
    "channel",
    "category",
    "subcategory",
    "asset_id",
    "asset_type",
    "asset_age_months",
    "warranty_status",
    "vendor",
    "is_critical_asset",
    "impact",
    "urgency",
    "priority",
    "status",
    "assigned_team",
    "team_id",
    "sla_target_hours",
    "first_response_target_minutes",
    "first_response_minutes",
    "first_response_met",
    "resolution_hours",
    "sla_status",
    "reopened_count",
    "escalated",
    "escalation_level",
    "root_cause",
    "resolution_type",
    "downtime_minutes",
    "impacted_users",
    "flights_affected",
    "passenger_delay_minutes",
    "cost_estimate_eur",
    "customer_satisfaction",
    "passenger_volume_day",
    "flight_count_day",
    "international_passenger_share",
)

DATE_COLUMNS = ("opened_datetime", "closed_datetime", "opened_date")

NUMERIC_COLUMNS = (
    "year",
    "month",
    "hour",
    "asset_age_months",
    "sla_target_hours",
    "first_response_target_minutes",
    "first_response_minutes",
    "resolution_hours",
    "reopened_count",
    "escalation_level",
    "downtime_minutes",
    "impacted_users",
    "flights_affected",
    "passenger_delay_minutes",
    "cost_estimate_eur",
    "customer_satisfaction",
    "passenger_volume_day",
    "flight_count_day",
    "international_passenger_share",
)

TEXT_COLUMNS = tuple(
    column
    for column in REQUIRED_COLUMNS
    if column not in DATE_COLUMNS and column not in NUMERIC_COLUMNS
)


class DataValidationError(ValueError):
    """Raised when the source CSV cannot satisfy the dashboard contract."""


@dataclass(frozen=True)
class FilterSelection:
    """Dashboard-wide filter values."""

    start_date: date
    end_date: date
    terminals: tuple[str, ...] = ()
    zones: tuple[str, ...] = ()
    departments: tuple[str, ...] = ()
    categories: tuple[str, ...] = ()
    priorities: tuple[str, ...] = ()
    statuses: tuple[str, ...] = ()
    shifts: tuple[str, ...] = ()
    seasons: tuple[str, ...] = ()
    vendors: tuple[str, ...] = ()


@dataclass(frozen=True)
class KPIValues:
    """Operational, service, and business-impact metrics."""

    total_tickets: int
    active_tickets: int
    closed_tickets: int
    sla_compliance_pct: float | None
    average_resolution_hours: float | None
    critical_tickets: int
    breached_tickets: int
    first_response_compliance_pct: float | None
    average_first_response_minutes: float | None
    escalated_tickets: int
    escalation_rate_pct: float | None
    reopened_tickets: int
    average_customer_satisfaction: float | None
    impacted_users: int
    flights_affected: int
    passenger_delay_minutes: int
    estimated_cost_eur: float


def load_data(csv_path: str | Path) -> pd.DataFrame:
    """Load and validate the enriched airport IT ticket CSV."""

    path = Path(csv_path)
    if not path.exists():
        raise DataValidationError(f"Data file not found: {path}")

    try:
        frame = pd.read_csv(path)
    except (OSError, pd.errors.ParserError) as exc:
        raise DataValidationError(f"Could not read data file: {exc}") from exc

    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise DataValidationError(
            "Missing required columns: " + ", ".join(missing_columns)
        )

    frame = frame.loc[:, REQUIRED_COLUMNS].copy()

    # CSV'den gelen kolonları başta standart tiplere çeviriyorum. Böylece
    # grafik ve KPI fonksiyonlarında tekrar tekrar dönüşüm yapmam gerekmiyor.
    for column in TEXT_COLUMNS:
        frame[column] = frame[column].astype("string").str.strip()
    for column in DATE_COLUMNS:
        frame[column] = pd.to_datetime(frame[column], errors="coerce")
    for column in NUMERIC_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    _validate_frame(frame)
    return frame.sort_values("opened_datetime", ascending=False).reset_index(drop=True)


def _validate_frame(frame: pd.DataFrame) -> None:
    """Validate invariants required for reliable dashboard calculations."""

    problems: list[str] = []

    if frame.empty:
        problems.append("the CSV contains no ticket rows")
    if frame["ticket_id"].isna().any():
        problems.append("ticket_id contains missing values")
    if frame["ticket_id"].duplicated().any():
        problems.append("ticket_id contains duplicate values")
    if frame["opened_datetime"].isna().any() or frame["opened_date"].isna().any():
        problems.append("opened date fields contain invalid or missing values")

    required_numeric = (
        "sla_target_hours",
        "first_response_target_minutes",
        "first_response_minutes",
        "asset_age_months",
        "impacted_users",
        "flights_affected",
        "passenger_delay_minutes",
        "cost_estimate_eur",
    )
    if frame.loc[:, required_numeric].isna().any().any():
        problems.append("required numeric fields contain invalid or missing values")

    # Kapalı ve aktif ticketların veri kuralları farklı olduğu için kontrollerde
    # aynı maskeleri tekrar kullanıyorum.
    closed_mask = frame["status"].eq("Closed")
    active_mask = ~closed_mask

    if (closed_mask & frame["closed_datetime"].isna()).any():
        problems.append("closed tickets must have a closed_datetime")
    if (closed_mask & frame["resolution_hours"].isna()).any():
        problems.append("closed tickets must have resolution_hours")
    if (closed_mask & ~frame["sla_status"].isin(["Met", "Breached"])).any():
        problems.append("closed tickets must have Met or Breached SLA status")
    if (active_mask & frame["sla_status"].ne("Open")).any():
        problems.append("active tickets must have Open SLA status")
    if (active_mask & frame["closed_datetime"].notna()).any():
        problems.append("active tickets cannot have a closed_datetime")
    if (
        frame["closed_datetime"].notna()
        & (frame["closed_datetime"] < frame["opened_datetime"])
    ).any():
        problems.append("closed_datetime cannot be earlier than opened_datetime")

    # SLA etiketi hazır gelse de çözüm süresi ile hedef sürenin gerçekten
    # birbiriyle uyumlu olup olmadığını ayrıca kontrol ediyorum.
    sla_mismatch = closed_mask & (
        (
            frame["resolution_hours"].le(frame["sla_target_hours"])
            & frame["sla_status"].ne("Met")
        )
        | (
            frame["resolution_hours"].gt(frame["sla_target_hours"])
            & frame["sla_status"].ne("Breached")
        )
    )
    if sla_mismatch.any():
        problems.append("sla_status is inconsistent with target and resolution hours")

    # İlk yanıt sonucu da benzer şekilde dakika değerlerinden doğrulanıyor.
    response_mismatch = (
        frame["first_response_minutes"].le(frame["first_response_target_minutes"])
        & frame["first_response_met"].ne("Yes")
    ) | (
        frame["first_response_minutes"].gt(frame["first_response_target_minutes"])
        & frame["first_response_met"].ne("No")
    )
    if response_mismatch.any():
        problems.append("first_response_met is inconsistent with response targets")

    escalation_mismatch = (
        frame["escalated"].eq("No") & frame["escalation_level"].ne(0)
    ) | (frame["escalated"].eq("Yes") & frame["escalation_level"].eq(0))
    if escalation_mismatch.any():
        problems.append("escalation level is inconsistent with escalated status")

    non_negative_columns = (
        "resolution_hours",
        "first_response_minutes",
        "asset_age_months",
        "reopened_count",
        "downtime_minutes",
        "impacted_users",
        "flights_affected",
        "passenger_delay_minutes",
        "cost_estimate_eur",
        "passenger_volume_day",
        "flight_count_day",
    )
    if frame.loc[:, non_negative_columns].lt(0).any().any():
        problems.append("operational numeric fields cannot contain negative values")

    if problems:
        raise DataValidationError("Data validation failed: " + "; ".join(problems))


def apply_filters(frame: pd.DataFrame, filters: FilterSelection) -> pd.DataFrame:
    """Apply inclusive date and categorical filters to a ticket frame."""

    if filters.start_date > filters.end_date:
        raise ValueError("start_date cannot be after end_date")

    start = pd.Timestamp(filters.start_date)
    # Bitiş tarihini de filtreye dahil etmek için ertesi günün başlangıcına
    # kadar olan kayıtları alıyorum.
    exclusive_end = pd.Timestamp(filters.end_date) + pd.Timedelta(days=1)
    mask = frame["opened_datetime"].ge(start) & frame["opened_datetime"].lt(
        exclusive_end
    )

    selections = (
        ("terminal_name", filters.terminals),
        ("zone", filters.zones),
        ("department", filters.departments),
        ("category", filters.categories),
        ("priority", filters.priorities),
        ("status", filters.statuses),
        ("shift", filters.shifts),
        ("season", filters.seasons),
        ("vendor", filters.vendors),
    )
    # Boş bırakılan filtreler tüm değerleri kabul ediyor; seçim yapılanlarda
    # ise yalnız seçilen kategoriler maskeye ekleniyor.
    for column, selected_values in selections:
        mask &= _selection_mask(frame[column], selected_values)

    return frame.loc[mask].copy()


def _selection_mask(
    series: pd.Series, selected_values: Collection[str]
) -> pd.Series:
    if not selected_values:
        return pd.Series(True, index=series.index)
    return series.isin(selected_values)


def calculate_kpis(frame: pd.DataFrame) -> KPIValues:
    """Calculate dashboard KPIs using the enriched business rules."""

    closed_mask = frame["status"].eq("Closed")
    active_mask = ~closed_mask
    # Açık ticketların SLA sonucu henüz kesinleşmediği için başarı oranına
    # yalnız Met veya Breached sonucu olan kapalı kayıtları dahil ediyorum.
    sla_eligible_mask = closed_mask & frame["sla_status"].isin(["Met", "Breached"])
    sla_eligible_count = int(sla_eligible_mask.sum())

    sla_compliance = None
    if sla_eligible_count:
        sla_compliance = (
            frame.loc[sla_eligible_mask, "sla_status"].eq("Met").mean() * 100
        )

    resolution_values = frame.loc[
        closed_mask & frame["resolution_hours"].notna(), "resolution_hours"
    ]
    average_resolution = (
        float(resolution_values.mean()) if not resolution_values.empty else None
    )

    response_values = frame["first_response_minutes"].dropna()
    response_compliance = (
        float(frame["first_response_met"].eq("Yes").mean() * 100)
        if not frame.empty
        else None
    )
    escalated_count = int(frame["escalated"].eq("Yes").sum())
    escalation_rate = escalated_count / len(frame) * 100 if len(frame) else None

    # Memnuniyet puanı ticket kapandıktan sonra oluştuğu için açık kayıtlardaki
    # boş değerleri ortalamaya katmıyorum.
    satisfaction = frame.loc[
        closed_mask & frame["customer_satisfaction"].notna(),
        "customer_satisfaction",
    ]

    return KPIValues(
        total_tickets=len(frame),
        active_tickets=int(active_mask.sum()),
        closed_tickets=int(closed_mask.sum()),
        sla_compliance_pct=(
            float(sla_compliance) if sla_compliance is not None else None
        ),
        average_resolution_hours=average_resolution,
        critical_tickets=int(frame["priority"].eq("Critical").sum()),
        breached_tickets=int(frame["sla_status"].eq("Breached").sum()),
        first_response_compliance_pct=response_compliance,
        average_first_response_minutes=(
            float(response_values.mean()) if not response_values.empty else None
        ),
        escalated_tickets=escalated_count,
        escalation_rate_pct=escalation_rate,
        reopened_tickets=int(frame["reopened_count"].gt(0).sum()),
        average_customer_satisfaction=(
            float(satisfaction.mean()) if not satisfaction.empty else None
        ),
        impacted_users=int(frame["impacted_users"].sum()),
        flights_affected=int(frame["flights_affected"].sum()),
        passenger_delay_minutes=int(frame["passenger_delay_minutes"].sum()),
        estimated_cost_eur=float(frame["cost_estimate_eur"].sum()),
    )
