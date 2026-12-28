# Examples

The examples use a schedule named "Alex". Replace the entity IDs and the `config_entry_id` with your own.

## Dashboard

### The next days as a list

```yaml
type: calendar
initial_view: listWeek
entities:
  - calendar.alex
```

### The next days as a table, free days included

This uses the custom [flex-table-card](https://github.com/custom-cards/flex-table-card), which you install separately:

```yaml
type: custom:flex-table-card
title: Shifts
entities:
  - sensor.alex_upcoming_shifts
columns:
  - name: Day
    data: days.date
    modify: >-
      new Date(x + "T12:00").toLocaleDateString(undefined,
      {weekday: "short", day: "2-digit", month: "2-digit"})
  - name: Start
    data: days.start
    modify: 'x ? x.slice(11, 16) : ""'
  - name: End
    data: days.end
    modify: 'x ? x.slice(11, 16) : ""'
  - name: Shift
    data: days.shift
    modify: x || "Free"
```

### The table with coloured rows

The same card with shifts in red, free days in green and weekends in bold. The colours are under `css`:

```yaml
type: custom:flex-table-card
title: Shifts
entities:
  - sensor.alex_upcoming_shifts
css:
  "tbody tr:has(.shift)": "color: red;"
  "tbody tr:has(.free)": "color: green;"
  "tbody tr:has(.weekend)": "font-weight: bold;"
columns:
  - name: Date
    data: days
    modify: >-
      "<span class='" + (x.shift ? "shift" : "free")
      + (new Date(x.date + "T12:00").getDay() % 6 ? "" : " weekend") + "'>"
      + x.date.slice(8, 10) + "." + x.date.slice(5, 7) + ".</span>"
  - name: Weekday
    data: days.date
    modify: >-
      new Date(x + "T12:00").toLocaleDateString(undefined, {weekday: "long"})
  - name: Start
    data: days.start
    modify: 'x ? x.slice(11, 16) : "Free"'
  - name: End
    data: days.end
    modify: 'x ? x.slice(11, 16) : ""'
```

The weekday follows the browser's language. To fix it, replace `undefined` with a language code such as `"de-DE"`.

### Today and tomorrow

```yaml
type: entities
entities:
  - sensor.alex_shift_today
  - sensor.alex_shift_tomorrow
  - sensor.alex_next_shift_start
  - binary_sensor.alex_working
```

## Automations

### Wake-up light 60 minutes before the shift

```yaml
alias: Wake-up light before the shift
triggers:
  - trigger: calendar
    entity_id: calendar.alex
    event: start
    offset: "-1:00:00"
actions:
  - action: light.turn_on
    target:
      entity_id: light.bedroom
```

### Send the shifts of the next 7 days every Sunday

```yaml
alias: Weekly shift overview
triggers:
  - trigger: time
    at: "18:00:00"
    weekday: sun
actions:
  - action: shift_schedule.get_shifts
    data:
      config_entry_id: 01JG3T2Q6Z9K4V8P0N5R7X2M1A
      days: 7
    response_variable: plan
  - action: notify.notify
    data:
      message: >-
        {% for shift in plan.shifts %}
        {{ as_datetime(shift.start).strftime('%d.%m. %H:%M') }} - {{ as_datetime(shift.end).strftime('%H:%M') }}
        {% endfor %}
```

## Related Documentation

- [Configuration Reference](./CONFIGURATION.md) - All options and actions
- [Getting Started](./GETTING_STARTED.md) - Installation and initial setup
