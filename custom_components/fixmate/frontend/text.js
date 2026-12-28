// Alle tekster som [dansk, engelsk], og forslag til opgaver for hver slags ting.
export const TEXT = {
  overview: ["Overblik", "Overview"], things: ["Ting", "Things"], settings: ["Indstillinger", "Settings"],
  now: ["Skal laves nu", "Due now"], soon: ["Kommer snart", "Coming up"], warranties: ["Garantier, der udløber", "Warranties ending"],
  allGood: ["Alt er i orden. Der er intet, der skal laves nu.", "All good. Nothing is due right now."],
  empty: ["Tilføj det, der skal passes i hjemmet, fx emhætten eller røgalarmen. Så siger FixMate til, når det er tid.", "Add the things in your home that need care, like the cooker hood or smoke alarm. FixMate tells you when it's time."],
  addThing: ["Tilføj ting", "Add thing"], addTask: ["Tilføj opgave", "Add task"], fromHa: ["Vælg fra Home Assistant", "Pick from Home Assistant"],
  editThing: ["Ret ting", "Edit thing"], editTask: ["Ret opgave", "Edit task"], save: ["Gem", "Save"], cancel: ["Annullér", "Cancel"], close: ["Luk", "Close"], remove: ["Slet", "Delete"], sure: ["Tryk igen for at slette", "Tap again to delete"],
  name: ["Navn", "Name"], kind: ["Slags", "Kind"], room: ["Rum", "Room"], noRoom: ["Uden rum", "No room"], brand: ["Mærke", "Brand"], model: ["Model", "Model"], serial: ["Serienummer", "Serial number"], shop: ["Købt hos", "Bought at"],
  bought: ["Købt den", "Bought on"], price: ["Pris", "Price"], warranty: ["Garanti i måneder", "Warranty in months"], note: ["Note", "Note"], more: ["Køb og garanti", "Purchase and warranty"],
  suggested: ["Forslag til opgaver", "Suggested tasks"], hint: ["Forslagene er tommelfingerregler. Følg altid manualen.", "These are rules of thumb. Always follow the manual."],
  every: ["Hver", "Every"], once: ["Kun én gang", "Only once"], repeat: ["Gentages", "Repeats"], next: ["Næste gang", "Next time"], needs: ["Skal bruge, fx filter", "Needs, e.g. filter"], thing: ["Hører til", "Belongs to"], noThing: ["Ingen ting", "No thing"],
  sensor: ["Eller når en føler siger til", "Or when a sensor says so"], noSensor: ["Ingen føler", "No sensor"], limit: ["Grænse", "Limit"], below: ["er under eller lig", "is at or below"], above: ["er over eller lig", "is at or above"],
  done: ["Lavet", "Done"], doneTitle: ["Hvornår blev det lavet?", "When was it done?"], date: ["Dato", "Date"], cost: ["Pris, hvis det kostede noget", "Cost, if any"], who: ["Note, fx hvem der lavede det", "Note, e.g. who did it"], later: ["Om en uge", "In a week"],
  undo: ["Fortryd seneste", "Undo latest"], history: ["Historik", "History"], tasks: ["Opgaver", "Tasks"], finished: ["Færdig", "Finished"], files: ["Kvittering og manual", "Receipt and manual"], addFile: ["Tilføj billede eller PDF", "Add picture or PDF"], uploading: ["Sender …", "Uploading …"],
  shopAdd: ["Sæt på listen", "Add to list"], shopped: ["Sat på listen", "Added to the list"], search: ["Søg", "Search"], nothing: ["Ingen ting passer", "Nothing matches"], noDevices: ["Der er ikke flere enheder at vælge", "No more devices to pick"],
  phones: ["Telefoner, der får besked", "Phones to notify"], noPhones: ["Der er ingen telefoner. Installér Home Assistants app og log ind.", "No phones found. Install the Home Assistant app and sign in."], hour: ["Klokken", "Time"], list: ["Liste til filtre og andet, der skal købes", "List for filters and other things to buy"], noList: ["Ingen liste", "No list"], test: ["Send en test", "Send a test"], sent: ["Sendt til {n}", "Sent to {n}"], remindHint: ["Du får besked, når en opgave skal laves, igen efter en uge, og 30 dage før en garanti udløber.", "You are told when a task is due, again after a week, and 30 days before a warranty ends."],
  count: ["ting", "things"], waiting: ["venter", "waiting"], spent: ["brugt i år", "spent this year"], today: ["i dag", "today"], tomorrow: ["i morgen", "tomorrow"], inDays: ["om {n} dage", "in {n} days"], late: ["{n} dage for sent", "{n} days late"], late1: ["1 dag for sent", "1 day late"], bySensor: ["Følger en føler", "Follows a sensor"],
  under: ["Garanti til {day}", "Warranty until {day}"], ended: ["Garantien er udløbet", "Warranty has ended"], loading: ["Henter …", "Loading …"], off: ["FixMate er ikke startet. Prøv igen om lidt.", "FixMate hasn't started. Try again shortly."], menu: ["Menu", "Menu"],
  cardTitle: ["Titel (valgfri)", "Title (optional)"], cardDays: ["Vis så mange dage frem", "Show this many days ahead"],
  e_name: ["Skriv et navn", "Enter a name"], e_date: ["Datoen passer ikke", "The date isn't valid"], e_number: ["Tallet passer ikke", "The number isn't valid"], e_gone: ["Den findes ikke mere", "It no longer exists"], e_when: ["Vælg en dato, en gentagelse eller en føler", "Choose a date, a repeat or a sensor"], e_limit: ["Skriv grænsen for føleren", "Enter the sensor's limit"], e_closed: ["Opgaven er allerede lavet", "The task is already done"], e_full: ["Der er ikke plads til flere", "There is no room for more"], e_files: ["Der er plads til 10 filer pr. ting", "There is room for 10 files per thing"], e_size: ["Filen må højst fylde 10 MB", "The file can be at most 10 MB"], e_type: ["Vælg et billede (JPEG, PNG, WebP) eller en PDF", "Choose a picture (JPEG, PNG, WebP) or a PDF"], e_list: ["Vælg en liste under Indstillinger", "Choose a list under Settings"], e_failed: ["Det gik ikke. Prøv igen.", "That didn't work. Try again."],
};
export const UNITS = { days: ["dage", "days", "dag", "day"], weeks: ["uger", "weeks", "uge", "week"], months: ["måneder", "months", "måned", "month"], years: ["år", "years", "år", "year"] };

