const WEEK_CARD = "shift-schedule-week-card";
const LIST_CARD = "shift-schedule-list-card";
const DOMAIN = "shift_schedule";
const DAYS_PER_WEEK = 7;
const DEFAULT_LIST_DAYS = 14;
const MAX_LIST_DAYS = 60;
const RETRY_MILLISECONDS = 10000;
const FALLBACK_TIMES = { start: "08:00", end: "16:00" };

const TEXTS = {
  en: {
    add: "+ Shift",
    changedElsewhere: "Not saved, because the day was changed elsewhere in the meantime",
    close: "Close",
    date: "Date",
    days: "Number of days",
    discard: "Discard",
    edit: "Tap to edit",
    editShifts: "Edit shifts",
    end: "End",
    entity: "Schedule",
    free: "Free",
    incomplete: "Enter start and end.",
    listDescription: "The next days at a glance, with start and end.",
    listName: "Shift list",
    loadFailed: "The shifts could not be loaded.",
    loading: "Loading shifts…",
    makeFree: "Free",
    nextDay: "Ends the next day",
    nextWeek: "Next week",
    previousWeek: "Previous week",
    save: "Save",
    saveFailed: "Not saved",
    saving: "Saving…",
    several: "Several shifts, edit them in the calendar",
    start: "Start",
    thisWeek: "Go to this week",
    title: "Title",
    unavailable: "This schedule is not available.",
    unsaved: "Unsaved changes",
    weekDescription: "Enter the shifts of a week, day by day.",
    weekName: "Shift week",
    weekday: "Weekday",
  },
  de: {
    add: "+ Schicht",
    changedElsewhere: "Nicht gespeichert, weil der Tag inzwischen anderswo geändert wurde",
    close: "Schließen",
    date: "Datum",
    days: "Anzahl der Tage",
    discard: "Verwerfen",
    edit: "Antippen zum Bearbeiten",
    editShifts: "Schichten bearbeiten",
    end: "Ende",
    entity: "Schichtplan",
    free: "frei",
    incomplete: "Beginn und Ende eingeben.",
    listDescription: "Die nächsten Tage auf einen Blick, mit Beginn und Ende.",
    listName: "Schichtliste",
    loadFailed: "Die Schichten konnten nicht geladen werden.",
    loading: "Schichten werden geladen…",
    makeFree: "frei",
    nextDay: "Endet am nächsten Tag",
    nextWeek: "Nächste Woche",
    previousWeek: "Vorherige Woche",
    save: "Speichern",
    saveFailed: "Nicht gespeichert",
    saving: "Wird gespeichert…",
    several: "Mehrere Schichten, im Kalender bearbeiten",
    start: "Beginn",
    thisWeek: "Zu dieser Woche",
    title: "Titel",
    unavailable: "Dieser Schichtplan ist nicht verfügbar.",
    unsaved: "Nicht gespeicherte Änderungen",
    weekDescription: "Die Schichten einer Woche Tag für Tag eintragen.",
    weekName: "Schichtwoche",
    weekday: "Wochentag",
  },
};

const SHARED_STYLES = `
  .striped > :nth-child(odd) { background-color: var(--table-row-background-color); }
  .striped > :nth-child(even) { background-color: var(--table-row-alternative-background-color); }
  .free { color: var(--success-color, green); }
  .shift { color: var(--error-color, red); }
  .weekend { font-weight: bold; }
  .error { color: var(--error-color, red); margin-top: 8px; }
    [hidden] { display: none !important; }
`;

const LIST_STYLES = `
  .content { padding: 0 16px 12px; }
  .content.untitled { padding-top: 12px; }
  table { width: 100%; border-collapse: collapse; line-height: 1.5; }
  th { font-weight: normal; font-size: 0.85em; color: var(--secondary-text-color); }
  th, td { text-align: left; padding: 2px 8px; white-space: nowrap; }
  .today td:first-child { text-decoration: underline; }
  .editable { cursor: pointer; }
  .editable:focus-visible { outline: 2px solid var(--primary-color); }
  .unsaved { margin-top: 8px; color: var(--primary-text-color); font-weight: bold; }
  dialog {
    box-sizing: border-box; width: min(480px, calc(100vw - 16px)); max-width: none;
    max-height: calc(100dvh - 16px); padding: 0; overflow: auto; color: var(--primary-text-color);
    background: var(--ha-card-background, var(--card-background-color)); border: none;
    border-radius: var(--ha-card-border-radius, 12px); --ha-card-border-width: 0; --ha-card-box-shadow: none;
  }
  dialog::backdrop { background: rgba(0, 0, 0, 0.5); }
  .bar { display: flex; align-items: center; justify-content: space-between; padding: 8px 8px 0 16px; font-size: 1.25em; }
  .close:disabled { opacity: 0.5; cursor: default; }
  .close { width: 40px; height: 40px; font-size: 24px; color: inherit; background: none; border: none; cursor: pointer; }
`;

