# Event Countdown

<img src="custom_components/event_countdown/brand/icon.png" alt="Event Countdown icon" width="96" align="right">

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=allanpersson&repository=hacs-EventCountdown&category=integration)
[![Marketplace custom repository](https://img.shields.io/badge/Marketplace-custom%20repository-blue.svg)](docs/marketplace.md)
[![HACS custom repository](https://img.shields.io/badge/HACS-custom-orange.svg)](https://hacs.xyz)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate](https://github.com/allanpersson/hacs-EventCountdown/actions/workflows/validate.yml/badge.svg)](https://github.com/allanpersson/hacs-EventCountdown/actions/workflows/validate.yml)
<!-- ha-marketplace:exclude-end -->

Event Countdown is a Home Assistant integration that creates one sensor per upcoming event — birthdays, anniversaries, and one-time events. Each sensor knows how many days remain, calculates age or anniversary years, can show a picture, and turns `true` when the event is close enough to be shown on a dashboard.

![Example dashboard with upcoming events](images/dashboard-example.png)

*Illustrative dashboard. The exact text depends on the event name, language, and date.*

## Highlights

- One stable sensor per event; no fixed slot limit.
- Birthdays, anniversaries, and one-time events.
- Automatic age or anniversary years when you supply a birth or wedding year.
- Human-readable `full_name` text in English and Danish.
- `true`/`false` state for dashboard visibility conditions.
- Optional per-event picture and type-based icon.
- Local only: no cloud, no account, no network calls.
- UI-only configuration; YAML is not required.
- Leap-day events work in non-leap years (29 February is shown as 28 February).
- One-time events can be removed automatically after they occur.

<!-- ha-marketplace:exclude-start -->
## Installation

Requires Home Assistant 2024.12 or newer.

### Marketplace (Home Assistant 2026.11+) or HACS

The default-catalog pull request is in review. Until it is merged, add the repository as a custom repository:

1. Open **Settings → Marketplace** (or **HACS → Integrations** on Home Assistant 2026.10 and older).
2. Choose **Add from link** / **Custom repositories** and enter:
   `https://github.com/allanpersson/hacs-EventCountdown`
3. Select type **Integration** and install **Event Countdown**.
4. Restart Home Assistant if prompted.
5. Go to **Settings → Devices & services → Add integration → Event Countdown**.

The first setup creates the global settings entry. Add your first event by using **Add integration → Event Countdown** again.

See [docs/marketplace.md](docs/marketplace.md) for the default-catalog status and the submission checklist, and [docs/hacs-default-pr.md](docs/hacs-default-pr.md) for the ready-to-paste PR.

### Upgrading from 1.0

- The display name is now **Event Countdown**. The domain and config entries remain `event_countdown`, and existing entity IDs are preserved.
- The minimum supported Home Assistant version is now 2024.12.
- `event_date` now contains the **next occurrence**. The configured birth, wedding, or event date is available as `original_date`.
- Birthday text no longer duplicates possessives, and one-time events now respect the configured year.
- The integration now also refreshes at midnight, not only once an hour.

### Manual

Download `event_countdown.zip` from the [latest release](https://github.com/allanpersson/hacs-EventCountdown/releases/latest) and extract it to `config/custom_components/event_countdown/` so that `manifest.json` sits directly in that folder. Restart Home Assistant and add the integration as above.
<!-- ha-marketplace:exclude-end -->

## Configuration

### Global settings

The global settings entry stores the language:

- **Automatic** (default) follows the language configured in Home Assistant.
- **English**
- **Danish (Dansk)**

The text is available in English and Danish. Other languages fall back to English.

### Events

Add one entry per event via **Add integration → Event Countdown**. Each event has its own **Configure** and **Delete** actions.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `name` | Yes | — | Event name. Use a name that reads well, e.g. `Mom's birthday` or `Summer holiday`. |
| `day` | Yes | 1 | Day of the month (1–31). |
| `month` | Yes | January | Month of the year. |
| `year` | No | — | Birth year or wedding year, used to calculate age / number of years. For one-time events, the year of the event. |
| `type` | Yes | `birthday` | `birthday`, `anniversary`, or `event`. |
| `soon` | Yes | 30 | Days before the event when the sensor state becomes `true`. `0` means only on the day itself. |
| `picture` | No | — | Local image path, e.g. `/local/pictures/mom.jpg`. |
| `recurring` | Yes | depends on type | On = repeats every year. Off = skipped once the date has passed. |
| `disabled` | Yes | off | On = ignored until re-enabled. |
| `delete_after_occurrence` | Yes | off | On = the event and its config entry are removed after it occurs. Only applies when `recurring` is off. |

### Event types

- `birthday` — repeats every year by default; calculates age when `year` is set.
- `anniversary` — repeats every year by default; calculates the number of years when `year` is set.
- `event` — one-time by default; skipped once the date has passed unless `recurring` is on.

### Text examples

The `full_name` attribute is built from the event name, type, and the configured language.

**English**

| Type | Name | Year | Example `full_name` |
|------|------|------|---------------------|
| `birthday` | `Mom's birthday` | — | *Mom's birthday in 14 days* |
| `birthday` | `Mom's birthday` | 1980 | *Mom's birthday (46 years) in 14 days* |
| `birthday` | `Mom` | 1980 | *Mom turns 46 in 14 days* |
| `anniversary` | `Wedding anniversary` | — | *Wedding anniversary in 5 days* |
| `anniversary` | `Wedding anniversary` | 2016 | *Wedding anniversary (10 years) in 5 days* |
| `event` | `Summer holiday` | — | *Summer holiday in 60 days* |

**Danish**

| Type | Name | Year | Example `full_name` |
|------|------|------|---------------------|
| `birthday` | `Mors fødselsdag` | — | *Mors fødselsdag om 14 dage* |
| `birthday` | `Mors fødselsdag` | 1980 | *Mors fødselsdag (46 år) om 14 dage* |
| `birthday` | `Mor` | 1980 | *Mor fylder 46 år om 14 dage* |
| `anniversary` | `Bryllupsdag` | — | *Bryllupsdag om 5 dage* |
| `anniversary` | `Bryllupsdag` | 2016 | *Bryllupsdag (10 år) om 5 dage* |
| `event` | `Sommerferie` | — | *Sommerferie om 60 dage* |

If the name already contains "birthday" / "fødselsdag", it is used as-is and the age is shown in parentheses. If it does not, the integration adds "`name`'s birthday" / "`navn`s fødselsdag" with a correct possessive for names ending in s. Anniversaries keep the name as written and show the number of years in parentheses.

### International characters

Event names and picture paths can contain Danish letters (`æ`, `ø`, `å`), accents, emoji, apostrophes, and other Unicode characters. All text is stored and rendered as UTF-8, and the integration does not strip or transliterate special characters. Home Assistant derives the entity ID from the event name; if the generated ID is not what you want, change it under the entity's settings.

### Recurring, one-time, and leap days

- Recurring events always count down to the next occurrence. If this year's date has passed, the sensor counts to next year's date.
- One-time events with a `year` are tied to that exact date. Once it has passed, the sensor shows `false` and `full_name: "No event"`.
- One-time events without a `year` use this year's date; once it has passed, they are inactive.
- 29 February is handled gracefully: in non-leap years the event is observed on 28 February.
- `delete_after_occurrence` is ignored for recurring events, so a birthday is never deleted after its first occurrence.

## Sensors

Each event entry gets one sensor. Home Assistant derives the entity ID from the event name (you can change it under the entity's settings), and the unique ID stays stable when you rename or edit the event.

- **State:** `true` when the event is within its `soon` threshold (or on the day itself), otherwise `false`.
- **Attributes:**
  - `full_name` — human-readable text, e.g. *Mors fødselsdag (46 år) om 14 dage*
  - `name` — event name
  - `type` — `birthday`, `anniversary`, or `event`
  - `age` — calculated age / anniversary years, or `null`
  - `days_remaining` — days until the next occurrence, or `null` when inactive
  - `soon` — same value as the state
  - `soon_threshold` — threshold in days
  - `event_date` — next occurrence (`YYYY-MM-DD`), or `null` when inactive
  - `original_date` — configured birth/wedding/event date when a year was supplied, otherwise `null`
- **Entity picture:** if `picture` is set, `entity_picture` points to it. Otherwise the icon is chosen by type: `mdi:cake-variant`, `mdi:ring`, or `mdi:calendar-star`.

When an event is disabled or a one-time event has passed, the sensor shows `false` and `full_name: "No event"` (or `"Ingen begivenhed"`). The remaining values are `null`, except `name`, `type`, `soon_threshold`, `full_name`, and `soon`.

The integration recomputes all events every hour, at midnight, and whenever an event is added, edited, or removed.

## Dashboard examples

### Tile card with the readable text

```yaml
type: tile
entity: sensor.moms_birthday
name: Mom
show_entity_picture: true
state_content:
  - full_name
visibility:
  - condition: state
    entity: sensor.moms_birthday
    state: "true"
```

`state_content` shows the `full_name` attribute instead of the raw `true`/`false` state. The `visibility` condition hides the card until the event is within its `soon` threshold.

### Entities card

```yaml
type: entities
title: Upcoming events
entities:
  - type: attribute
    entity: sensor.moms_birthday
    attribute: full_name
    name: Mom
  - type: attribute
    entity: sensor.wedding_anniversary
    attribute: full_name
    name: Wedding anniversary
```

### Conditional card

```yaml
type: conditional
conditions:
  - condition: state
    entity: sensor.moms_birthday
    state: "true"
card:
  type: tile
  entity: sensor.moms_birthday
  state_content:
    - full_name
```

## Automations

Notify on the day itself:

```yaml
automation:
  - alias: It's Mom's birthday
    triggers:
      - trigger: template
        value_template: >-
          {{ state_attr('sensor.moms_birthday', 'days_remaining') == 0 }}
    actions:
      - action: notify.mobile_app_your_phone
        data:
          title: Mom's birthday
          message: "{{ state_attr('sensor.moms_birthday', 'full_name') }}"
```

Notify a week ahead:

```yaml
automation:
  - alias: Mom's birthday is coming up
    triggers:
      - trigger: template
        value_template: >-
          {{ state_attr('sensor.moms_birthday', 'days_remaining') == 7 }}
    actions:
      - action: notify.mobile_app_your_phone
        data:
          message: "{{ state_attr('sensor.moms_birthday', 'full_name') }}"
```

## Pictures

1. Put the image in `config/www/` (for example `config/www/pictures/mom.jpg`).
2. In the event, set **Picture path** to `/local/pictures/mom.jpg`.
3. On a Tile card, enable **Show entity picture**.

## Language

Set the language in the global settings entry (**Configure** on the Event Countdown entry):

- **Automatic** follows **Settings → System → General → Language** in Home Assistant.
- **English** and **Danish (Dansk)** force the `full_name` text.
- The sensor state is language-independent; only `full_name` changes with the language.

Changing the language reloads the sensors. If you use Automatic and change Home Assistant's language, reload the integration or restart Home Assistant.

## Privacy

Everything runs locally. Event names, dates, pictures, and calculated values stay in your Home Assistant installation. The integration makes no network requests and has no cloud dependency. See [PRIVACY.md](PRIVACY.md).

## Troubleshooting

### The card shows `true`/`false` instead of the text

Use a Tile card with `state_content: [full_name]`, or an Entities card with `type: attribute` and `attribute: full_name`. The raw state is intentionally `true`/`false` so it can drive visibility conditions.

### The sensor is `false` although the event is in the future

Check the event's **Show as upcoming within (days)** value. The state only becomes `true` inside that window. Set it to `365` to always show recurring events.

### The picture does not appear

The path must point to a file inside Home Assistant's `www` folder and start with `/local/`. For example, `config/www/pictures/mom.jpg` is `/local/pictures/mom.jpg`.

### A birthday shows the wrong age

The **Year (optional)** field must be the birth year, not the year of the next party. For anniversaries, use the wedding year.

### 29 February

In non-leap years, a 29 February event is observed on 28 February. This keeps the countdown and age calculation working in every year.

### Logs

Enable debug logging for `custom_components.event_countdown` if you need details:

```yaml
logger:
  logs:
    custom_components.event_countdown: debug
```

## Removing the integration

1. Go to **Settings → Devices & services → Event Countdown**.
2. Delete each event you no longer need, then delete the global settings entry.
3. If the integration was installed manually, remove `config/custom_components/event_countdown/`. In HACS or the Marketplace, use **Remove** / **Uninstall** instead.
4. Restart Home Assistant.

Normal Home Assistant backup retention applies after removal.

## Versioning and releases

The public version is SemVer (`MAJOR.MINOR.PATCH`). `build.json` also tracks an internal, monotonically increasing build number and the combined `full_version` (`MAJOR.MINOR.PATCH+build.N`). The manifest version matches the public version. Releases are built by GitHub Actions as `event_countdown.zip`, with `manifest.json` at the archive root, so Marketplace and HACS can install them directly.

## Credits

- Maintainer and current developer: [@allanpersson](https://github.com/allanpersson)
- Original developer: [@CagosDk](https://github.com/CagosDk), who created the original Event Countdown integration this project is based on.

## License

[MIT](LICENSE)
