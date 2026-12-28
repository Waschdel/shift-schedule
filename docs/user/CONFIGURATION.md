# Configuration Reference

## Setup

| Field    | Required | Description                                                     |
| -------- | -------- | --------------------------------------------------------------- |
| **Name** | Yes      | Whose schedule this is; it becomes the name of the calendar too |

Add the integration once per person. Each schedule has its own calendar, sensors, and shift types.

## Days in the plan

Under **Settings** → **Devices & Services** → **Shift Schedule** → **Configure**, you choose how many days the
`sensor.<name>_upcoming_shifts` sensor lists, including today: 1 to 60, 14 by default.

Its `days` attribute has one item per shift, and one for each day without a shift. Each item has `date`, `shift` (name
or times), `start`, and `end`; the last three are empty on a day without a shift. The attribute is not kept in the
history.

## Shift types

Shift types are optional. Under **Settings** → **Devices & Services** → **Shift Schedule** → **Configure**, you give
recurring times a short code:

| Field     | Example | Description                                                         |
| --------- | ------- | ------------------------------------------------------------------- |
| **Code**  | `F`     | What you type; no spaces, commas, or semicolons                     |
| **Name**  | `Früh`  | Shown in the calendar and the sensors                               |
| **Start** | `06:00` |                                                                     |
| **End**   | `14:00` | On the next day if it is not after the start, as with a night shift |

Shifts you already entered keep their times when you change or remove a shift type.

## Actions

### `shift_schedule.set_shifts`

| Parameter         | Required | Description                               |
| ----------------- | -------- | ----------------------------------------- |
| `config_entry_id` | Yes      | The schedule to change                    |
| `shifts`          | Yes      | One entry per day                         |
| `start_date`      | No       | The day of the first entry; default today |

Each entry is a time range (`06:00-14:00`, `6-14`), the code or name of a shift type, or `-` for a day without a shift.
Separate entries with commas, semicolons, spaces, or line breaks. A name that contains spaces works only in the
calendar; use the code here. Nothing between two commas is refused, so that no later shift moves to the wrong day.

Spaces around the dash of a time range need times with minutes: `6:00 - 14:00`, but `6-14`. A range can end at `24:00`
but not start there; use `00:00` on the next day. A shift that has no duration left because the clocks go forward is
refused.

The action replaces every shift that starts on the entered days. If one entry is not understood, nothing is changed.

### `shift_schedule.delete_shifts`

| Parameter         | Required | Description                                          |
| ----------------- | -------- | ---------------------------------------------------- |
| `config_entry_id` | Yes      | The schedule to change                               |
| `start_date`      | Yes      | The first day to clear                               |
| `end_date`        | No       | The last day to clear; default only the `start_date` |

### `shift_schedule.get_shifts`

| Parameter         | Required | Description                             |
| ----------------- | -------- | --------------------------------------- |
| `config_entry_id` | Yes      | The schedule to read                    |
| `start_date`      | No       | The first day; default today            |
| `days`            | No       | How many days, from 1 to 366; default 7 |

The response is a list `shifts`; each item has `date`, `name` (empty without a name), `start`, and `end`.

## Calendar

- An event with times becomes one shift, and its title the name. Without a name, the calendar shows the times.
- An all-day event needs times or a shift type as its title. Over several days, it becomes one shift per day.
- Repeating events are refused.

## Diagnostic data

**Download diagnostics** on the integration's page contains your shift types and the number of shifts. It does not
contain the name of the schedule or when the shifts are.

## Related Documentation

- [Getting Started](./GETTING_STARTED.md) - Installation and initial setup
- [Examples](./EXAMPLES.md) - Automation and dashboard examples