const WEEK_STYLES = `
  .content { padding: 0 16px 16px; container-type: inline-size; }
  .week { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
  .week.untitled { padding-top: 12px; }
  button {
    font: inherit; color: var(--primary-text-color); cursor: pointer; min-height: 40px; padding: 0 12px;
    background: none; border: 1px solid var(--divider-color); border-radius: 8px;
  }
  button:disabled { opacity: 0.5; cursor: default; }
  button:focus-visible, input:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  .week button { border: none; }
  .step { font-size: 24px; min-width: 40px; }
  .day {
    display: grid; grid-template-columns: 6em minmax(0, 1fr) auto; align-items: center; gap: 0 8px;
    min-height: 48px; padding: 4px 8px;
    border-left: 3px solid transparent;
  }
  .day.today .date { text-decoration: underline; }
  .day.changed { border-left-color: var(--primary-color); }
  .date { white-space: nowrap; }
  .times { display: flex; align-items: center; gap: 4px; }
  input {
    font: inherit; color: inherit; box-sizing: border-box; min-width: 0; flex: 0 1 8.5em; height: 40px; padding: 0 4px;
    background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 8px;
  }
  input:invalid { border-color: var(--warning-color, orange); }
  .value { grid-column: 2; grid-row: 1; }
  .toggle { grid-column: 3; grid-row: 1; }
  .hint { grid-column: 2 / -1; font-size: 0.85em; font-weight: normal; color: var(--secondary-text-color); }
  .actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 12px; }
  .save { background: var(--primary-color); color: var(--text-primary-color); border-color: transparent; }
  @container (max-width: 440px) {
    .day.editing .value { grid-column: 1 / -1; grid-row: 2; padding: 4px 0; }
    .day.editing .hint { grid-column: 1 / -1; }
    .day.editing input { flex-grow: 1; }
  }
`;

const texts = (hass) => {
  const language = hass?.locale?.language ?? hass?.language ?? document.documentElement.lang ?? "en";
  return TEXTS[language.split("-")[0]] ?? TEXTS.en;
};

