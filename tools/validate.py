"""Validate events.json schema and check rate plausibility."""

import json
import sys
from pathlib import Path

EVENTS_PATH = Path(__file__).parent.parent / "models" / "events.json"

REQUIRED_EVENT_FIELDS = {
    "id", "name", "category", "template", "global_rate_per_year",
    "rate_sources", "rate_notes", "rate_confidence", "age_range",
    "geographic_weights",
}

VALID_CONFIDENCE = {"high", "medium", "low", "speculative"}

SECONDS_PER_YEAR = 365.25 * 24 * 3600


def load_data():
    with open(EVENTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_event(event, errors):
    eid = event.get("id", "<missing id>")
    missing = REQUIRED_EVENT_FIELDS - set(event.keys())
    if missing:
        errors.append(f"  {eid}: missing fields: {missing}")

    rate = event.get("global_rate_per_year")
    if rate is not None:
        if not isinstance(rate, (int, float)) or rate <= 0:
            errors.append(f"  {eid}: rate must be a positive number, got {rate}")
        elif rate > 1e12:
            errors.append(f"  {eid}: rate {rate:.2e}/year seems implausibly high (>1 trillion)")

    confidence = event.get("rate_confidence")
    if confidence and confidence not in VALID_CONFIDENCE:
        errors.append(f"  {eid}: rate_confidence '{confidence}' not in {VALID_CONFIDENCE}")

    sources = event.get("rate_sources", [])
    if not sources:
        errors.append(f"  {eid}: no rate_sources listed")

    if "{name}" not in event.get("template", ""):
        errors.append(f"  {eid}: template missing {{name}} placeholder")
    if "{location}" not in event.get("template", ""):
        errors.append(f"  {eid}: template missing {{location}} placeholder")
    if "{person}" not in event.get("template", ""):
        errors.append(f"  {eid}: template missing {{person}} placeholder")

    age_range = event.get("age_range")
    if age_range is not None:
        if not (isinstance(age_range, list) and len(age_range) == 2):
            errors.append(f"  {eid}: age_range should be [min, max] or null")
        elif age_range[0] >= age_range[1]:
            errors.append(f"  {eid}: age_range min >= max")


def validate_locations(locations, errors):
    if not locations:
        errors.append("  No locations defined")
        return
    for loc in locations:
        if "city" not in loc or "country" not in loc or "weight" not in loc:
            errors.append(f"  Location missing required field: {loc}")
        elif loc["weight"] <= 0:
            errors.append(f"  {loc['city']}: weight must be positive")


def print_rate_summary(events):
    print("\nRate summary (events per second):")
    print(f"  {'Event':<40} {'Rate/year':>14} {'Rate/sec':>12} {'Interval':>14} {'Confidence':>12}")
    print(f"  {'-'*40} {'-'*14} {'-'*12} {'-'*14} {'-'*12}")
    for e in sorted(events, key=lambda x: x["global_rate_per_year"], reverse=True):
        rate_sec = e["global_rate_per_year"] / SECONDS_PER_YEAR
        if rate_sec >= 1:
            interval_str = f"{1/rate_sec:.2f}s"
        elif rate_sec >= 1/60:
            interval_str = f"{1/rate_sec:.1f}s"
        else:
            interval_str = f"{1/rate_sec/60:.1f}min"
        print(f"  {e['name']:<40} {e['global_rate_per_year']:>14,.0f} {rate_sec:>12.2f} {interval_str:>14} {e['rate_confidence']:>12}")


def print_source_summary(events):
    print("\nSources:")
    for e in events:
        print(f"  {e['id']}:")
        for src in e.get("rate_sources", []):
            desc = src.get("description", "no description")
            url = src.get("url", "no url")
            print(f"    - {desc}")
            if url:
                print(f"      {url}")


def main():
    print(f"Loading {EVENTS_PATH}")
    try:
        data = load_data()
    except (json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"FATAL: Could not load events.json: {exc}")
        sys.exit(1)

    errors = []

    events = data.get("events", [])
    if not events:
        errors.append("No events defined")
    else:
        ids = [e.get("id") for e in events]
        dupes = [i for i in ids if ids.count(i) > 1]
        if dupes:
            errors.append(f"Duplicate event IDs: {set(dupes)}")
        for event in events:
            validate_event(event, errors)

    locations = data.get("locations", [])
    validate_locations(locations, errors)

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s):")
        for e in errors:
            print(e)
        sys.exit(1)
    else:
        print(f"\nValidation PASSED: {len(events)} events, {len(locations)} locations")

    print_rate_summary(events)
    print_source_summary(events)


if __name__ == "__main__":
    main()
