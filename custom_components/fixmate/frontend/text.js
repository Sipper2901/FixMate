// Alle tekster som [dansk, engelsk], og forslag til opgaver for hver slags ting.
export const TEXT = {
  overview: ["Overblik", "Overview"], things: ["Ting", "Things"], settings: ["Indstillinger", "Settings"],
  now: ["Skal laves nu", "Due now"], soon: ["Kommer snart", "Coming up"], warranties: ["Garanti og reklamation, der udløber", "Warranties and claims ending"],
  allGood: ["Alt er i orden. Der er intet, der skal laves nu.", "All good. Nothing is due right now."],
  empty: ["Tilføj det, der skal passes i hjemmet, fx emhætten eller røgalarmen. Så siger FixMate til, når det er tid.", "Add the things in your home that need care, like the cooker hood or smoke alarm. FixMate tells you when it's time."],
  addThing: ["Tilføj ting", "Add thing"], addTask: ["Tilføj opgave", "Add task"], fromHa: ["Vælg fra Home Assistant", "Pick from Home Assistant"],
  editThing: ["Ret ting", "Edit thing"], editTask: ["Ret opgave", "Edit task"], save: ["Gem", "Save"], cancel: ["Annullér", "Cancel"], close: ["Luk", "Close"], remove: ["Slet", "Delete"], sure: ["Tryk igen for at slette", "Tap again to delete"],
  name: ["Navn", "Name"], kind: ["Slags", "Kind"], room: ["Rum", "Room"], noRoom: ["Uden rum", "No room"], brand: ["Mærke", "Brand"], model: ["Model", "Model"], serial: ["Serienummer", "Serial number"], shop: ["Købt hos", "Bought at"],
  bought: ["Købt den", "Bought on"], price: ["Pris", "Price"], note: ["Note", "Note"],
  suggested: ["Forslag til opgaver", "Suggested tasks"], hint: ["Forslagene er tommelfingerregler. Følg altid manualen.", "These are rules of thumb. Always follow the manual."],
  every: ["Hver", "Every"], once: ["Kun én gang", "Only once"], repeat: ["Gentages", "Repeats"], next: ["Næste gang", "Next time"], needs: ["Skal bruge, fx filter", "Needs, e.g. filter"], thing: ["Hører til", "Belongs to"], noThing: ["Ingen ting", "No thing"],
  sensor: ["Eller når en føler siger til", "Or when a sensor says so"], noSensor: ["Ingen føler", "No sensor"], limit: ["Grænse", "Limit"], below: ["er under eller lig", "is at or below"], above: ["er over eller lig", "is at or above"],
  done: ["Lavet", "Done"], doneTitle: ["Hvornår blev det lavet?", "When was it done?"], date: ["Dato", "Date"], cost: ["Pris, hvis det kostede noget", "Cost, if any"], who: ["Note, fx hvem der lavede det", "Note, e.g. who did it"], later: ["Om en uge", "In a week"],
  undo: ["Fortryd seneste", "Undo latest"], history: ["Historik", "History"], tasks: ["Opgaver", "Tasks"], finished: ["Færdig", "Finished"], files: ["Kvittering og manual", "Receipt and manual"], uploading: ["Sender …", "Uploading …"],
  shopAdd: ["Sæt på listen", "Add to list"], shopped: ["Sat på listen", "Added to the list"], search: ["Søg", "Search"], nothing: ["Ingen ting passer", "Nothing matches"], noDevices: ["Der er ikke flere enheder at vælge", "No more devices to pick"],
  phones: ["Telefoner, der får besked", "Phones to notify"], noPhones: ["Der er ingen telefoner. Installér Home Assistants app og log ind.", "No phones found. Install the Home Assistant app and sign in."], hour: ["Klokken", "Time"], list: ["Liste til filtre og andet, der skal købes", "List for filters and other things to buy"], noList: ["Ingen liste", "No list"], test: ["Send en test", "Send a test"], sent: ["Sendt til {n}", "Sent to {n}"], remindHint: ["Du får besked, når en opgave skal laves, igen efter en uge, og 30 dage før garanti eller reklamation udløber.", "You are told when a task is due, again after a week, and 30 days before a warranty or right to claim ends."],
  count: ["ting", "things"], waiting: ["venter", "waiting"], spent: ["brugt i år", "spent this year"], today: ["i dag", "today"], tomorrow: ["i morgen", "tomorrow"], inDays: ["om {n} dage", "in {n} days"], late: ["{n} dage for sent", "{n} days late"], late1: ["1 dag for sent", "1 day late"], bySensor: ["Følger en føler", "Follows a sensor"],
  loading: ["Henter …", "Loading …"], off: ["FixMate er ikke startet. Prøv igen om lidt.", "FixMate hasn't started. Try again shortly."], menu: ["Menu", "Menu"],
  purchase: ["Køb, reklamation og garanti", "Purchase, claims and warranty"], country: ["Købt i", "Bought in"], byShop: ["Find ud fra butikken", "Work out from the shop"], claims: ["Reklamationsret", "Right to claim"], warranty: ["Garanti", "Warranty"],
  estimate: ["Skøn: {what}", "Estimate: {what}"], none: ["Ingen", "None"], unknown: ["ukendt", "unknown"], months: ["{n} måneder", "{n} months"], year1: ["1 år", "1 year"], years: ["{n} år", "{n} years"], isGuess: ["skøn", "estimate"],
  boughtOn: ["Købt {day}", "Bought {day}"], at: ["hos {shop}", "at {shop}"], noDate: ["Købsdatoen mangler", "Purchase date is missing"], claimsTo: ["Reklamation til {day}", "Claims until {day}"], warrantyTo: ["Garanti til {day}", "Warranty until {day}"], claimsOver: ["Reklamationsretten er udløbet", "The right to claim has ended"], warrantyOver: ["Garantien er udløbet", "The warranty has ended"], noWarranty: ["Ingen garanti skrevet", "No warranty entered"], noClaims: ["Ingen sikker reklamationsret", "No certain right to claim"],
  why_law: ["Reklamationsretten i {land}.", "The right to claim in {land}."], why_life: ["I {land} er det 5 år for ting, der skal holde længe, og ellers 2 år.", "In {land} it is 5 years for things meant to last, otherwise 2 years."], why_expect: ["I {land} afhænger det af, hvor længe tingen bør holde. 2 år er sat som det sikre.", "In {land} it depends on how long the thing should last. 2 years is set as the safe choice."], why_court: ["I {land} kan man kræve sin ret i op til 6 år, men det bliver sværere med tiden.", "In {land} you can claim for up to 6 years, but it gets harder over time."], why_outside: ["Sælgeren er uden for Europa, så der er ingen sikker frist. Sælger butikken til danskere, gælder de danske 2 år som regel, men de kan være svære at få igennem.", "The seller is outside Europe, so there is no certain period. If the shop sells to your country, your own rules usually apply, but they can be hard to enforce."], why_private: ["Købt af en privat. Reglerne er anderledes, så skriv selv, hvad I har aftalt.", "Bought privately. The rules differ, so enter what you agreed."],
  gives_bauhaus: ["Bauhaus giver 5 års garanti på el-værktøj og havemaskiner.", "Bauhaus gives a 5-year warranty on power tools and garden machines."], gives_lidl: ["Lidl giver normalt 3 års garanti på Parkside og Silvercrest.", "Lidl normally gives a 3-year warranty on Parkside and Silvercrest."], gives_biltema: ["Biltema giver 3-10 års garanti på varer med et garantimærke. Se på pakken.", "Biltema gives a 3-10 year warranty on items with a warranty symbol. Check the box."], how_guess: ["Butikken er ukendt, så landet er dit eget. Ret det, hvis det er forkert.", "The shop is unknown, so your own country is used. Change it if it's wrong."],
  coverHint: ["Det er et skøn og ikke juridisk rådgivning. Det, der står på kvitteringen, gælder.", "This is an estimate, not legal advice. What the receipt says applies."], private: ["En privat sælger", "A private seller"], outside: ["Et andet land uden for EU", "Another country outside the EU"],
  receipt: ["Tilføj kvittering", "Add receipt"], receiptHint: ["Én kvittering kan høre til flere ting.", "One receipt can belong to several things."], pickFile: ["Tag et billede, eller vælg en fil", "Take a picture or choose a file"], reading: ["AI'en læser kvitteringen …", "The AI is reading the receipt …"], readOk: ["Læst af AI. Se tallene efter.", "Read by AI. Check the numbers."], belongs: ["Hvilke ting er på kvitteringen?", "Which things are on the receipt?"], create: ["Opret fra kvitteringen", "Create from the receipt"], addManual: ["Tilføj manual eller billede", "Add manual or picture"], receiptDone: ["Kvitteringen er sat på {n} ting", "The receipt is on {n} things"],
  pickAll: ["Vælg alle viste", "Select all shown"], addN: ["Tilføj {n}", "Add {n}"], bulkHint: ["Vælg dem, du vil holde styr på. Kvittering og opgaver kan tilføjes bagefter.", "Choose the ones you want to track. Receipts and tasks can be added afterwards."], openDevice: ["Åbn enheden", "Open the device"],
  f_all: ["Alle", "All"], f_nodate: ["Mangler købsdato", "No purchase date"], f_nofile: ["Mangler kvittering", "No receipt"], f_covered: ["Dækket nu", "Covered now"], ai: ["AI til at læse kvitteringer", "AI for reading receipts"], noAi: ["Ingen, jeg skriver selv", "None, I'll type it"], aiHint: ["Kvitteringen sendes til den AI, du vælger. Vælg en lokal, hvis den ikke må forlade huset.", "The receipt is sent to the AI you choose. Pick a local one if it mustn't leave the house."],
  e_pick: ["Vælg mindst én ting", "Choose at least one thing"], e_read: ["Kvitteringen kunne ikke læses. Skriv selv.", "The receipt couldn't be read. Type it yourself."], e_no_ai: ["Vælg en AI under Indstillinger", "Choose an AI under Settings"], e_ai: ["AI'en svarede ikke. Skriv selv.", "The AI didn't answer. Type it yourself."], e_media: ["Mediemappen kan ikke bruges, så AI'en kan ikke se kvitteringen. Skriv selv.", "The media folder can't be used, so the AI can't see the receipt. Type it yourself."],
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
  tool: ["🪚", "Værktøj", "Tool", []],
  tv: ["📺", "Tv og lyd", "TV and audio", [["Støv af og rens ventilation", "Dust and clear the vents", 6, "months"]]],
  light: ["💡", "Lampe og stik", "Light and plug", []],
  sensor: ["📟", "Føler og alarm", "Sensor and alarm", [["Tjek batteri", "Check the battery", 6, "months"]]],
  phone: ["📱", "Telefon og ur", "Phone and watch", []],
  furniture: ["🛋️", "Møbel", "Furniture", []],
};
// Gæt på slags ud fra enhedens navn, model og mærke. Det første, der passer, vinder.
const GUESS = [
  ["printer3d", /3d.?print|bambu|prusa|creality|ender.?\d|klipper|octoprint/], ["dryer", /dryer|tørretumbler|tumbler/], ["dishwasher", /dishwasher|opvask/], ["washer", /washer|washing|vaskemaskine/],
  ["fridge", /fridge|refrigerator|freezer|køleskab|fryser/], ["hood", /cooker hood|range hood|emhætte/], ["oven", /oven|\bhob\b|komfur|\bovn|microwave|mikro/], ["coffee", /coffee|espresso|kaffe/],
  ["vacuum", /vacuum|støvsuger|roborock|roomba|dreame/], ["smoke", /smoke|røgalarm|\bco alarm/], ["heatpump", /heat.?pump|varmepumpe|air.?con|daikin/], ["ventilation", /ventilation|air purifier|luftrenser|genvex|nilan/], ["heating", /thermostat|termostat|radiator|boiler|gasfyr|danfoss|\btrv/],
  ["garden", /mower|plæneklipper|automower|sprinkler|garden|have(?:slange|maskine)/], ["car", /\bcar\b|tesla|\bbil\b|wallbox|charger ev/], ["phone", /iphone|ipad|galaxy|pixel \d|phone|telefon|watch|\bur\b/],
  ["sensor", /sensor|motion|detector|camera|kamera|doorbell|dørklokke|contact|\block\b|lås|button|remote/], 
  ["tv", /\btv\b|television|chromecast|apple tv|sonos|speaker|højttaler|receiver|soundbar|bravia|roku|homepod/], ["computer", /router|switch \d|access point|unifi|\bnas\b|synology|server|laptop|computer|desktop|\bpc\b|raspberry|print(?:er)?\b/],
  ["light", /light|lamp|bulb|lampe|pære|\bhue\b|\bled\b|plug|\bstik|dimmer|relay|shelly/], ["tool", /\bdrill|\bsaw\b|parkside|makita|dewalt|værktøj/],
];
export function guessKind(...texts) {
  const text = texts.filter(Boolean).join(" ").toLowerCase();
  return (GUESS.find(([, words]) => words.test(text)) || ["other"])[0];
}
export const COUNTRIES = "DK SE NO FI IS DE NL BE LU FR AT CH ES PT IT GB IE PL CZ SK SI HU EE LV LT RO BG HR GR CY MT US CN HK JP KR CA AU".split(" ");

export const say = (lang, key, values = {}) => Object.entries(values).reduce((s, [k, v]) => s.replace(`{${k}}`, v), TEXT[key][lang]);
export const every = (lang, n, unit) => (n === 1 ? `${UNITS[unit][lang + 2]}` : `${n} ${UNITS[unit][lang]}`);

/** "om 3 dage", "i dag" eller "2 dage for sent" */
export function when(lang, days) {
  if (days === 0) return say(lang, "today");
  if (days === 1) return say(lang, "tomorrow");
  if (days === -1) return say(lang, "late1");
  return days > 0 ? say(lang, "inDays", { n: days }) : say(lang, "late", { n: -days });
}
