interface Strings {
  card_name: string;
  card_description: string;
  default_title: string;
  unit_h: string;
  unit_min: string;
  /** Spoken label of a duration button. */
  start_for: string;
  remaining: string;
  start: string;
  stop: string;
  stop_question: string;
  stop_yes: string;
  stop_no: string;
  event_until: string;
  change_temperature: string;
  temperature_down: string;
  temperature_up: string;
  temperature_now: string;
  temperature_now_hint: string;
  temperature_save: string;
  /** Over "Save as comfort": the comfort temperature it replaces. */
  comfort_now: string;
  /** Closes the temperature row of an idle device, which has no "Only now". */
  temperature_cancel: string;
  unavailable: string;
  not_found: string;
  no_devices: string;
  editor_title: string;
  editor_entities: string;
  editor_durations: string;
}

const en: Strings = {
  card_name: 'Thermostats Timers',
  card_description:
    'Run each thermostat or air conditioner at its comfort temperature for a while.',
  default_title: 'Timers',
  unit_h: 'h',
  unit_min: 'min',
  start_for: '{name}: {value} {unit}',
  remaining: 'Time left',
  start: 'Start a timer',
  stop: 'Stop the timer',
  stop_question: 'Stop the timer?',
  stop_yes: 'Stop',
  stop_no: 'Keep',
  event_until: 'until {time}',
  change_temperature: 'Change the target temperature',
  temperature_down: 'Lower',
  temperature_up: 'Higher',
  temperature_now: 'Only now',
  temperature_now_hint:
    'Held while the timer runs or the current event is in progress, then back to the comfort temperature.',
  temperature_save: 'Save as comfort temperature',
  comfort_now: 'Comfort now: {value}',
  temperature_cancel: 'Cancel',
  unavailable: 'The device does not answer. It is set as soon as it does.',
  not_found: '{entity} is not a Thermostats Timers device.',
  no_devices:
    'No devices yet. Add them in Settings → Devices & services → Thermostats Timers → Add device.',
  editor_title: 'Title',
  editor_entities: 'Devices (empty: all)',
  editor_durations: 'Durations in minutes',
};

const ro: Strings = {
  card_name: 'Thermostats Timers',
  card_description:
    'Pornește fiecare termostat sau aer condiționat la temperatura de confort pentru un timp.',
  default_title: 'Timere',
  unit_h: 'h',
  unit_min: 'min',
  start_for: '{name}: {value} {unit}',
  remaining: 'Timp rămas',
  start: 'Pornește un timer',
  stop: 'Oprește timerul',
  stop_question: 'Oprești timerul?',
  stop_yes: 'Oprește',
  stop_no: 'Păstrează',
  event_until: 'până la {time}',
  change_temperature: 'Schimbă temperatura țintă',
  temperature_down: 'Mai puțin',
  temperature_up: 'Mai mult',
  temperature_now: 'Doar acum',
  temperature_now_hint:
    'Ținută cât timp rulează timerul sau evenimentul curent e în desfășurare, apoi revine la temperatura Comfort.',
  temperature_save: 'Salvează ca temperatură Comfort',
  comfort_now: 'Comfort acum: {value}',
  temperature_cancel: 'Renunță',
  unavailable: 'Dispozitivul nu răspunde. Este setat imediat ce răspunde.',
  not_found: '{entity} nu este un dispozitiv Thermostats Timers.',
  no_devices:
    'Niciun dispozitiv încă. Adaugă-le din Setări → Dispozitive și servicii → Thermostats Timers → Adaugă dispozitiv.',
  editor_title: 'Titlu',
  editor_entities: 'Dispozitive (gol: toate)',
  editor_durations: 'Durate în minute',
};

const LANGUAGES: Record<string, Strings> = { en, ro };

export function strings(language: string | undefined): Strings {
  return LANGUAGES[(language || 'en').split('-')[0]] ?? en;
}

export function fill(template: string, values: Record<string, string | number>): string {
  return template.replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? ''));
}
