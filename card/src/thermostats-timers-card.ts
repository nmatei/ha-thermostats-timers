import { LitElement, html, css, nothing, type TemplateResult } from 'lit';
import { fill, strings } from './i18n';
import {
  DEFAULT_DURATIONS,
  durationLabel,
  durations,
  formatRemaining,
  parseDurations,
  remainingSeconds,
  started,
  stepTemperature,
  temperatureRange,
  turn,
  working,
  twice,
} from './timers';

const DOMAIN = 'thermostats_timers';
const CARD = 'thermostats-timers-card';
/** Minutes the start button's ring shows while no timer runs. */
const IDLE_RING = 60;

interface CardConfig {
  type?: string;
  title?: string;
  /** Timer sensors to show, in this order; none means every device. */
  entities?: string[];
  /** Durations offered, in minutes. */
  durations?: number[];
}

interface HassEntity {
  state: string;
  attributes: Record<string, any>;
}

interface Hass {
  language?: string;
  locale?: { language?: string };
  states: Record<string, HassEntity>;
  entities?: Record<string, { platform?: string; device_id?: string | null }>;
  devices?: Record<string, { name?: string | null; name_by_user?: string | null }>;
  config?: { unit_system?: { temperature?: string } };
  formatEntityState?(stateObj: HassEntity): string;
  callService(
    domain: string,
    service: string,
    data?: Record<string, unknown>,
    target?: Record<string, unknown>,
  ): Promise<unknown>;
}

class ThermostatsTimersCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _now: { state: true },
    _confirm: { state: true },
    _open: { state: true },
    _busy: { state: true },
    _tune: { state: true },
    _tuneValue: { state: true },
    _error: { state: true },
  };

  hass?: Hass;
  private _config: CardConfig = {};
  /** Clock the countdowns are drawn from; ticks while a timer runs or an
      event is yet to start. */
  private _now = Date.now();
  /** Sensor whose "stop the timer?" question is open. */
  private _confirm: string | null = null;
  /** Sensor whose durations are shown, to start or change its timer. */
  private _open: string | null = null;
  /** Sensor whose temperature row is open, and the temperature it shows. */
  private _tune: string | null = null;
  private _tuneValue = 21;
  /** Sensor with an action on its way. */
  private _busy: string | null = null;
  private _error = '';
  private _tick: number | undefined;

  static getConfigElement(): HTMLElement {
    return document.createElement(`${CARD}-editor`);
  }

  static getStubConfig(hass: Hass): CardConfig {
    return { title: strings(hass.locale?.language ?? hass.language).default_title };
  }

  setConfig(config: CardConfig): void {
    this._config = { ...config };
    this._confirm = null;
    this._open = null;
    this._tune = null;
  }

  getCardSize(): number {
    return 1 + this._entities.length;
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    this._stopTick();
  }

  protected updated(): void {
    // A clock is needed only while something counts down, or to see an
    // event start: its sensor does not change at that moment.
    const running = this._entities.some((id) => {
      const attributes = this.hass?.states[id]?.attributes;
      return (
        attributes?.timer_ends_at ||
        (attributes?.calendar_starts_at && !started(attributes.calendar_starts_at, this._now))
      );
    });
    if (running && this.isConnected) {
      this._tick ??= window.setInterval(() => (this._now = Date.now()), 1000);
    } else {
      this._stopTick();
    }
  }

  private _stopTick(): void {
    window.clearInterval(this._tick);
    this._tick = undefined;
  }

  private get _t() {
    return strings(this.hass?.locale?.language ?? this.hass?.language);
  }

  /** The timer sensors shown: the configured ones, or all of the integration. */
  private get _entities(): string[] {
    const hass = this.hass;
    if (!hass) return [];
    if (this._config.entities?.length) return this._config.entities;
    return Object.keys(hass.states)
      .filter((id) => id.startsWith('sensor.') && this._isDevice(id))
      .sort((a, b) => this._name(a).localeCompare(this._name(b)));
  }

  private _isDevice(id: string): boolean {
    const registered = this.hass?.entities?.[id];
    if (registered?.platform) return registered.platform === DOMAIN;
    const attributes = this.hass?.states[id]?.attributes ?? {};
    return 'climate_entity' in attributes && 'timer_ends_at' in attributes;
  }

  private _name(id: string): string {
    const hass = this.hass!;
    const device = hass.devices?.[hass.entities?.[id]?.device_id ?? ''];
    const climate = hass.states[hass.states[id]?.attributes.climate_entity];
    return (
      device?.name_by_user ||
      device?.name ||
      climate?.attributes.friendly_name ||
      hass.states[id]?.attributes.friendly_name ||
      id
    );
  }

  // --- actions ---------------------------------------------------------------

  private async _call(id: string, service: string, data?: Record<string, unknown>): Promise<void> {
    if (!this.hass || this._busy) return;
    this._busy = id;
    this._error = '';
    try {
      await this.hass.callService(DOMAIN, service, data, { entity_id: id });
    } catch (err: any) {
      this._error = err?.message ?? String(err);
    } finally {
      this._busy = null;
    }
  }

  private _toggle(id: string): void {
    this._open = this._open === id ? null : id;
    this._confirm = null;
    this._tune = null;
  }

  /** Opens the temperature row at the set point the device has now. */
  private _toggleTune(id: string, current: number): void {
    this._open = null;
    this._confirm = null;
    if (this._tune === id) {
      this._tune = null;
      return;
    }
    this._tune = id;
    this._tuneValue = this._stepped(id, current, 0);
  }

  private _setTemperature(id: string, save: boolean): void {
    this._tune = null;
    void this._call(id, 'set_temperature', { temperature: this._tuneValue, save });
  }

  private _start(id: string, minutes: number): void {
    this._confirm = null;
    this._open = null;
    void this._call(id, 'start_timer', { minutes });
  }

  private async _stop(id: string): Promise<void> {
    await this._call(id, 'cancel_timer');
    this._confirm = null;
  }

  private _moreInfo(entityId: string | undefined): void {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent('hass-more-info', {
        detail: { entityId },
        bubbles: true,
        composed: true,
      }),
    );
  }

  // --- rendering -------------------------------------------------------------

  protected render(): TemplateResult {
    if (!this.hass) return html``;
    const t = this._t;
    const entities = this._entities;
    return html`
      <ha-card>
        ${this._config.title ? html`<h1 class="title">${this._config.title}</h1>` : nothing}
        <div class="devices">
          ${
            entities.length
              ? entities.map((id) => this._renderDevice(id))
              : html`<div class="message">${t.no_devices}</div>`
          }
        </div>
        ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
      </ha-card>
    `;
  }

  private _renderDevice(id: string): TemplateResult {
    const hass = this.hass!;
    const t = this._t;
    const sensor = hass.states[id];
    if (!sensor || !('climate_entity' in sensor.attributes)) {
      return html`<div class="device">
        <div class="message">${fill(t.not_found, { entity: id })}</div>
      </div>`;
    }
    const attributes = sensor.attributes;
    const climateId: string = attributes.climate_entity;
    const climate = hass.states[climateId];
    const name = this._name(id);
    const left = remainingSeconds(attributes.timer_ends_at, this._now);
    const busy = this._busy === id;
    const open = this._open === id;
    const until = attributes.calendar_ends_at
      ? fill(t.event_until, { time: this._formatTime(attributes.calendar_ends_at) })
      : '';
    const live = started(attributes.calendar_starts_at, this._now);

    // The icon shows what the climate entity does, not why: a timer whose
    // temperature is reached is not coloured, a thermostat's own schedule is.
    const running = working(climate?.state, climate?.attributes.hvac_action);

    // The save button is only an icon: its hover says what it does, and the
    // comfort temperature it replaces when that is another.
    const saveHint =
      typeof attributes.temperature === 'number' && attributes.temperature !== this._tuneValue
        ? `${t.temperature_save} · ${fill(t.comfort_now, { value: this._degrees(attributes.temperature) })}`
        : t.temperature_save;
    const setPoint = Number(
      climate?.attributes.temperature ?? attributes.temperature_override ?? attributes.temperature,
    );

    // A div, not a button: the set point inside it is a button of its own.
    return html`<div class="device ${running ? 'active' : ''}">
      <div class="who" @click=${() => this._moreInfo(climateId)}>
        ${
          attributes.device_icon
            ? html`<ha-icon .icon=${attributes.device_icon}></ha-icon>`
            : climate
              ? html`<ha-state-icon .hass=${hass} .stateObj=${climate}></ha-state-icon>`
              : html`<ha-icon icon="mdi:thermostat"></ha-icon>`
        }
        <span class="names">
          <button class="name">${name}</button>
          <span class="sub">${this._summary(climate, () => this._toggleTune(id, setPoint))}</span>
        </span>
        ${
          attributes.last_error
            ? html`<ha-icon
                class="warn"
                icon="mdi:alert-circle-outline"
                title=${attributes.last_error === 'unavailable' ? t.unavailable : attributes.last_error}
              ></ha-icon>`
            : nothing
        }
      </div>
      <div class="side">
        ${
          left > 0 || until
            ? html`<div class="when ${live ? 'live' : ''}">
                <div class="now">
                  ${
                    left > 0
                      ? html`<ha-icon class="clock" icon="mdi:timer-outline"></ha-icon>
                          <span class="left" title=${t.remaining}>${formatRemaining(left)}</span>`
                      : html`<span class="left until">${until}</span>`
                  }
                </div>
                ${
                  until
                    ? html`<div class="event" title=${until}>
                        <ha-icon icon="mdi:calendar-clock"></ha-icon>
                        ${
                          attributes.event_summary
                            ? html`<span>${attributes.event_summary}</span>`
                            : nothing
                        }
                      </div>`
                    : nothing
                }
              </div>`
            : nothing
        }
        ${
          left > 0
            ? html`<button
                class="round stop"
                title=${t.stop}
                aria-label=${t.stop}
                ?disabled=${busy}
                @click=${() => {
                  this._confirm = id;
                  this._open = null;
                  this._tune = null;
                }}
              >
                <ha-icon icon="mdi:close"></ha-icon>
              </button>`
            : nothing
        }
        <button
          class="round pick ${open ? 'on' : ''}"
          style="--turn:${turn(left > 0 && attributes.timer_minutes ? attributes.timer_minutes : IDLE_RING)}turn"
          title=${t.start}
          aria-label=${t.start}
          aria-expanded=${open ? 'true' : 'false'}
          ?disabled=${busy}
          @click=${() => this._toggle(id)}
        >
          <ha-icon icon="mdi:timer-plus-outline"></ha-icon>
        </button>
      </div>
      ${
        open
          ? html`<div class="hours">
              ${durations(this._config.durations).map((minutes) => {
                const label = durationLabel(minutes);
                const unit = label.unit === 'h' ? t.unit_h : t.unit_min;
                const on = left > 0 && attributes.timer_minutes === minutes;
                return html`<button
                  class="hour ${label.unit} ${twice(minutes) ? 'twice' : ''} ${on ? 'on' : ''}"
                  style="--turn:${turn(minutes)}turn"
                  aria-label=${fill(t.start_for, { name, value: label.value, unit })}
                  aria-pressed=${on ? 'true' : 'false'}
                  ?disabled=${busy}
                  @click=${() => this._start(id, minutes)}
                >
                  <span>${label.value}</span><span class="unit">${unit}</span>
                </button>`;
              })}
            </div>`
          : nothing
      }
      ${
        this._tune === id
          ? html`<div class="tune">
              <button
                class="round"
                title=${t.temperature_down}
                aria-label=${t.temperature_down}
                @click=${() => (this._tuneValue = this._stepped(id, this._tuneValue, -1))}
              >
                <ha-icon icon="mdi:minus"></ha-icon>
              </button>
              <span class="value" aria-live="polite">${this._degrees(this._tuneValue)}</span>
              <button
                class="round"
                title=${t.temperature_up}
                aria-label=${t.temperature_up}
                @click=${() => (this._tuneValue = this._stepped(id, this._tuneValue, 1))}
              >
                <ha-icon icon="mdi:plus"></ha-icon>
              </button>
              ${
                sensor.state !== 'idle'
                  ? html`<button
                      class="btn primary"
                      title=${t.temperature_now_hint}
                      ?disabled=${busy}
                      @click=${() => this._setTemperature(id, false)}
                    >
                      ${t.temperature_now}
                    </button>`
                  : nothing
              }
              <button
                class="round save"
                data-hint=${saveHint}
                aria-label=${saveHint}
                ?disabled=${busy}
                @click=${() => this._setTemperature(id, true)}
              >
                <ha-icon icon="mdi:content-save-outline"></ha-icon>
              </button>
              ${
                sensor.state === 'idle'
                  ? html`<button
                      class="round"
                      title=${t.temperature_cancel}
                      aria-label=${t.temperature_cancel}
                      @click=${() => (this._tune = null)}
                    >
                      <ha-icon icon="mdi:close"></ha-icon>
                    </button>`
                  : nothing
              }
            </div>`
          : nothing
      }
      ${
        left > 0 && this._confirm === id
          ? html`<div class="asking">
              <span class="question">${t.stop_question}</span>
              <button class="btn danger yes" ?disabled=${busy} @click=${() => this._stop(id)}>
                ${t.stop_yes}
              </button>
              <button class="btn no" @click=${() => (this._confirm = null)}>${t.stop_no}</button>
            </div>`
          : nothing
      }
    </div>`;
  }

  private get _unit(): string {
    return this.hass?.config?.unit_system?.temperature ?? '°C';
  }

  private _stepped(id: string, value: number, steps: number): number {
    const step = this.hass?.states[id]?.attributes.temperature_step;
    return stepTemperature(value, steps, temperatureRange(this._unit, step));
  }

  private _degrees(value: unknown): string {
    return typeof value === 'number' ? `${Math.round(value * 10) / 10} ${this._unit}` : '';
  }

  /** "20.5 °C → 21 °C · Heating": measured (bold), set point (opens the
      temperature row), what it is doing. */
  private _summary(climate: HassEntity | undefined, tune: () => void) {
    if (!climate) return nothing;
    const current = this._degrees(climate.attributes.current_temperature);
    const target = this._degrees(climate.attributes.temperature);
    const state = this.hass?.formatEntityState?.(climate) ?? climate.state;
    const t = this._t;
    return html`${current ? html`<span class="current">${current}</span> ` : nothing}${
      target
        ? html`${current ? '→ ' : ''}<button
              class="target"
              title=${t.change_temperature}
              aria-label=${t.change_temperature}
              @click=${(event: Event) => {
                event.stopPropagation();
                tune();
              }}
            >
              ${target}
            </button>`
        : nothing
    }${state ? `${current || target ? ' · ' : ''}${state}` : ''}`;
  }

  private _formatTime(iso: string): string {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return iso;
    const language = this.hass?.locale?.language ?? this.hass?.language;
    return date.toLocaleTimeString(language, { hour: '2-digit', minute: '2-digit' });
  }

  static styles = css`
    :host {
      display: block;
    }
    ha-card {
      padding: 12px 16px;
    }
    .title {
      margin: 0 0 4px;
      font-size: 1.3em;
      font-weight: 500;
      color: var(--primary-text-color);
    }
    .device {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 12px;
      padding: 10px 0;
    }
    .device + .device {
      border-top: 1px solid var(--divider-color, #444);
    }
    .who {
      flex: 1 1 100px;
      min-width: 0;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0;
      border: 0;
      background: none;
      font: inherit;
      color: var(--primary-text-color);
      text-align: left;
      cursor: pointer;
    }
    .who ha-state-icon,
    .who > ha-icon:first-child {
      flex: none;
      color: var(--state-icon-color, var(--secondary-text-color));
    }
    .device.active .who ha-state-icon,
    .device.active .who > ha-icon:first-child {
      color: var(--state-active-color, var(--primary-color, #03a9f4));
    }
    .names {
      min-width: 0;
      display: flex;
      flex-direction: column;
    }
    .name,
    .sub {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .name {
      padding: 0;
      border: 0;
      background: none;
      font: inherit;
      font-weight: 500;
      color: inherit;
      text-align: left;
      cursor: pointer;
    }
    .sub {
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .sub .current {
      font-weight: 600;
      color: var(--primary-text-color);
    }
    /* The set point opens the temperature row: coloured under the mouse so
       it reads as clickable. */
    .target {
      padding: 0 2px;
      margin: 0 -2px;
      border: 0;
      border-radius: 4px;
      background: none;
      font: inherit;
      color: inherit;
      text-decoration: underline dotted;
      text-underline-offset: 3px;
      cursor: pointer;
    }
    .target:hover {
      color: var(--primary-color, #03a9f4);
      background: color-mix(in srgb, var(--primary-color, #03a9f4) 12%, transparent);
    }
    .warn {
      flex: none;
      --mdc-icon-size: 18px;
      color: var(--warning-color, #ffa600);
    }

    /* The durations, shown on a line of their own once asked for. */
    .hours {
      flex: 1 1 100%;
      box-sizing: border-box;
      display: flex;
      justify-content: flex-end;
      gap: 6px;
      padding: 4px;
    }
    .hour {
      --fill: var(--secondary-background-color, #2a2a2a);
      flex: 0 1 auto;
      width: 42px;
      min-width: 0;
      aspect-ratio: 1;
      padding: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.25em;
      border: 3px solid transparent;
      border-radius: 50%;
      font: inherit;
      font-size: 0.85em;
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      color: var(--primary-text-color);
      /* The ring is the border: grey all round, the time on top, coloured
         from 12 o'clock as far as the hour hand travels in that time. */
      background:
        linear-gradient(var(--fill), var(--fill)) padding-box,
        conic-gradient(var(--primary-color, #03a9f4) var(--turn), var(--divider-color, #444) 0)
          border-box;
      cursor: pointer;
    }
    .hour:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 22%,
        var(--secondary-background-color, #2a2a2a)
      );
    }
    /* Minutes do not fit beside their unit: the unit goes underneath. */
    .hour.min {
      flex-direction: column;
      gap: 1px;
    }
    .hour.min .unit {
      font-size: 0.75em;
      font-weight: 500;
    }
    /* More than once round the clock: a second ring outside the first. */
    .hour.twice {
      box-shadow:
        0 0 0 2px var(--fill),
        0 0 0 4px var(--primary-color, #03a9f4);
    }
    /* The timer that is running. */
    .hour.on {
      --fill: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    .hour.on:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 80%,
        var(--primary-text-color, #fff)
      );
    }
    .hour:disabled {
      opacity: 0.45;
      cursor: default;
    }

    /* Right of the name: time left or the event's end with the event under
       it, stop, and the button that shows the durations. */
    .side {
      flex: none;
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .when {
      min-width: 0;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }
    .now {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .clock {
      --mdc-icon-size: 18px;
      color: var(--primary-color, #03a9f4);
    }
    .left {
      margin-right: 2px;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--primary-color, #03a9f4);
    }
    .round {
      width: 32px;
      height: 32px;
      padding: 0;
      display: grid;
      place-items: center;
      border: 1px solid var(--divider-color, #444);
      border-radius: 50%;
      background: none;
      color: var(--secondary-text-color);
      cursor: pointer;
      --mdc-icon-size: 18px;
    }
    .stop:hover {
      color: var(--error-color, #db4437);
      border-color: currentColor;
    }
    /* The start button is a small clock face like the durations it opens:
       its ring shows one hour, or the timer that is running. */
    .pick {
      --fill: var(--card-background-color, #1c1c1c);
      width: 36px;
      height: 36px;
      border: 3px solid transparent;
      background:
        linear-gradient(var(--fill), var(--fill)) padding-box,
        conic-gradient(var(--primary-color, #03a9f4) var(--turn), var(--divider-color, #444) 0)
          border-box;
    }
    /* Under the mouse, open, and open under the mouse: three fills, so
       the hover still shows on an open button. */
    .pick:hover:not(:disabled),
    .pick.on {
      --fill: var(--secondary-background-color, #2a2a2a);
      color: var(--primary-color, #03a9f4);
    }
    .pick.on:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 22%,
        var(--secondary-background-color, #2a2a2a)
      );
    }
    /* The temperature row: − value + and what to do with it. */
    .tune {
      flex: 1 1 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: flex-end;
      gap: 6px 4px;
    }
    .tune .round {
      width: 28px;
      height: 28px;
    }
    /* Wide enough for "21.5 °C", so − does not move between 21 and 21.5. */
    .tune .value {
      min-width: 7ch;
      padding: 0 2px;
      white-space: nowrap;
      text-align: center;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--primary-text-color);
    }
    .tune .round:hover {
      color: var(--primary-color, #03a9f4);
      border-color: currentColor;
    }
    .tune .btn {
      padding: 5px 10px;
    }
    .tune .value + .round {
      margin-right: 4px;
    }
    .round.save {
      position: relative;
      font: inherit;
    }
    .round.save::after {
      content: attr(data-hint);
      position: absolute;
      bottom: calc(100% + 4px);
      right: 0;
      padding: 2px 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, #2a2a2a);
      color: var(--primary-text-color);
      font-size: 0.8em;
      white-space: nowrap;
      pointer-events: none;
      z-index: 1;
      opacity: 0;
      transition: opacity 0.15s;
    }
    .round.save:hover::after,
    .round.save:focus-visible::after {
      opacity: 1;
    }
    .btn.primary {
      border-color: var(--primary-color, #03a9f4);
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    /* A filled button lightens under the mouse. */
    .btn.primary:hover:not(:disabled) {
      background: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 80%,
        var(--primary-text-color, #fff)
      );
    }
    .btn.danger:hover:not(:disabled) {
      background: color-mix(
        in srgb,
        var(--error-color, #db4437) 80%,
        var(--primary-text-color, #fff)
      );
    }
    /* The question takes a line of its own, so nothing beside it moves. */
    .asking {
      flex: 1 1 100%;
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 6px;
    }
    /* On a phone the question wraps, the two answers stay side by side. */
    .question {
      flex: 0 1 auto;
      text-align: right;
      color: var(--primary-text-color);
      font-weight: 500;
    }
    .btn {
      flex: none;
    }
    .btn {
      padding: 6px 12px;
      border: 1px solid var(--divider-color, #444);
      border-radius: 16px;
      background: none;
      font: inherit;
      font-size: 0.95em;
      color: var(--primary-text-color);
      cursor: pointer;
    }
    .btn:hover:not(:disabled) {
      background: var(--secondary-background-color, #2a2a2a);
    }
    .btn.danger {
      border-color: var(--error-color, #db4437);
      background: var(--error-color, #db4437);
      color: var(--text-primary-color, #fff);
    }
    .btn:disabled,
    .round:disabled {
      opacity: 0.45;
      cursor: default;
    }
    /* Pressed: smaller and more coloured than under the mouse. It starts at
       once and fades on release, so that a short tap shows too. */
    button {
      transition:
        transform 0.25s,
        color 0.25s,
        background-color 0.25s;
    }
    button:active:not(:disabled) {
      transform: scale(0.9);
      transition-duration: 0s;
    }
    .name:active {
      color: var(--primary-color, #03a9f4);
    }
    .target:active,
    .round:active:not(:disabled),
    .btn:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--primary-color, #03a9f4) 40%, transparent);
      color: var(--primary-text-color);
    }
    .stop:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--error-color, #db4437) 40%, transparent);
    }
    .hour:active:not(:disabled),
    .pick:active:not(:disabled),
    .pick.on:active:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 50%,
        var(--secondary-background-color, #2a2a2a)
      );
      color: var(--primary-text-color);
    }
    .hour.on:active:not(:disabled) {
      --fill: color-mix(in srgb, var(--primary-color, #03a9f4) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .btn.primary:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--primary-color, #03a9f4) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .btn.danger:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--error-color, #db4437) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .name:focus-visible,
    .target:focus-visible,
    .hour:focus-visible,
    .round:focus-visible,
    .btn:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 3px;
    }

    .event {
      margin-right: 2px;
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 0.8em;
      color: var(--secondary-text-color);
      --mdc-icon-size: 14px;
    }
    /* Blue while the device warms up for the event, green once the event
       has started. */
    .live .until,
    .live .event ha-icon {
      color: var(--thermostats-timers-live-color, oklab(0.848 -0.145 0.044));
    }
    /* A long event name must not push the device's name out. */
    .event span {
      max-width: 9em;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .error {
      margin-top: 8px;
      color: var(--error-color, #db4437);
    }
  `;
}

