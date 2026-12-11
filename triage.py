from pathlib import Path

import pandas as pd


OUTPUT_COLUMNS = [
    "shipment_id",
    "hub",
    "attempts",
    "last_outcome",
    "decision",
    "reason",
]
KNOWN_OUTCOMES = {
    "DELIVERED",
    "CUSTOMER_UNREACHABLE",
    "ADDRESS_ISSUE",
    "REFUSED",
    "DAMAGED",
}
FAILED_OUTCOMES = KNOWN_OUTCOMES - {"DELIVERED"}
DECISIONS = [
    "retry tomorrow",
    "return to seller",
    "escalate to support",
]


def _attempt_word(count: int) -> str:
    return "attempt" if count == 1 else "attempts"


def decide(df: pd.DataFrame) -> pd.DataFrame:
    """Return one triage decision per shipment without modifying the input."""
    attempts = df.drop_duplicates().copy()
    attempts["outcome"] = (
        attempts["outcome"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        .str.replace(" ", "_", regex=False)
    )
    attempts["hub"] = (
        attempts["hub"].fillna("").astype(str).str.strip().replace("", "UNKNOWN")
    )
    attempts["attempted_at"] = pd.to_datetime(attempts["attempted_at"])
    attempts = attempts.sort_values(
        ["shipment_id", "attempted_at"], kind="stable"
    )

    rows = []
    for shipment_id, shipment in attempts.groupby(
        "shipment_id", sort=False, dropna=False
    ):
        count = len(shipment)
        latest = shipment.iloc[-1]
        outcomes = shipment["outcome"]

        if latest["outcome"] == "DELIVERED":
            continue

        delivered_times = shipment.loc[
            shipment["outcome"] == "DELIVERED", "attempted_at"
        ]
        failed_after_delivery = False
        if not delivered_times.empty:
            failed_after_delivery = bool(
                (
                    shipment["outcome"].isin(FAILED_OUTCOMES)
                    & shipment["attempted_at"].gt(delivered_times.max())
                ).any()
            )
        if failed_after_delivery:
            decision = "escalate to support"
            reason = (
                f"Failed attempt after delivery across {count} "
                f"{_attempt_word(count)} (contradiction)"
            )
        else:
            unknown_outcomes = outcomes[~outcomes.isin(KNOWN_OUTCOMES)]
            if not unknown_outcomes.empty:
                unknown = unknown_outcomes.iloc[0]
                label = unknown if unknown else "(blank)"
                decision = "escalate to support"
                reason = (
                    f"Unknown outcome {label} across {count} "
                    f"{_attempt_word(count)}"
                )
            elif outcomes.eq("DAMAGED").any():
                decision = "escalate to support"
                reason = f"Damaged parcel detected across {count} {_attempt_word(count)}"
            elif outcomes.eq("REFUSED").any():
                decision = "return to seller"
                reason = f"Refused attempt detected across {count} {_attempt_word(count)}"
            else:
                failed_count = int(outcomes.isin(FAILED_OUTCOMES).sum())
                address_count = int(outcomes.eq("ADDRESS_ISSUE").sum())

                if failed_count >= 4:
                    retries_used = failed_count - 1
                    decision = "return to seller"
                    reason = (
                        f"{failed_count} failed attempts, {retries_used} retries "
                        "used (retry limit reached)"
                    )
                elif address_count >= 2:
                    decision = "escalate to support"
                    reason = (
                        f"{address_count} address issues across {count} "
                        f"{_attempt_word(count)}"
                    )
                else:
                    decision = "retry tomorrow"
                    reason = (
                        f"No higher-priority rule matched across {count} "
                        f"{_attempt_word(count)} (retry tomorrow)"
                    )

        rows.append(
            {
                "shipment_id": shipment_id,
                "hub": latest["hub"],
                "attempts": count,
                "last_outcome": latest["outcome"],
                "decision": decision,
                "reason": reason,
            }
        )

    return pd.DataFrame(rows, columns=OUTPUT_COLUMNS)


if __name__ == "__main__":
    input_path = Path(__file__).with_name("p1_delivery_attempts.csv")
    result = decide(pd.read_csv(input_path))
    print(result.to_string(index=False))
    print("\nCounts per decision:")
    print(
        result["decision"]
        .value_counts()
        .reindex(DECISIONS, fill_value=0)
        .to_string()
    )
