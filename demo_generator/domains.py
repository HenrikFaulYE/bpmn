"""Fictional domain packs used by the synthetic demo generator.

The vocabulary in this module is intentionally invented.  It is not derived
from the production source tree and contains no customer, vendor or company
names from the reference installation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FieldSpec:
    name: str
    json_type: str
    description: str
    format: str | None = None
    max_length: int | None = None
    required: bool = True
    item_type: str | None = None


@dataclass(frozen=True)
class SystemSpec:
    key: str
    name: str
    role: str
    owner_team: str


@dataclass(frozen=True)
class CategorySpec:
    key: str
    name: str
    description: str


@dataclass(frozen=True)
class DomainPack:
    key: str
    company_name: str
    product_name: str
    systems: tuple[SystemSpec, ...]
    categories: tuple[CategorySpec, ...]
    fields: tuple[FieldSpec, ...]


def _common_categories(prefix: str) -> tuple[CategorySpec, ...]:
    return (
        CategorySpec(f"{prefix}-intake", "Standard intake", "A normal request entering the orchestration flow."),
        CategorySpec(f"{prefix}-priority", "Priority handling", "An expedited request with an additional policy check."),
        CategorySpec(f"{prefix}-amendment", "Request amendment", "An existing request is enriched and amended."),
        CategorySpec(f"{prefix}-reversal", "Reversal and closure", "A request is safely reversed and closed."),
    )


DOMAIN_PACKS: dict[str, DomainPack] = {
    "logistics": DomainPack(
        key="logistics",
        company_name="Northstar Freight Systems",
        product_name="Northstar Dispatch Cloud",
        systems=(
            SystemSpec("order-hub", "Order Hub", "request intake", "Dispatch Platform Team"),
            SystemSpec("route-planner", "Route Planner", "route optimisation", "Mobility Algorithms Team"),
            SystemSpec("inventory-ledger", "Inventory Ledger", "stock reservation", "Warehouse Systems Team"),
            SystemSpec("warehouse-control", "Warehouse Control", "pick and pack", "Warehouse Systems Team"),
            SystemSpec("billing-gateway", "Billing Gateway", "commercial settlement", "Finance Platform Team"),
            SystemSpec("customer-desk", "Customer Desk", "customer profile", "Customer Operations Team"),
            SystemSpec("notification-relay", "Notification Relay", "event communication", "Engagement Platform Team"),
            SystemSpec("analytics-vault", "Analytics Vault", "audit and analytics", "Data Platform Team"),
        ),
        categories=_common_categories("freight"),
        fields=(
            FieldSpec("shipmentId", "string", "Unique shipment identifier.", "uuid", 36),
            FieldSpec("customerRef", "string", "Fictional customer reference.", None, 24),
            FieldSpec("originHub", "string", "Origin hub code.", None, 12),
            FieldSpec("destinationHub", "string", "Destination hub code.", None, 12),
            FieldSpec("priority", "string", "Dispatch priority.", None, 12),
            FieldSpec("estimatedArrival", "string", "Estimated arrival timestamp.", "date-time"),
            FieldSpec("packageCount", "integer", "Number of packages in the shipment."),
            FieldSpec("handlingTags", "array", "Handling labels attached to the shipment.", item_type="string"),
            FieldSpec("requiresSignature", "boolean", "Whether delivery requires a signature."),
        ),
    ),
    "banking": DomainPack(
        key="banking",
        company_name="Aurora Mutual Bank",
        product_name="Aurora Transaction Fabric",
        systems=(
            SystemSpec("account-gateway", "Account Gateway", "account intake", "Core Banking Team"),
            SystemSpec("risk-engine", "Risk Engine", "risk assessment", "Risk Platform Team"),
            SystemSpec("ledger-service", "Ledger Service", "ledger posting", "Core Banking Team"),
            SystemSpec("payment-rail", "Payment Rail", "external settlement", "Payments Platform Team"),
            SystemSpec("customer-registry", "Customer Registry", "customer identity", "Customer Platform Team"),
            SystemSpec("notification-relay", "Notification Relay", "customer communication", "Engagement Platform Team"),
            SystemSpec("compliance-vault", "Compliance Vault", "audit retention", "Compliance Engineering Team"),
            SystemSpec("insight-lake", "Insight Lake", "analytics projection", "Data Platform Team"),
        ),
        categories=_common_categories("ledger"),
        fields=(
            FieldSpec("transferId", "string", "Unique transfer identifier.", "uuid", 36),
            FieldSpec("customerRef", "string", "Fictional customer reference.", None, 24),
            FieldSpec("sourceAccountRef", "string", "Source account tokenised reference.", None, 28),
            FieldSpec("beneficiaryRef", "string", "Beneficiary tokenised reference.", None, 28),
            FieldSpec("amount", "number", "Transfer amount in the declared currency."),
            FieldSpec("currency", "string", "ISO-style three letter currency code.", None, 3),
            FieldSpec("requestedAt", "string", "Request timestamp.", "date-time"),
            FieldSpec("riskBand", "string", "Risk decision band.", None, 16),
            FieldSpec("approvalRequired", "boolean", "Whether manual approval is required."),
        ),
    ),
    "pharma": DomainPack(
        key="pharma",
        company_name="HelixNova Research",
        product_name="HelixNova Trial Operations Cloud",
        systems=(
            SystemSpec("study-registry", "Study Registry", "study intake", "Clinical Platforms Team"),
            SystemSpec("participant-desk", "Participant Desk", "participant coordination", "Clinical Operations Team"),
            SystemSpec("supply-planner", "Supply Planner", "clinical supply planning", "Supply Chain Team"),
            SystemSpec("cold-chain", "Cold Chain Monitor", "temperature assurance", "Quality Engineering Team"),
            SystemSpec("lab-gateway", "Lab Gateway", "laboratory exchange", "Laboratory Systems Team"),
            SystemSpec("quality-vault", "Quality Vault", "quality evidence", "Quality Engineering Team"),
            SystemSpec("notification-relay", "Notification Relay", "participant communication", "Engagement Platform Team"),
            SystemSpec("insight-lake", "Insight Lake", "study analytics", "Data Platform Team"),
        ),
        categories=_common_categories("trial"),
        fields=(
            FieldSpec("studyId", "string", "Unique clinical study identifier.", "uuid", 36),
            FieldSpec("participantRef", "string", "Fictionalised participant reference.", None, 26),
            FieldSpec("shipmentId", "string", "Clinical supply shipment identifier.", "uuid", 36),
            FieldSpec("productCode", "string", "Fictional investigational product code.", None, 18),
            FieldSpec("batchNumber", "string", "Synthetic batch number.", None, 18),
            FieldSpec("temperatureBand", "string", "Required transport temperature band.", None, 16),
            FieldSpec("releaseAt", "string", "Supply release timestamp.", "date-time"),
            FieldSpec("chainOfCustody", "array", "Synthetic custody events.", item_type="string"),
            FieldSpec("requiresReview", "boolean", "Whether quality review is required."),
        ),
    ),
    "starship": DomainPack(
        key="starship",
        company_name="Orion Fleet Command",
        product_name="Orion Mission Orchestration Grid",
        systems=(
            SystemSpec("mission-intake", "Mission Intake", "mission registration", "Fleet Operations Team"),
            SystemSpec("navigation-core", "Navigation Core", "trajectory planning", "Navigation Systems Team"),
            SystemSpec("crew-registry", "Crew Registry", "crew assignment", "Fleet Operations Team"),
            SystemSpec("supply-deck", "Supply Deck", "equipment reservation", "Logistics Systems Team"),
            SystemSpec("reactor-watch", "Reactor Watch", "power readiness", "Engineering Systems Team"),
            SystemSpec("comms-relay", "Comms Relay", "fleet communication", "Communications Team"),
            SystemSpec("archive-vault", "Archive Vault", "mission audit", "Records Engineering Team"),
            SystemSpec("tactical-observatory", "Tactical Observatory", "mission analytics", "Strategy Systems Team"),
        ),
        categories=_common_categories("mission"),
        fields=(
            FieldSpec("missionId", "string", "Unique mission identifier.", "uuid", 36),
            FieldSpec("fleetRef", "string", "Fictional fleet reference.", None, 22),
            FieldSpec("crewManifestId", "string", "Crew manifest identifier.", "uuid", 36),
            FieldSpec("sectorCode", "string", "Synthetic sector code.", None, 10),
            FieldSpec("launchWindow", "string", "Planned launch timestamp.", "date-time"),
            FieldSpec("fuelClass", "string", "Fictional propulsion class.", None, 14),
            FieldSpec("escortRequired", "boolean", "Whether an escort is required."),
            FieldSpec("telemetryRefs", "array", "Synthetic telemetry references.", item_type="string"),
            FieldSpec("clearanceBand", "string", "Operational clearance band.", None, 16),
        ),
    ),
}


def get_domain_pack(domain: str) -> DomainPack:
    key = (domain or "logistics").strip().lower()
    if key not in DOMAIN_PACKS:
        available = ", ".join(sorted(DOMAIN_PACKS))
        raise ValueError(f"unknown demo domain {domain!r}; choose one of: {available}")
    return DOMAIN_PACKS[key]


def serialise_domain(pack: DomainPack) -> dict[str, Any]:
    """Return a JSON-safe, presentation-neutral description of a domain pack."""

    return {
        "key": pack.key,
        "company_name": pack.company_name,
        "product_name": pack.product_name,
        "systems": [vars(item) for item in pack.systems],
        "categories": [vars(item) for item in pack.categories],
        "fields": [vars(item) for item in pack.fields],
    }