// slags: [ikon, dansk, engelsk, [[opgave da, opgave en, antal, enhed, skal bruge da, en]]]
export const KINDS = {
  other: ["🔧", "Andet", "Other", []],
  washer: ["🧺", "Vaskemaskine", "Washing machine", [["Rens filter i bunden", "Clean the drain filter", 3, "months"], ["Kør en tom vask ved 90°", "Run an empty 90 °C wash", 2, "months"]]],
  dryer: ["🌀", "Tørretumbler", "Tumble dryer", [["Rens kondensator", "Clean the condenser", 2, "months"], ["Rens fugtføler", "Clean the moisture sensor", 6, "months"]]],
  dishwasher: ["🍽️", "Opvaskemaskine", "Dishwasher", [["Rens filter og spulearme", "Clean the filter and spray arms", 1, "months"], ["Fyld salt på", "Refill the salt", 2, "months", "Opvaskesalt", "Dishwasher salt"]]],
  fridge: ["🧊", "Køleskab og fryser", "Fridge and freezer", [["Støvsug bag på", "Vacuum the back", 12, "months"], ["Rens afløb og tætningsliste", "Clean the drain and door seal", 6, "months"]]],
  oven: ["🔥", "Ovn og komfur", "Oven and hob", [["Gør ovnen ren", "Clean the oven", 3, "months"]]],
  hood: ["💨", "Emhætte", "Cooker hood", [["Vask fedtfilter", "Wash the grease filter", 2, "months"], ["Skift kulfilter", "Change the carbon filter", 6, "months", "Kulfilter til emhætte", "Carbon filter for hood"]]],
  coffee: ["☕", "Kaffemaskine", "Coffee machine", [["Afkalk", "Descale", 3, "months", "Afkalker", "Descaler"]]],
  vacuum: ["🤖", "Støvsuger", "Vacuum cleaner", [["Rens børste og filter", "Clean the brush and filter", 1, "months"], ["Skift filter", "Change the filter", 6, "months", "Filter til støvsuger", "Vacuum filter"]]],
  ventilation: ["🌬️", "Ventilation", "Ventilation", [["Skift filtre", "Change the filters", 6, "months", "Ventilationsfiltre", "Ventilation filters"], ["Rens ventiler", "Clean the vents", 12, "months"]]],
  heatpump: ["♨️", "Varmepumpe", "Heat pump", [["Rens filtre", "Clean the filters", 1, "months"], ["Få lavet service", "Have it serviced", 12, "months"]]],
  heating: ["🌡️", "Varmeanlæg", "Heating system", [["Tjek trykket", "Check the pressure", 3, "months"], ["Få lavet service", "Have it serviced", 24, "months"]]],
  smoke: ["🚨", "Røgalarm", "Smoke alarm", [["Test alarmen", "Test the alarm", 1, "months"], ["Skift batteri", "Change the battery", 12, "months", "Batteri til røgalarm", "Smoke alarm battery"], ["Skift hele alarmen", "Replace the whole alarm", 10, "years"]]],
  bathroom: ["🚿", "Badeværelse", "Bathroom", [["Rens gulvafløb", "Clean the floor drain", 2, "months"], ["Afkalk bruser", "Descale the shower head", 3, "months"], ["Tjek fuger", "Check the sealant", 12, "months"]]],
  roof: ["🏠", "Tag og facade", "Roof and exterior", [["Rens tagrender", "Clean the gutters", 12, "months"], ["Se taget efter", "Inspect the roof", 12, "months"]]],
  garden: ["🌳", "Have", "Garden", [["Slib plæneklipperens kniv", "Sharpen the mower blade", 12, "months"], ["Luk for vandet udenfor", "Shut off the outdoor water", 12, "months"]]],
  car: ["🚗", "Bil", "Car", [["Få lavet service", "Have it serviced", 12, "months"], ["Tjek dæktryk", "Check the tyre pressure", 1, "months"], ["Skift hjul", "Change the wheels", 6, "months"]]],
  bike: ["🚲", "Cykel", "Bike", [["Smør kæden", "Oil the chain", 1, "months"], ["Pump dæk", "Pump the tyres", 2, "weeks"], ["Få lavet service", "Have it serviced", 12, "months"]]],
  computer: ["💻", "Computer og net", "Computer and network", [["Blæs støv ud", "Blow out the dust", 6, "months"], ["Prøv at gendanne en sikkerhedskopi", "Try restoring a backup", 6, "months"]]],
  printer3d: ["🖨️", "3D-printer", "3D printer", [["Smør aksler", "Lubricate the axes", 3, "months"], ["Rens pladen", "Clean the build plate", 1, "weeks"], ["Tjek dysen", "Check the nozzle", 3, "months", "Dyse til 3D-printer", "3D printer nozzle"]]],
};
export const say = (lang, key, values = {}) => Object.entries(values).reduce((s, [k, v]) => s.replace(`{${k}}`, v), TEXT[key][lang]);
export const every = (lang, n, unit) => (n === 1 ? `${UNITS[unit][lang + 2]}` : `${n} ${UNITS[unit][lang]}`);

/** "om 3 dage", "i dag" eller "2 dage for sent" */
export function when(lang, days) {
  if (days === 0) return say(lang, "today");
  if (days === 1) return say(lang, "tomorrow");
  if (days === -1) return say(lang, "late1");
  return days > 0 ? say(lang, "inDays", { n: days }) : say(lang, "late", { n: -days });
}