// Days are plain YYYY-MM-DD strings, calculated in UTC so that neither the browser's zone nor a clock change moves them.
const addDays = (day, count) => {
  const date = new Date(`${day}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + count);
  return date.toISOString().slice(0, 10);
};

const weekday = (day) => new Date(`${day}T00:00:00Z`).getUTCDay();

const mondayOf = (day) => addDays(day, -((weekday(day) + 6) % DAYS_PER_WEEK));

const todayIn = (timeZone) =>
  new Intl.DateTimeFormat("en-CA", { timeZone, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());

const formatDay = (day, language, options) =>
  new Intl.DateTimeFormat(language, { timeZone: "UTC", ...options }).format(new Date(`${day}T00:00:00Z`));

const sameTimes = (one, other) => one?.start === other?.start && one?.end === other?.end;

const shiftsOn = (day, events) =>
  events
    .filter((event) => event.start.slice(0, 10) === day)
    .map((event) => ({ start: event.start.slice(11, 16), end: event.end.slice(11, 16) }));

const sameShifts = (some, others) =>
  some.length === others.length && some.every((times, index) => sameTimes(times, others[index]));

const formatShortDay = (day, language) =>
  `${formatDay(day, language, { weekday: "short" })} ${formatDay(day, language, { day: "2-digit", month: "2-digit" })}`;

const element = (tag, properties = {}, children = []) => {
  const node = Object.assign(document.createElement(tag), properties);
  node.append(...children);
  return node;
};

/** Follows the calendar of one schedule; a card says which days it shows and draws them. */
class ShiftScheduleCard extends HTMLElement {
  static fields = [];
  _loaded = false;
  _available = false;
  _loadError = "";
  _subscription = 0;

  static getStubConfig(hass) {
    const entity = Object.values(hass.entities ?? {}).find(
      (entry) => entry.platform === DOMAIN && entry.entity_id.startsWith("calendar."),
    );
    return { entity: entity?.entity_id ?? "" };
  }

  static getConfigForm() {
    const labels = texts(document.querySelector("home-assistant")?.hass);
    return {
      schema: [
        { name: "entity", required: true, selector: { entity: { filter: { integration: DOMAIN, domain: "calendar" } } } },
        { name: "title", selector: { text: {} } },
        ...this.fields,
      ],
      computeLabel: (field) => labels[field.name],
    };
  }

  setConfig(config) {
    if (!config.entity?.startsWith("calendar.")) {
      throw new Error("Set 'entity' to the calendar of a shift schedule, like calendar.alex");
    }
    const previous = this._config;
    this._config = config;
    if (previous) {
      this._configChanged(previous);
      this._subscribe();
    }
    this._render();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    const state = hass.states[this._config.entity];
    const available = state !== undefined && state.state !== "unavailable";
    const becameAvailable = available && !this._available;
    this._available = available;
    if (this._dayPassed(todayIn(hass.config.time_zone)) || becameAvailable) {
      this._subscribe();
    }
    if (
      previous?.states[this._config.entity] !== state ||
      previous?.locale !== hass.locale ||
      previous?.themes !== hass.themes ||
      previous?.config !== hass.config
    ) {
      this._render();
    }
  }

  connectedCallback() {
    if (this._hass) {
      this._subscribe();
    }
  }

  disconnectedCallback() {
    this._unsubscribe();
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _configChanged() {}

  get _status() {
    const labels = texts(this._hass);
    return this._available ? this._loadError || labels.loading : labels.unavailable;
  }

  _unsubscribe() {
    clearTimeout(this._retry);
    this._subscription += 1;
    this._stop?.();
    this._stop = undefined;
  }

  async _subscribe() {
    this._unsubscribe();
    if (!this.isConnected || !this._available) {
      return;
    }
    const subscription = this._subscription;
    const days = this._days;
    this._loaded = false;
    this._render();
    try {
      const stop = await this._hass.connection.subscribeMessage(
        ({ events }) => {
          if (subscription === this._subscription) {
            // Without a list the calendar could not be read; showing the days as free would invite overwriting them.
            if (!events) {
              this._loadFailed(texts(this._hass).loadFailed);
              return;
            }
            this._loaded = true;
            this._loadError = "";
            this._receive(days, events);
            this._render();
          }
        },
        {
          type: "calendar/event/subscribe",
          entity_id: this._config.entity,
          start: `${days[0]}T00:00:00`,
          end: `${addDays(days.at(-1), 1)}T00:00:00`,
        },
      );
      if (subscription === this._subscription) {
        this._stop = stop;
      } else {
        stop();
      }
    } catch (error) {
      if (subscription === this._subscription) {
        this._loadFailed(error.message);
      }
    }
  }

  _loadFailed(message) {
    this._loaded = false;
    this._loadError = message;
    clearTimeout(this._retry);
    this._retry = setTimeout(() => this._subscribe(), RETRY_MILLISECONDS);
    this._render();
  }

}

class ShiftScheduleWeekCard extends ShiftScheduleCard {
  _saved = new Map();
  _changes = new Map();
  _changedElsewhere = new Set();
  _saving = false;
  _error = "";

  getCardSize() {
    return 9;
  }

  get _days() {
    return Array.from({ length: DAYS_PER_WEEK }, (_, offset) => addDays(this._monday, offset));
  }

  /** The week shown stays when midnight passes, so that nobody loses the place while typing. */
  _dayPassed(today) {
    this._monday ??= mondayOf(today);
    return false;
  }

  _configChanged(previous) {
    if (previous.entity !== this._config.entity) {
      this._saved.clear();
      this._changes.clear();
      this._clearErrors();
      this._loadError = "";
      this._lastTimes = undefined;
    }
  }

  _receive(days, events) {
    for (const day of days) {
      const shifts = shiftsOn(day, events);
      if (this._changes.has(day)) {
        if (shifts.length < 2 && sameTimes(shifts[0], this._changes.get(day))) {
          this._changes.delete(day);
        } else if (!sameShifts(shifts, this._saved.get(day) ?? [])) {
          this._changes.delete(day);
          this._changedElsewhere.add(day);
        }
      }
      this._saved.set(day, shifts);
    }
  }

  _clearErrors() {
    this._error = "";
    this._changedElsewhere.clear();
  }

  _edit(day, times) {
    this._clearErrors();
    if (times?.start && times.end) {
      this._lastTimes = times;
    }
    if (sameTimes(this._saved.get(day)?.[0], times)) {
      this._changes.delete(day);
    } else {
      this._changes.set(day, times);
    }
    this._render();
  }

  _current(day) {
    return this._changes.has(day) ? this._changes.get(day) : (this._saved.get(day)?.[0] ?? null);
  }

  get _storageKey() {
    return `${WEEK_CARD}:${this._config.entity}`;
  }

  _suggestedTimes() {
    if (this._lastTimes) {
      return { ...this._lastTimes };
    }
    try {
      return { ...FALLBACK_TIMES, ...JSON.parse(localStorage.getItem(this._storageKey)) };
    } catch {
      return { ...FALLBACK_TIMES };
    }
  }

  _showWeek(monday) {
    this._monday = monday;
    this._clearErrors();
    this._subscribe();
  }

  /** Join neighbouring days, because one action call enters any number of days in a row. */
  _changedRuns(days = [...this._changes.keys()].sort()) {
    const runs = [];
    for (const day of days.filter((changed) => this._changes.has(changed))) {
      const run = runs.at(-1);
      if (run && addDays(run.at(-1), 1) === day) {
        run.push(day);
      } else {
        runs.push([day]);
      }
    }
    return runs;
  }

  /** Unlike the week buttons, this keeps the errors: a save may have failed while the editor was closed. */
  showWeekOf(day) {
    this._monday = mondayOf(day);
    this._subscribe();
  }

  get saving() {
    return this._saving;
  }

  get problem() {
    const labels = texts(this._hass);
    const language = this._hass?.locale?.language ?? "en";
    const days = [...this._changedElsewhere].sort().map((day) => formatShortDay(day, language));
    return [days.length && `${labels.changedElsewhere}: ${days.join(", ")}`, this._error].filter(Boolean).join(" ");
  }

  dismissProblem() {
    this._clearErrors();
    this._render();
  }

  get unsavedDays() {
    return this._changes.size;
  }

  async _save() {
    this._saving = true;
    this._clearErrors();
    this._render();
    this.dispatchEvent(new CustomEvent("shifts-saving"));
    try {
      const { config_entry_id } = await this._hass.callWS({
        type: "config/entity_registry/get",
        entity_id: this._config.entity,
      });
      for (const run of this._changedRuns()) {
        await this._saveRun(config_entry_id, run);
      }
      this._rememberTimes();
    } catch (error) {
      this._error = `${texts(this._hass).saveFailed}: ${error.message}`;
    }
    this._saving = false;
    this._render();
    this.dispatchEvent(new CustomEvent("shifts-saved"));
  }

  async _saveRun(config_entry_id, days) {
    // Weeks that are not shown get no updates, so read the days again before replacing them.
    const { response } = await this._hass.callWS({
      type: "call_service",
      domain: DOMAIN,
      service: "get_shifts",
      service_data: { config_entry_id, start_date: days[0], days: days.length },
      return_response: true,
    });
    this._receive(days, response.shifts);

    // A day can drop out of the changes during each call, so what is left is worked out anew before the next one.
    for (let [run] = this._changedRuns(days); run; [run] = this._changedRuns(days)) {
      const entered = run.map((day) => [day, this._changes.get(day)]);
      await this._hass.callService(
        DOMAIN,
        "set_shifts",
        {
          config_entry_id,
          start_date: run[0],
          shifts: entered.map(([, times]) => (times ? `${times.start}-${times.end}` : "-")).join(", "),
        },
        undefined,
        false,
      );
      for (const [day, times] of entered) {
        if (this._changes.delete(day)) {
          this._saved.set(day, times ? [times] : []);
        }
      }
    }
  }

  _rememberTimes() {
    if (!this._lastTimes) {
      return;
    }
    try {
      localStorage.setItem(this._storageKey, JSON.stringify(this._lastTimes));
    } catch {
      // Without storage only the suggestion is lost; the shifts are saved.
    }
  }

  _build() {
    const button = (className, onclick) => element("button", { type: "button", className, onclick });
    const parts = {
      card: document.createElement("ha-card"),
      previous: button("step", () => this._showWeek(addDays(this._monday, -DAYS_PER_WEEK))),
      range: button("range", () => this._showWeek(mondayOf(todayIn(this._hass.config.time_zone)))),
      next: button("step", () => this._showWeek(addDays(this._monday, DAYS_PER_WEEK))),
      message: element("div", { className: "message" }),
      error: element("div", { className: "error", role: "alert" }),
      discard: button("discard", () => {
        this._changes.clear();
        this._clearErrors();
        this._render();
      }),
      save: button("save", () => this._save()),
      rows: Array.from({ length: DAYS_PER_WEEK }, (_, index) => this._buildRow(index)),
    };
    parts.previous.textContent = "‹";
    parts.next.textContent = "›";
    parts.week = element("div", { className: "week" }, [parts.previous, parts.range, parts.next]);
    parts.days = element(
      "div",
      { className: "days striped" },
      parts.rows.map((row) => row.root),
    );
    parts.actions = element("div", { className: "actions" }, [parts.discard, parts.save]);
    parts.card.append(
      element("div", { className: "content" }, [parts.week, parts.message, parts.days, parts.error, parts.actions]),
    );
    this.attachShadow({ mode: "open" }).append(element("style", { textContent: SHARED_STYLES + WEEK_STYLES }), parts.card);
    return parts;
  }

  _buildRow(index) {
    const day = () => this._days[index];
    const input = (key) =>
      element("input", {
        type: "time",
        required: true,
        oninput: (event) => this._edit(day(), { ...this._current(day()), [key]: event.target.value }),
      });
    const row = {
      date: element("span", { className: "date" }),
      start: input("start"),
      end: input("end"),
      free: element("span"),
      toggle: element("button", {
        type: "button",
        className: "toggle",
        onclick: () => this._edit(day(), this._current(day()) ? null : this._suggestedTimes()),
      }),
      hint: element("span", { className: "hint" }),
    };
    row.times = element("span", { className: "times" }, [row.start, "–", row.end]);
    row.root = element("div", { className: "day" }, [
      row.date,
      element("span", { className: "value" }, [row.times, row.free]),
      row.toggle,
      row.hint,
    ]);
    return row;
  }

  _render() {
    if (!this._hass || !this._config || !this._monday) {
      return;
    }
    this._parts ??= this._build();
    const parts = this._parts;
    const labels = texts(this._hass);
    const language = this._hass.locale?.language ?? "en";
    const week = this._days;
    const shortDate = { day: "2-digit", month: "2-digit" };
    const { title } = this._config;

    this.style.colorScheme = this._hass.themes?.darkMode ? "dark" : "light";
    parts.card.header = title;
    parts.week.classList.toggle("untitled", !title);
    parts.range.textContent = `${formatDay(week[0], language, shortDate)} – ${formatDay(week.at(-1), language, shortDate)}`;
    parts.range.title = labels.thisWeek;
    parts.previous.setAttribute("aria-label", labels.previousWeek);
    parts.next.setAttribute("aria-label", labels.nextWeek);
    parts.previous.disabled = parts.range.disabled = parts.next.disabled = this._saving || !this._available;

    const ready = this._available && this._loaded;
    parts.message.hidden = ready;
    parts.message.textContent = this._status;
    parts.days.hidden = !ready;
    parts.rows.forEach((row, index) => this._renderRow(row, week[index], labels, language));

    const { problem } = this;
    parts.error.hidden = !problem;
    parts.error.textContent = problem;
    const changes = [...this._changes.values()];
    parts.actions.hidden = !this._available;
    parts.discard.hidden = !changes.length;
    parts.discard.disabled = this._saving;
    parts.discard.textContent = labels.discard;
    parts.save.disabled =
      this._saving || !changes.length || changes.some((times) => times && !(times.start && times.end));
    parts.save.textContent = this._saving ? labels.saving : labels.save + (changes.length ? ` (${changes.length})` : "");
  }

  _renderRow(row, day, labels, language) {
    const saved = this._saved.get(day) ?? [];
    const several = saved.length > 1;
    const times = this._current(day);
    const date = formatShortDay(day, language);
    const incomplete = times && !(times.start && times.end);

    row.root.classList.toggle("free", !times);
    row.root.classList.toggle("shift", Boolean(times));
    row.root.classList.toggle("editing", Boolean(times) && !several);
    row.root.classList.toggle("weekend", weekday(day) % 6 === 0);
    row.root.classList.toggle("today", day === todayIn(this._hass.config.time_zone));
    row.root.classList.toggle("changed", this._changes.has(day));
    row.date.textContent = date;

    row.times.hidden = !times || several;
    for (const key of ["start", "end"]) {
      const value = times?.[key] ?? "";
      if (row[key].value !== value) {
        row[key].value = value;
      }
      row[key].disabled = this._saving;
      row[key].setAttribute("aria-label", `${date} ${labels[key]}`);
    }
    row.free.hidden = Boolean(times) && !several;
    row.free.textContent = several ? saved.map((shift) => `${shift.start}–${shift.end}`).join(", ") : labels.free;
    row.toggle.hidden = several;
    row.toggle.disabled = this._saving;
    row.toggle.textContent = times ? labels.makeFree : labels.add;
    row.toggle.setAttribute("aria-label", `${date} ${row.toggle.textContent}`);

    let hint = "";
    if (several) {
      hint = labels.several;
    } else if (incomplete) {
      hint = labels.incomplete;
    } else if (times && times.end <= times.start) {
      hint = labels.nextDay;
    }
    row.hint.hidden = !hint;
    row.hint.textContent = hint;
  }
}

class ShiftScheduleListCard extends ShiftScheduleCard {
  static fields = [
    { name: "days", selector: { number: { min: 1, max: MAX_LIST_DAYS, mode: "box" } } },
    { name: "edit", default: true, selector: { boolean: {} } },
  ];
  _rows = [];

  setConfig(config) {
    const days = config.days ?? DEFAULT_LIST_DAYS;
    if (!Number.isInteger(days) || days < 1 || days > MAX_LIST_DAYS) {
      throw new Error(`Set 'days' to a whole number from 1 to ${MAX_LIST_DAYS}`);
    }
    super.setConfig(config);
  }

  set hass(hass) {
    super.hass = hass;
    if (this._editor?.isConnected) {
      this._editor.hass = hass;
    }
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this._closeEditor();
  }

  _configChanged(previous) {
    if (previous.entity !== this._config.entity) {
      this._closeEditor();
      this._editor = undefined;
    }
  }

  get _editable() {
    return this._config.edit !== false && this._available && this._loaded;
  }

  _openEditor(day) {
    if (!this._editable || this._dialog.open) {
      return;
    }
    if (!this._editor) {
      const editor = document.createElement(WEEK_CARD);
      editor.setConfig({ entity: this._config.entity });
      editor.addEventListener("shifts-saving", () => this._render());
      editor.addEventListener("shifts-saved", () => {
        if (!editor.problem && this._editor === editor) {
          this._closeEditor();
        }
        this._render();
      });
      this._editor = editor;
    }
    const labels = texts(this._hass);
    this._dialogTitle.textContent = this._config.title || labels.editShifts;
    this._dialog.setAttribute("aria-label", labels.editShifts);
    this._closeButton.setAttribute("aria-label", labels.close);
    this._editor.hass = this._hass;
    this._editor.showWeekOf(day);
    this._dialog.append(this._editor);
    this._dialog.showModal();
    this._render();
  }

  /** Closing waits for a running save, so that its outcome is seen; what the open dialog showed needs no repeating. */
  _dismissEditor() {
    if (this._editor.saving) {
      return;
    }
    this._editor.dismissProblem();
    this._closeEditor();
  }

  /** The editor outlives its dialog, so that closing it by mistake does not lose what was entered. */
  _closeEditor() {
    this._dialog?.close();
    this._editor?.remove();
    this._render();
  }

  _build() {
    this._card = element("ha-card", {
      onclick: (event) => this._openEditor(event.composedPath().find((node) => node.dataset?.day)?.dataset.day ?? this._today),
      onkeydown: (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          this._openEditor(this._today);
        }
      },
    });
    this._content = document.createElement("div");
    this._card.append(this._content);
    this._dialogTitle = document.createElement("span");
    this._closeButton = element("button", {
      type: "button",
      className: "close",
      textContent: "×",
      onclick: () => this._dismissEditor(),
    });
    this._dialog = element(
      "dialog",
      {
        // The browser may close the dialog without asking, so this keeps the errors for the list to show.
        onclose: () => this._dialog.open || this._closeEditor(),
        oncancel: (event) => {
          event.preventDefault();
          this._dismissEditor();
        },
        onclick: (event) => {
          if (event.target === this._dialog) {
            this._dismissEditor();
          }
        },
      },
      [element("div", { className: "bar" }, [this._dialogTitle, this._closeButton])],
    );
    this.attachShadow({ mode: "open" }).append(
      element("style", { textContent: SHARED_STYLES + LIST_STYLES }),
      this._card,
      this._dialog,
    );
  }

  getCardSize() {
    return 2 + Math.ceil(this._days.length / 2);
  }

  get _days() {
    const today = this._today ?? todayIn(this._hass?.config.time_zone);
    return Array.from({ length: this._config.days ?? DEFAULT_LIST_DAYS }, (_, offset) => addDays(today, offset));
  }

  _dayPassed(today) {
    const passed = this._today !== undefined && this._today !== today;
    this._today = today;
    return passed;
  }

  _receive(days, events) {
    this._rows = days.flatMap((day) => {
      const shifts = shiftsOn(day, events);
      return shifts.length ? shifts.map((times) => ({ day, times })) : [{ day }];
    });
  }

  _render() {
    if (!this._hass || !this._config) {
      return;
    }
    if (!this._card) {
      this._build();
    }
    const labels = texts(this._hass);
    this._card.header = this._config.title;
    this._content.className = this._config.title ? "content" : "content untitled";
    if (!this._available || !this._loaded) {
      this._content.textContent = this._status;
    } else {
      this._content.replaceChildren(this._table(labels));
    }
    this._closeButton.disabled = Boolean(this._editor?.saving);
    if (this._editor && !this._dialog.open) {
      const { problem, unsavedDays } = this._editor;
      if (problem) {
        this._content.append(element("div", { className: "error", role: "alert", textContent: problem }));
      }
      if (unsavedDays) {
        this._content.append(
          element("div", { className: "unsaved", textContent: `${labels.unsaved}: ${unsavedDays}` }),
        );
      }
    }
    this._card.classList.toggle("editable", this._editable);
    if (this._editable) {
      this._card.tabIndex = 0;
      this._card.setAttribute("aria-label", labels.editShifts);
    } else {
      this._card.removeAttribute("tabindex");
      this._card.removeAttribute("aria-label");
    }
  }

  _table(labels) {
    const language = this._hass.locale?.language ?? "en";
    const row = (tag, cells, className = "") =>
      element(
        "tr",
        { className },
        cells.map((textContent) => element(tag, { textContent })),
      );
    const rows = this._rows.map(({ day, times }) => {
      const tableRow = row(
        "td",
        [
          formatDay(day, language, { day: "2-digit", month: "2-digit" }),
          formatDay(day, language, { weekday: "long" }),
          times?.start ?? labels.free,
          times?.end ?? "",
        ],
        [times ? "shift" : "free", weekday(day) % 6 === 0 && "weekend", day === this._today && "today"]
          .filter(Boolean)
          .join(" "),
      );
      tableRow.dataset.day = day;
      return tableRow;
    });
    return element("table", {}, [
      element("thead", {}, [row("th", [labels.date, labels.weekday, labels.start, labels.end])]),
      element("tbody", { className: "striped" }, rows),
    ]);
  }
}

const register = (type, card, name, description) => {
  if (customElements.get(type)) {
    return;
  }
  customElements.define(type, card);
  window.customCards = window.customCards ?? [];
  window.customCards.push({
    type,
    name,
    description,
    preview: true,
    documentationURL: "https://github.com/Waschdel/shift-schedule",
  });
};

const pickerTexts = texts();
register(WEEK_CARD, ShiftScheduleWeekCard, pickerTexts.weekName, pickerTexts.weekDescription);
register(LIST_CARD, ShiftScheduleListCard, pickerTexts.listName, pickerTexts.listDescription);
