# Right Now

A ambient display of things happening across the world, right now.

Events stream across the screen — births, marriages, someone laughing until they cry, someone hearing a song that will become their favourite — sampled at rates derived from real-world data where possible, and honest estimation where not.

Each event is framed in the moment just before it happens: "about to." The person it happens to sometimes has a name-shaped hole, sometimes an age, sometimes a whole life sketch. The variation is deliberate.

## Running it

Serve the project root with any static server:

    python -m http.server 8000

Then open `http://localhost:8000/site/`.

The page loads `models/events.json` via relative fetch, so `file://` won't work.

## Controls

| Key | Action |
|-----|--------|
| `~` | Toggle debug panel (timing, selection, layout modes) |
| `f` | Toggle frequency sidebar (shows relative rates) |
| `?` | Toggle this about/help overlay |

## How rates work

Each event has a `global_rate_per_year` — an estimate of how many times it happens worldwide annually. These come from UN data, ILO statistics, or (for the stranger events) structured guesswork. Every rate has a confidence tag: `high`, `medium`, `low`, or `speculative`.

The display samples events weighted by rate, so frequent things appear more often. Timing modes in the debug panel let you change how the *interval* between displayed events relates to their real-world frequency.

## Data model

Events live in `models/events.json`. Each event has:

- `id`, `name`, `category`
- `template` — display string with `{person}`, `{location}`, `{name}`, `{they}`, `{their}` placeholders
- `global_rate_per_year` — estimated occurrences per year worldwide
- `rate_sources` — where the number comes from
- `rate_confidence` — how much to trust it
- `age_range` — plausible age range for the person (null for events like birth)
- `geographic_weights` — how to distribute across locations

## Adding events

Add an entry to the `events` array in `events.json`, then run:

    python tools/validate.py

The validator checks schema, rate plausibility, template placeholders, and duplicate IDs.

## What the rates mean

| Event | Rate/sec | Confidence |
|-------|----------|------------|
| Laugh so hard they cry | ~254/s | speculative |
| Hear a future favourite song | ~63/s | speculative |
| Start a new job | ~16/s | low |
| Mistaken wave | ~16/s | speculative |
| Be born | ~12/s | high |
| Move to a new city | ~8/s | low |
| Driving license test | ~5/s | low |
| Get married | ~2/s | medium |