// --- visual editor -----------------------------------------------------------

class ThermostatsTimersCardEditor extends LitElement {
  static properties = { hass: { attribute: false }, _config: { state: true } };

  hass?: Hass;
  private _config: CardConfig = {};

  setConfig(config: CardConfig): void {
    this._config = config;
  }

  protected render(): TemplateResult {
    const t = strings(this.hass?.locale?.language ?? this.hass?.language);
    const labels: Record<string, string> = {
      title: t.editor_title,
      entities: t.editor_entities,
      durations: t.editor_durations,
    };
    const schema = [
      { name: 'title', selector: { text: {} } },
      {
        name: 'entities',
        selector: {
          entity: {
            multiple: true,
            // Drag handles: the card shows the devices in this order.
            reorder: true,
            filter: { integration: DOMAIN, domain: 'sensor' },
          },
        },
      },
      { name: 'durations', selector: { text: {} } },
    ];
    // The form edits the durations as text: "30, 60, 120".
    const data = { ...this._config, durations: durations(this._config.durations).join(', ') };
    return html`<ha-form
      .hass=${this.hass}
      .data=${data}
      .schema=${schema}
      .computeLabel=${(field: { name: string }) => labels[field.name] ?? field.name}
      @value-changed=${this._changed}
    ></ha-form>`;
  }

  private _changed(event: CustomEvent): void {
    event.stopPropagation();
    const value = event.detail.value as Record<string, any>;
    const config: CardConfig = {
      ...value,
      durations: parseDurations(String(value.durations ?? '')),
    };
    // Defaults are left out of the saved configuration.
    if (config.durations!.join() === DEFAULT_DURATIONS.join()) delete config.durations;
    if (!config.entities?.length) delete config.entities;
    if (!config.title) delete config.title;
    this.dispatchEvent(
      new CustomEvent('config-changed', { detail: { config }, bubbles: true, composed: true }),
    );
  }
}

if (!customElements.get(CARD)) customElements.define(CARD, ThermostatsTimersCard);
if (!customElements.get(`${CARD}-editor`)) {
  customElements.define(`${CARD}-editor`, ThermostatsTimersCardEditor);
}

const en = strings('en');
const cards = ((window as any).customCards ??= []) as Array<Record<string, unknown>>;
if (!cards.some((card) => card.type === CARD)) {
  cards.push({
    type: CARD,
    name: en.card_name,
    description: en.card_description,
    preview: false,
    documentationURL: 'https://github.com/nmatei/ha-thermostats-timers',
  });
}
