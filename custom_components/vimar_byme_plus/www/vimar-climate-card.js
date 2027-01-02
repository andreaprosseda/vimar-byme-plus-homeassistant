// Standalone dashboard card. All commands go through Home Assistant services.
const TAG = "vimar-climate-card";
const MINI = "vimar-climate-mini-card";

// Keep protocol values in English. Only the displayed labels are translated.
const italian = new Map(Object.entries({
  "Background": "Sfondo",
  "Show name": "Mostra nome",
  "Animate fan": "Anima ventola",
  "Vertical": "Verticale",
  "Horizontal": "Orizzontale",
  "Compact": "Compatto",
  "Output": "Uscita",
  "Compact thermostat and room sensors": "Termostato compatto e sensori della stanza",
  "Group settings": "Impostazioni di gruppo",
  "Group": "Gruppo",
  "Group action": "Comando di gruppo",
  "Active season": "Stagione attiva",
  "Program temperatures · T1 / T2 / T3": "Programma · T1 / T2 / T3",
  "Thermostats": "Termostati",
  "Keep": "Invariato",
  "Blank fields keep each thermostat’s current value.": "I campi vuoti mantengono il valore di ogni termostato.",
  "Applies to all periods using these levels this season.": "Vale per tutte le fasce che usano questi livelli nella stagione scelta.",
  "Change the active season without changing power or preset.": "Cambia la stagione attiva mantenendo accensione e modalità.",
  "Finish editing this thermostat first.": "Concludi prima le modifiche a questo termostato.",
  "Apply": "Applica",
  "Applying changes…": "Applicazione in corso…",
  "Settings changed. Preview again.": "Impostazioni cambiate. Ripeti l’anteprima.",
  "Check the highlighted thermostats.": "Controlla i termostati evidenziati.",
  "Not confirmed. Check this thermostat.": "Modifica non confermata. Controlla questo termostato.",
  "No change": "Nessuna modifica",
  "Copy schedule": "Replica programmazione",
  "From": "Da",
  "To": "A",
  "Copy direction": "Direzione di copia",
  "Copy to": "Copia verso",
  "Copy day": "Copia giorno",
  "Drag onto a period to assign this level": "Trascina su una fascia per assegnare questo livello",
  "Drag to copy the level to another period": "Trascina per copiare il livello su un’altra fascia",
  "Replace the selected days in this draft. Save the week to apply.": "Sostituisci i giorni selezionati nella bozza. Salva la settimana per applicare le modifiche.",
  "Copy from": "Copia da",
  "Source thermostat": "Termostato di origine",
  "Both": "Entrambe",
  "Days": "Giorni",
  "Select all": "Seleziona tutti",
  "Clear selection": "Deseleziona tutti",
  "Destinations": "Destinazioni",
  "Copy T1, T2 and T3": "Copia T1, T2 e T3",
  "Copy Reduction, Economy and Protection": "Copia Riduzione, Assenza e Protezione",
  "Each thermostat keeps its own temperatures.": "Ogni termostato mantiene le proprie temperature.",
  "Temperatures will change for the entire season, including unselected days.": "Le temperature cambieranno per tutta la stagione, anche nei giorni esclusi.",
  "No compatible thermostats available.": "Nessun termostato compatibile disponibile.",
  "Preview": "Anteprima",
  "Schedule changes": "Modifiche alla programmazione",
  "Temperature changes apply to all periods using these levels this season.": "Le nuove temperature si applicano a tutte le fasce che usano questi livelli nella stagione selezionata.",
  "Back": "Indietro",
  "Copy": "Copia",
  "Done": "Fine",
  "Checking schedules…": "Verifica delle programmazioni…",
  "Copying…": "Copia in corso…",
  "Already identical": "Già identica",
  "Copied": "Copiata",
  "Copy failed": "Copia non riuscita",
  "Partially copied. Check this thermostat.": "Copia parziale. Controlla questo termostato.",
  "Unable to preview. Check access and availability.": "Anteprima non disponibile. Verifica permessi e disponibilità.",
  "Copy not confirmed. Check the destinations before retrying.": "Copia non confermata. Controlla le destinazioni prima di riprovare.",
  "Schedules changed. Preview again.": "Programmazioni cambiate. Ripeti l’anteprima.",
  "Only the changes shown will be applied.": "Verranno applicate solo le modifiche indicate.",
  "Before": "Prima",
  "After": "Dopo",
  "No changes needed.": "Nessuna modifica necessaria.",
  "Check the selected destinations.": "Controlla le destinazioni selezionate.",
  "Thermostat settings": "Impostazioni termostato",
  "Preset temperatures": "Temperature dei preset",
  "Economy": "Assenza",
  "Power behaviour": "Comportamento ON/OFF",
  "Device": "Dispositivo",
  "Standby display": "Display a riposo",
  "Room temperature": "Temperatura ambiente",
  "Setpoint offset": "Scostamento dal setpoint",
  "Heating limit": "Limite inverno",
  "Cooling limit": "Limite estate",
  "No limit": "Nessuno",
  "Lock thermostat controls": "Blocca comandi sul termostato",
  "Start/stop optimization": "Ottimizzazione avvio e arresto",
  "Applies to future commands in both seasons.": "Vale per i prossimi comandi in entrambe le stagioni.",
  "Read only": "Sola lettura",
  "Loading settings": "Caricamento impostazioni",
  "Unable to load settings": "Impossibile caricare le impostazioni",
  "Settings changed elsewhere. Reload before editing.": "Impostazioni cambiate altrove. Ricarica prima di modificare.",
  "Save not confirmed. Reload to verify.": "Salvataggio non confermato. Ricarica per verificare.",
  "Some settings were saved. Reload to check the rest.": "Alcune impostazioni sono state salvate. Ricarica per verificare le altre.",
  "Use 0.1 °C steps within this range": "Usa passi di 0,1 °C in questo intervallo",
  "Thermostat": "Termostato",
  "Fan": "Ventola",
  "Timed Manual Duration": "Durata manuale a tempo",
  "Remaining time": "Tempo residuo",
  "Humidity": "Umidità",
  "optional": "facoltativo",
  "Thermostat, timed override and fan controls": "Termostato, manuale a tempo e ventola",
  "Select a climate entity": "Seleziona un termostato",
  "Invalid field": "Campo non valido",
  "Edit": "Modifica",
  "Save": "Salva",
  "Cancel": "Annulla",
  "Saved": "Salvato",
  "Saving…": "Salvataggio…",
  "No changes to save.": "Nessuna modifica da salvare.",
  "Unsaved changes": "Modifiche non salvate",
  "All periods using this temperature will change.": "Cambiano tutte le fasce con questa temperatura.",
  "Use 4 to 40 °C in 0.1 °C steps.": "Usa 4–40 °C a passi di 0,1 °C.",
  "must be lower than": "deve essere inferiore a",
  "Remove and extend the previous period": "Elimina ed estendi la fascia precedente",
  "Split period at": "Dividi fascia alle",
  "Minimum period: 20 min": "Durata minima: 20 min",
  "Start the next period at midnight": "Fai iniziare la fascia successiva a mezzanotte",
  "Keep at least one period per day": "Mantieni almeno una fascia al giorno",
  "Schedule changed elsewhere. Reload to discard your edits.": "Programma modificato da un altro dispositivo. Ricarica per scartare le modifiche locali.",
  "Discard and reload": "Scarta e ricarica",
  "Periods saved. Temperatures changed elsewhere. Reload.": "Fasce salvate. Temperature modificate altrove. Ricarica.",
  "Periods saved. Temperatures not confirmed. Reload.": "Fasce salvate. Temperature non confermate. Ricarica.",
  "Save not confirmed. Reload to check the schedule.": "Salvataggio non confermato. Ricarica per verificare il programma.",
  "Level": "Livello",
  "Start": "Inizio",
  "Move boundary": "Sposta confine",
  "Split period": "Dividi fascia",
  "Remove period": "Rimuovi fascia",
  "Add to…": "Aggiungi a…",
  "Device info": "Informazioni dispositivo",
  "Details": "Dettagli",
  "Weekly schedule": "Programmazione settimanale",
  "Retry": "Riprova",
  "Loading schedule…": "Caricamento programma…",
  "No schedule available": "Nessun programma disponibile",
  "Unable to load schedule": "Impossibile caricare il programma",
  "Close": "Chiudi",
  "Open native panel": "Apri pannello nativo",
  "History": "Cronologia",
  "Temperature history": "Storico temperatura",
  "Humidity history": "Storico umidità",
  "Air quality": "Qualità dell'aria",
  "Air quality history": "Storico qualità dell'aria",
  "Settings": "Impostazioni",
  "More options": "Altre opzioni",
  "Related": "Elementi correlati",
  "Current temperature": "Temperatura attuale",
  "Current temperature minus target": "Temperatura attuale meno temperatura impostata",
  "above target": "sopra il target",
  "below target": "sotto il target",
  "At target": "Temperatura raggiunta",
  "Target temperature": "Temperatura impostata",
  "Lower temperature": "Abbassa la temperatura",
  "Raise temperature": "Alza la temperatura",
  "Power": "Accensione",
  "Turn on": "Accendi",
  "Turn off": "Spegni",
  "Season": "Stagione",
  "Heat": "Inverno",
  "Cool": "Estate",
  "Heating": "Riscaldamento",
  "Cooling": "Raffrescamento",
  "Idle": "In attesa",
  "Preheating": "Preriscaldamento",
  "Defrosting": "Sbrinamento",
  "Drying": "Deumidificazione",
  "Preset": "Modalità",
  "Auto": "Automatico",
  "Manual": "Manuale",
  "Timed manual": "Manuale a tempo",
  "Absence": "Assenza",
  "Protection": "Protezione",
  "Reduction": "Riduzione",
  "Shorter duration": "Riduci durata",
  "Longer duration": "Aumenta durata",
  "Estimated remaining": "Tempo residuo stimato",
  "Inactive": "Inattivo",
  "Until": "Fino alle",
  "No estimate available": "Stima non disponibile",
  "Unavailable": "Non disponibile",
  "Fan speed": "Velocità ventola",
  "Fan unavailable": "Ventola non disponibile",
  "Manual speed": "Velocità manuale",
  "Last manual": "Ultima velocità manuale",
  "Adjusting speed selects Manual": "Regolando la velocità si passa a Manuale",
  "Fan control unavailable in Protection mode": "Controllo ventola non disponibile in modalità Protezione",
  "Fan control unavailable in Absence mode": "Controllo ventola non disponibile in modalità Assenza",
  "Fan control inactive until the output is active": "Controllo ventola disponibile quando l’uscita è attiva",
}));

function translator(hass) {
  const language = hass?.language || hass?.locale?.language ||
    document.querySelector("home-assistant")?.hass?.language || "en";
  return language.toLowerCase().startsWith("it") ? translateItalian : translateEnglish;
}
const translateItalian = text => italian.get(text) ?? text;
const translateEnglish = text => text;

// Capture the original template strings once, before any live data is rendered.
function staticLabels(root) {
  const labels = [];
  for (const element of root.querySelectorAll("ha-card *")) {
    for (const attr of ["aria-label", "title"]) {
      const key = element.getAttribute(attr);
      if (key) labels.push(t => element.setAttribute(attr, t(key)));
    }
    for (const node of element.childNodes) {
      if (node.nodeType !== Node.TEXT_NODE) continue;
      const key = node.textContent.trim();
      if (italian.has(key)) labels.push(t => { node.textContent = t(key); });
    }
  }
  return t => labels.forEach(apply => apply(t));
}

const fields = {
  entity: ["climate", "Thermostat"],
  fan: ["fan", "Fan"],
  duration: ["number", "Timed Manual Duration"],
  remaining: ["sensor", "Remaining time"],
  humidity: ["sensor", "Humidity"],
  air_quality: ["sensor", "Air quality"],
};
const airColors = new Map([["-2", "#e53935"], ["-1", "#fb8c00"], ["0", "#43a047"],
  ["1", "#9e9e9e"], ["2", "#9e9e9e"]]);
const live = s => s && !["unknown", "unavailable"].includes(s.state);
const numeric = n => n != null && n !== "" && Number.isFinite(Number(n));
function time(value) {
  if (!numeric(value)) return "—";
  const hours = Math.floor(value / 60), minutes = value % 60;
  if (!hours) return minutes + " min";
  return hours + " h" + (minutes ? " " + minutes + " min" : "");
}

function related(hass, config) {
  const states = hass.states, registry = hass.entities || {};
  const device = registry[config.entity]?.device_id;
  const siblings = device ? Object.keys(registry).filter(id =>
    registry[id].device_id === device && states[id]) : [];
  function find(key, matches) {
    if (config[key]) return states[config[key]];
    const choices = siblings.filter(id => id.startsWith(fields[key][0] + ".") && matches(states[id].attributes));
    return choices.length === 1 ? states[choices[0]] : undefined;
  }
  function roomSensor(key, matches) {
    const sensor = find(key, matches);
    if (config[key] || sensor) return sensor;
    if (key === "humidity" && numeric(states[config.entity]?.attributes.current_humidity)) return;
    // Some zones use a separate Vimar probe in the same room.
    const areaOf = entry => entry?.area_id || hass.devices?.[entry?.device_id]?.area_id;
    const area = areaOf(registry[config.entity]);
    if (!area) return;
    const candidates = Object.keys(registry).filter(id => id.startsWith("sensor.") &&
      registry[id].platform === "vimar_byme_plus" && areaOf(registry[id]) === area &&
      states[id] && matches(states[id].attributes));
    return candidates.length === 1 ? states[candidates[0]] : undefined;
  }
  return {
    fan: find("fan", a => "speed_control_available" in a),
    duration: find("duration", a => a.unit_of_measurement === "min" && a.step === 30),
    remaining: find("remaining", a => "estimated_end" in a),
    humidity: roomSensor("humidity", a => a.device_class === "humidity"),
    air: roomSensor("air_quality", a => a.device_class === "enum" &&
      a.options?.length === airColors.size && a.options.every(value => airColors.has(String(value)))),
  };
}

const template = document.createElement("template");
template.innerHTML = `
<style>
:host{display:block;--ink:var(--primary-text-color);--sub:var(--secondary-text-color);--accent:var(--primary-color,#008f99)}
ha-card{padding:18px;display:grid;gap:15px;color:var(--ink);font-size:14px;container-type:inline-size}
*{box-sizing:border-box}
[hidden]{display:none!important}
.row,.group,button{display:flex;align-items:center;gap:8px}
.row{justify-content:space-between}
.group{min-width:0}
button,select{color:inherit;font:inherit;cursor:pointer;border:0;background:transparent}
button{min-height:40px;min-width:40px;border-radius:20px;justify-content:center;padding:0 10px;font-weight:550}
button:hover:not(:disabled){background:color-mix(in srgb,var(--accent) 12%,transparent)}
button:disabled:not([aria-pressed=true]),select:disabled,input:disabled{opacity:.48;cursor:default}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--accent)}
.pill,select,.stepper{background:color-mix(in srgb,var(--ink) 6%,transparent);border-radius:22px}
select{max-width:100%;height:42px;padding:0 12px;font-weight:550}
option{background:var(--card-background-color,#fff);color:var(--ink)}
#title{padding:0;text-align:left;justify-content:flex-start;font-size:18px;min-width:0}
#name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#status{font-size:13px;color:var(--sub);margin-top:-5px}
button[aria-pressed=true]{color:var(--ink);background:color-mix(in srgb,var(--accent) 24%,transparent)}
#hero{background:linear-gradient(115deg,color-mix(in srgb,var(--accent) 13%,transparent),color-mix(in srgb,var(--accent) 3%,transparent));border-radius:18px;padding:16px;flex-wrap:wrap}
#reading{font-size:clamp(34px,12cqw,48px);font-weight:450;letter-spacing:-1.6px}
small{display:block;color:var(--sub);font-size:12px;line-height:1.55}
b,output,#reading{font-variant-numeric:tabular-nums}
b{font-size:16px;font-weight:550}
#reading,#humidity{padding:0 4px;margin-left:-4px;min-height:28px;border-radius:8px;max-width:100%}
.measurements{min-width:0}
#readings{flex-wrap:wrap;gap:0 6px}
#readings button{flex:none}
#probes{display:flex;align-items:center}
#air{min-width:28px;min-height:28px;padding:0;--mdc-icon-size:18px}
#humidity:disabled{opacity:1}
#humidity{font-size:18px;color:var(--sub);gap:3px}
ha-icon{--mdc-icon-size:20px}
.stepper{gap:0;justify-content:space-between}
.stepper button{font-size:22px;font-weight:400}
.stepper b{min-width:50px;text-align:center}
section{border-top:1px solid var(--divider-color,#8883);padding-top:14px;display:grid;gap:10px}
input[type=range]{width:100%;margin:0;height:30px;accent-color:var(--accent)}
#fanMode{gap:0}
#fanMode button{font-size:13px}
@container(max-width:345px){
 ha-card[lang=it] #seasonRow #season button{flex-direction:column;gap:1px}
 ha-card[lang=it] #fanMode button{padding:0 6px}
}
#message{font-size:13px;color:var(--error-color,#c43b40);overflow-wrap:anywhere}
.wrap{flex-wrap:wrap}
ha-card{gap:12px}
:host([popup]) ha-card{--ha-card-border-width:0;--ha-card-border-radius:0;border:0;box-shadow:none;border-radius:0}
#activity{font-size:16px;font-weight:600;line-height:1.35;color:var(--ink)}
#seasonRow{align-items:stretch}
#season{display:flex;gap:3px;padding:3px;border-radius:12px;background:color-mix(in srgb,var(--ink) 5%,transparent)}
#season button{flex:1;border-radius:9px;gap:5px;font-size:13px;padding:0 6px}
#season button[aria-pressed=true]{background:var(--accent);color:#fff}
#output{--mdc-icon-size:44px;color:var(--accent)}
#reading{font-size:36px}
#delta{font-size:14px;font-weight:600;font-variant-numeric:tabular-nums;color:var(--sub)}
#delta[data-sign="1"]{color:color-mix(in srgb,#ff792e 75%,var(--ink))}
#delta[data-sign="-1"]{color:color-mix(in srgb,#409cff 75%,var(--ink))}
.dialArea{position:relative;width:min(100%,360px);margin:auto}
.dialArea:has(>button:not([hidden])){padding-top:clamp(0px,72px - 25cqw,44px)}
.dialArea>button{position:absolute;top:0;width:40px;height:40px;padding:0;color:var(--sub)}
.dialArea>button:is(:hover,:focus-visible):enabled{color:var(--ink)}
#calendar,#configureZone{right:0}
#calendar:not([hidden])+#configureZone{top:48px}
.dialArea:has(#dayClock:not([hidden])),.dialArea:has(#calendar:not([hidden])+#configureZone:not([hidden])){padding-top:clamp(0px,170px - 50cqw,68px)}
#dayClock{left:0;width:clamp(62px,20cqw,74px);height:auto;aspect-ratio:1;border:0;border-radius:50%;flex-direction:column;gap:2px;color:var(--ink)}
#dayClock::before{content:"";position:absolute;inset:0;border-radius:50%;background:var(--periods);mask:radial-gradient(closest-side,transparent calc(100% - 6px),black calc(100% - 5px))}
#dayMarker{position:absolute;inset:2.5px;transform:rotate(var(--now));pointer-events:none}
#dayMarker::before{content:"";position:absolute;left:50%;top:0;transform:translate(-50%,-50%);width:7px;height:7px;border-radius:50%;background:var(--level);border:2px solid white;box-shadow:0 1px 4px #0009}
#dayTime{font-size:clamp(13px,4.4cqw,16px);line-height:1.15;font-variant-numeric:tabular-nums}
#dayLevel{font-size:12px;line-height:1.1;color:var(--sub)}
#dial{position:relative;width:min(100%,264px);margin:auto;aspect-ratio:260/208}
#face{width:100%;height:100%;display:block;touch-action:none;cursor:pointer}
#face[aria-disabled=true]{cursor:default;touch-action:auto}
#face:focus{outline:none}
#face:focus-visible #knob{filter:drop-shadow(0 0 3px var(--ink))}
#track{stroke:color-mix(in srgb,var(--ink) 10%,transparent)}
#fill{stroke:var(--accent);opacity:.58}
#fill.active{opacity:1}
#knob{stroke:var(--accent);fill:white;stroke-width:3}
#ambient{fill:var(--ink);stroke:var(--card-background-color,#222);stroke-width:1.5}
#center{position:absolute;inset:30% 0 auto;text-align:center;pointer-events:none}
#target{font-size:clamp(32px,13cqw,42px);font-weight:450;letter-spacing:-1px}
#buttons{position:absolute;bottom:1%;width:100%;justify-content:center;pointer-events:none}
#buttons button,.dialArea>button{border:1px solid var(--divider-color,#8886)}
#buttons button{pointer-events:auto;font-size:22px}
#remainingRow[aria-disabled=true]{opacity:.5}
#percent{font-size:20px}
#heading{gap:2px;position:relative}
#heading button{padding:0 7px;min-width:36px}
#heading #title{min-width:0;flex:1;padding:6px 14px;display:grid;grid-template-columns:minmax(0,1fr);gap:1px;line-height:1.2;border-radius:16px}
#area{font-size:11px;text-transform:uppercase;color:var(--sub);font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#menu{border:1px solid var(--divider-color,#8886);position:absolute;top:100%;right:0;z-index:5;background:var(--card-background-color,#fff);padding:6px;border-radius:12px;box-shadow:0 4px 18px #0004}
#heading #menu button{width:100%;padding:0 12px;white-space:nowrap;}
#menu button{width:100%;justify-content:flex-start;font-size:14px}
#heading #menu #addTo{border-radius:0;border-bottom:1px solid var(--divider-color,#8886)}
#hero{padding:12px;gap:8px;flex-wrap:nowrap}
#hero small{line-height:1.25}
#mode{flex-shrink:0}
#mode{position:relative;display:flex;align-items:center;gap:9px;border-radius:12px;padding:8px 12px;background:color-mix(in srgb,var(--ink) 7%,transparent);cursor:pointer}
#mode::before{content:"";width:6px;height:6px;background:currentColor;border-radius:50%}
#mode:focus-within{outline:2px solid var(--accent)}
#preset{position:absolute;inset:0;width:100%;height:100%;opacity:0}
#humidity ha-icon{--mdc-icon-size:18px}
#season{flex:1}
#power{flex:0 0 84px;height:46px;border-radius:16px;gap:6px;font-size:15px}
#mode>span{display:grid}
#presetLabel,#mode>span::after{grid-area:2/1;font-weight:550;white-space:nowrap}
#mode>span::after{content:attr(data-longest);visibility:hidden}
#power ha-icon{--mdc-icon-size:24px}
#power[aria-pressed=true]{color:var(--accent)}
#durationRow>.group:first-child{flex:1;min-width:105px;line-height:1.35}
#durationRow>.stepper{flex-shrink:0}
#heat[aria-pressed=true]{background:#d85e1d}
#cool[aria-pressed=true]{background:#2975ce}
:host([standby]) #fill,:host([standby]) #knob{opacity:.42}
:host([standby]) #target,:host([standby]) #output{opacity:.72}
:host([standby]) #season button[aria-pressed=true]{opacity:.56}
#fan[aria-disabled=true]>.row{opacity:.48}
#fan[aria-disabled=true] button:disabled{opacity:1;cursor:default}
:host([standby]) #mode::before{opacity:.45}
:host([standby]) #mode{cursor:default}
:host([standby]) #hero{background:color-mix(in srgb,var(--accent) 6%,transparent)}
#duration{min-width:78px;font-size:15px}
@container(max-width:325px){
 #hero{padding:10px;gap:6px}
 #output{--mdc-icon-size:28px}
 #reading{font-size:28px}
 #mode{gap:5px;padding:8px;font-size:13px}
 #power{flex-basis:72px;padding:0 6px}
 #heading #title{padding:6px 10px}
 #season button{font-size:12px;padding:0 3px}
 #heading button{min-width:32px;padding:0 4px}
}
@container(max-width:255px){#durationRow{flex-direction:column;align-items:stretch}#hero{flex-wrap:wrap}#seasonRow{flex-wrap:wrap}#season{min-width:135px}#mode{margin-left:auto}}
#week{width:min(940px,96vw);max-width:96vw;max-height:92dvh;overflow:hidden;background:var(--card-background-color,#fff);color:var(--ink);border:0;border-radius:18px;padding:clamp(12px,3vw,26px);font:inherit;font-variant-numeric:tabular-nums}
#week[open]{display:flex;flex-direction:column}
#week .weekHeader,#weekFooter{flex:none}
#weekBody{min-height:0;overflow:auto;overscroll-behavior:contain;padding:0 2px 6px}
#zonePanel,#dayCopy,#weekReview{width:min(440px,96vw);max-width:96vw;max-height:92dvh;background:var(--card-background-color,#fff);color:var(--ink);border:0;border-radius:18px;padding:16px;font:inherit;overscroll-behavior:contain}
#weekReview::backdrop,#dayCopy::backdrop{background:#0008}
#dayCopy h2{margin:0;font-size:18px}
#dayCopy p{font-size:13px;color:var(--sub)}
#dayCopy label{display:grid;grid-template-columns:22px minmax(0,1fr) 45%;align-items:center;gap:8px;min-height:44px;padding:4px 8px;cursor:pointer;border-radius:8px}
#dayCopy label:has(:checked){background:color-mix(in srgb,var(--week-color) 14%,transparent)}
#dayCopy label:has(:disabled){opacity:.55;cursor:default}
#dayCopy input{accent-color:var(--week-color);width:18px;height:18px;margin:0}
#dayCopy .bars{display:flex;overflow:hidden;border-radius:5px;height:16px}
#daySource .bars{margin-top:8px;height:22px}
#daySource b,#dayCopy label span:first-letter{text-transform:capitalize}
#dayCopy .group{justify-content:end;margin-top:12px}
#dayApply{background:var(--week-color);color:white}
#dayAll,#weekDetails .copyDay{color:var(--week-color);font-size:14px}
#weekDetails .dayHeading{width:100%;text-transform:capitalize}
#zonePanel[open]{display:flex;flex-direction:column;gap:12px}
#zonePanel h2{margin:0;font-size:18px}
#zoneName,#zonePanel p{color:var(--sub);margin:3px 0;font-size:13px}
#zoneFields{overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--divider-color,#8886) transparent}
#zoneFields h3{margin:10px 0;font-size:15px}
#zoneFields section{display:grid;align-items:center;gap:8px;padding:10px;border-radius:12px;background:color-mix(in srgb,var(--ink) 5%,transparent)}
#zoneFields strong{font-size:14px;--mdc-icon-size:16px;flex-wrap:wrap;display:flex;justify-content:center;align-items:center;gap:4px}
#zoneFields .heat{color:#d67034}
#zoneFields .cool{color:#477bd5}
#zoneFields input,#zoneFields select,#groupValues input,#groupAction{width:100%;min-width:0;font:inherit;font-size:16px;padding:6px;border:1px solid var(--divider-color,#8886);color:inherit;background:var(--card-background-color,#fff);border-radius:8px;min-height:40px}
#zoneFields input:invalid,#zoneStatus[data-error]{color:var(--error-color,#dc4545)}
#zoneFields input:invalid{border-color:currentColor}
#zoneFields span,#zoneFields label{font-size:14px;overflow-wrap:anywhere}
#zoneFields [data-changed]:valid{border-color:var(--accent)}
#zoneFields .device{grid-template-columns: minmax(0,1fr) minmax(0,1.45fr)}
#zoneFields .device label{display:flex;align-items:center;gap:6px;min-height:40px;--mdc-icon-size:16px}
#zoneFields .device ha-icon{flex:none}
#zoneFields .device label span{color:var(--ink)}
#zoneFields .device .toggle{grid-column:1/-1;justify-content:space-between;cursor:pointer}
#zoneFields input[role=switch]{appearance:none;flex:none;width:42px;min-height:24px;margin:0;padding:2px;border-radius:20px;cursor:pointer;background:color-mix(in srgb,var(--ink) 35%,transparent)}
#zoneFields input[role=switch]::before{content:"";display:block;width:18px;height:18px;border-radius:50%;background:white}
#zoneFields input[role=switch]:checked{background:var(--accent)}
#zoneFields input[role=switch]:checked::before{transform:translateX(18px)}
#zoneFields input[role=switch][data-changed]{outline:1px solid var(--accent);outline-offset:2px}
#zoneFields input[role=switch]:disabled{opacity:.5;cursor:default}
@media(max-width:440px){#zoneFields .device{grid-template-columns:repeat(2,minmax(0,1fr))}#zoneFields .device .display,#zoneFields .device .display+select{grid-column:1/-1}#zoneFields .device .display{min-height:0}}
#zoneStatus{font-size:13px;min-height:18px}
#zoneFooter{flex-wrap:wrap;justify-content:flex-end;border-top:1px solid var(--divider-color,#8886);padding-top:10px}
#zoneSave{background:var(--primary-color,#147aa1);color:var(--text-primary-color,#fff)}
#zonePanel::backdrop,#week::backdrop,:is(#copyPanel,#groupPanel)::backdrop{background:#0007;touch-action:none}
:is(#copyPanel,#groupPanel){width:min(540px,96vw);max-width:96vw;height:min(740px,92dvh);max-height:92dvh;border:0;border-radius:18px;padding:16px;background:var(--card-background-color,#fff);color:var(--ink);font:inherit;overscroll-behavior:contain;overflow:hidden}
:is(#copyPanel,#groupPanel)[open]{display:flex;flex-direction:column;gap:12px}
:is(#copyPanel,#groupPanel) h2,:is(#copyPanel,#groupPanel) h3{margin:0;font-size:18px;overflow-wrap:anywhere}
:is(#copyPanel,#groupPanel) h3{font-size:15px}
:is(#copyPanel,#groupPanel) small,#copySource,#copySummary{color:var(--sub);font-size:13px;overflow-wrap:anywhere}
:is(#copyBody,#groupBody){flex:1;min-height:0;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--divider-color,#8886) transparent;padding:2px}
#copyDirection,#groupAction{margin-bottom:10px}
#zoneGroup{color:var(--primary-color,#147aa1);gap:5px;--mdc-icon-size:19px;font-size:14px;white-space:nowrap}
#groupPanel #groupValues{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px;padding:10px}
#groupPanel #groupValues label{display:grid;gap:6px;min-width:0;font-size:14px}
#groupValues input:invalid{border-color:var(--error-color,#dc4545);color:var(--error-color,#dc4545)}
#groupHint{margin-top:8px;line-height:1.4}
#groupPanel #groupHeat[aria-pressed=true]{background:#c66129}
#groupPanel #groupCool[aria-pressed=true]{background:#3971c7}
#groupTargets label span{margin-left:auto;color:var(--sub);font-size:13px;white-space:nowrap}
#groupResults p{margin:6px 0}
#groupResults>strong{margin-top:0}
#groupResults .seasonLabel{display:inline-flex;align-items:center;gap:4px;vertical-align:middle;--mdc-icon-size:16px}
#groupResults .seasonLabel ha-icon{color:#e77a38}
#groupResults .seasonLabel ha-icon[icon="mdi:snowflake"]{color:#5096ec}
#groupPanel #groupProgress{font-size:13px;color:var(--sub)}
@media(max-width:420px){#groupPanel #groupValues{gap:5px;padding:7px}#groupPanel #groupValues label{font-size:13px}#groupValues input::placeholder{font-size:13px}}
@media(max-width:390px){#zoneGroup span{display:none}}
:is(#copyPanel,#groupPanel) #copyDirection button[aria-pressed=true]{background:color-mix(in srgb,var(--copy-color) 14%,transparent);color:var(--ink);box-shadow:inset 0 0 0 1px var(--copy-color)}
#copyDirection [aria-pressed=true] ha-icon{color:var(--copy-color)}
#copyForm>.row{min-height:40px}
:is(#copyStatus,#groupStatus):empty{display:none}
:is(#copyPanel,#groupPanel) .choices{display:flex;gap:3px;background:color-mix(in srgb,var(--ink) 6%,transparent);border-radius:12px;padding:3px}
:is(#copyPanel,#groupPanel) .choices button{flex:1;min-width:0;padding:0 2px;font-size:13px;border-radius:9px;gap:4px;--mdc-icon-size:16px}
:is(#copyPanel,#groupPanel) [aria-pressed=true],:is(#copyNext,#groupNext){background:var(--copy-color);color:white}
:is(#copyPanel,#groupPanel) #copyHeat[aria-pressed=true]{background:#c66129}
:is(#copyPanel,#groupPanel) #copyCool[aria-pressed=true]{background:#3971c7}
:is(#copyPanel,#groupPanel) .row>button:not(#copyClose,#groupClose){color:var(--copy-color);font-size:13px}
:is(#copyPanel,#groupPanel) label{display:flex;align-items:center;gap:10px;min-height:44px;cursor:pointer;overflow-wrap:anywhere}
#copyPanel input,#groupTargets input{width:19px;height:19px;margin:0;flex:none;accent-color:var(--copy-color)}
:is(#copyPanel,#groupPanel) section{display:block;border-radius:12px;background:color-mix(in srgb,var(--ink) 5%,transparent);padding:2px 12px}
:is(#copyTargets,#groupTargets) label+label{border-top:1px solid var(--divider-color,#8886)}
#copyOptions>section{margin-top:12px;padding-bottom:10px}
#copyOptions label+label{border-top:1px solid var(--divider-color,#8886)}
#copyOptions small{display:block;line-height:1.4}
#copyOptions:has(:checked) small{color:var(--ink);font-weight:600}
:is(#copyResults,#groupResults,#reviewBody) section{margin-top:10px;padding:12px;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
:is(#copyResults,#groupResults,#reviewBody) h3+div,:is(#copyResults,#groupResults,#reviewBody) .day{margin-top:8px}
:is(#copyResults,#groupResults,#reviewBody) strong{display:block;margin:10px 0 4px;color:var(--sub)}
:is(#copyResults,#groupResults,#reviewBody) .diff{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:4px 0;font-size:14px}
#reviewBody .diff b,#copyResults .diff b,#groupResults .levelLabel{border-left:4px solid;padding-left:6px;white-space:nowrap}
:is(#copyResults,#groupResults,#reviewBody) .periods{display:flex;gap:4px;flex-wrap:wrap;margin:5px 0}
:is(#copyResults,#groupResults,#reviewBody) .periods span{padding:4px 6px;border-radius:5px;color:white;font-size:13px}
:is(#copyResults,#groupResults,#reviewBody) .periods small{align-self:center;min-width:42px}
:is(#copyResults,#groupResults,#reviewBody) .periods:first-of-type span{background:color-mix(in srgb,var(--ink) 9%,transparent);color:var(--ink)}
:is(#copyPanel,#groupPanel) .error{color:var(--error-color,#dc4545)}
:is(#copyFooter,#groupFooter){flex:none;justify-content:flex-end;border-top:1px solid var(--divider-color,#8886);padding-top:10px}
:is(#copyFooter,#groupFooter) button{min-width:72px}
:is(#copyPanel,#groupPanel) #copyDays{gap:2px}
@media(max-width:380px){:is(#copyPanel,#groupPanel){padding:12px}:is(#copyPanel,#groupPanel) #copyDays button{font-size:12px}}
#week h2{margin:0;font-size:18px;overflow-wrap:break-word}
#weekDirty,#zoneDirty{color:var(--week-color,var(--accent));font-size:14px;white-space:nowrap}
#weekDirty[hidden],#zoneDirty[hidden]{display:inline!important;visibility:hidden}
#weekZone{color:var(--sub);overflow-wrap:anywhere}
#week{container-type:inline-size;overscroll-behavior:contain}
#week .weekHeader{display:grid;grid-template-columns:fit-content(40%) minmax(0,1fr) auto;min-height:54px}
#week .weekHeader>.group:has(#weekClose[hidden]){display:none}
#weekNotice{height:54px;display:flex;align-items:center;justify-content:flex-end;min-width:0}
#weekNotice>:empty,#weekNotice:has(#weekStatus:not(:empty)) :is(#weekHint,#weekError){display:none}
#weekError,#weekSaveTip{white-space:pre-line}
#weekError{color:var(--error-color,#dc4545);font-weight:600}
#weekNotice>div{padding:10px 12px;background:color-mix(in srgb,var(--ink) 8%,transparent);border-radius:8px;font-size:13px;line-height:17px;max-height:100%;overflow:auto}
@container(max-width:600px){
  #week .weekHeader{grid-template-columns:minmax(0,1fr) auto;gap:6px;min-height:40px}
  #week .weekHeader:has(#weekClose[hidden]){grid-template-columns:min-content minmax(0,1fr)}
  #week .weekHeader>div:first-child{min-width:0}
  #week .weekHeader:has(#weekClose[hidden]) #weekZone{max-width:34cqw;overflow-wrap:break-word}
  #weekNotice{height:60px}
  #weekNotice>div{padding:5px 7px;line-height:16px;min-width:0;overflow-wrap:anywhere}
  #week .weekHeader>.group{grid-area:1/2}
  #week .weekHeader:has(#weekClose:not([hidden])) #weekNotice{grid-area:2/1/3/3;height:auto}
  #week .weekHeader:has(#weekClose:not([hidden])) #weekNotice:not(:has(div:not(:empty))){display:none}
}
@container(max-width:370px){
  #week .weekHeader:has(#weekClose[hidden]){grid-template-columns:fit-content(32%) minmax(0,1fr);row-gap:2px}
  #week .weekHeader:has(#weekClose[hidden])>div:first-child{display:contents}
  #week .weekHeader:has(#weekClose[hidden]) h2{grid-column:1/-1}
  #week .weekHeader:has(#weekClose[hidden]) #weekNotice{height:auto;min-height:44px}
}
@container(max-width:305px){
  #week .weekHeader:has(#weekClose[hidden]) #weekNotice{min-height:60px}
}
#weekControls,#weekKey,#weekModes,#weekFooter,#weekDetails,#weekDetails div,#weekKey label{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#weekControls{margin:16px 0;justify-content:space-between}
#weekModes{padding:3px;gap:3px;border-radius:12px;background:color-mix(in srgb,var(--ink) 6%,transparent);flex:0 1 246px;flex-wrap:nowrap}
#weekModes button{flex:1;border-radius:9px;gap:5px;font-size:13px;padding:0 6px}
#weekModes button[aria-pressed=true],#weekSave{background:var(--week-color);color:white}
#weekKey{font-size:13px}
#weekKey label,#weekDetails div{background:color-mix(in srgb,var(--ink) 6%,transparent);border-left:4px solid;border-radius:6px;padding:7px 10px;gap:6px}
#weekKey input,#weekDetails select{color:inherit;background:var(--card-background-color,#fff);border:1px solid var(--divider-color,#8886);border-radius:6px;font:inherit;padding:5px;min-height:36px}
#weekKey input{width:72px}
#weekKey b{display:inline-flex;align-items:center;gap:3px;white-space:nowrap}
#weekKey b ha-icon{display:inline-grid;place-items:center;width:22px;height:22px;color:var(--week-color)}
#weekKey input[aria-invalid=true]{outline:2px solid var(--error-color,#dc4545)}
#weekKey>span{font-size:16px;font-weight:700}

#weekDetails button:first-of-type:not(:disabled):hover{color:var(--error-color,#dc4545)}
#weekChart{display:grid;grid-template-columns:minmax(0,1fr);gap:4px;--day-width:clamp(38px,8cqw,68px);--edge:9px}
#weekChart button{padding:5px var(--edge);gap:0;border-radius:9px;justify-content:start;min-width:0}
#weekChart button[aria-pressed=true]{background:color-mix(in srgb,var(--week-color) 18%,transparent)}
#weekChart button[aria-pressed=true] strong{color:var(--week-color);text-decoration:underline;text-underline-offset:4px}
#weekChart strong{width:var(--day-width);text-align:left;text-transform:capitalize}
#weekChart .track{display:flex;flex:1;min-width:0;overflow:hidden;border-radius:7px;position:relative}
#weekChart .track .grip{position:absolute;top:0;bottom:0;width:14px;transform:translateX(-50%);cursor:ew-resize;touch-action:none;z-index:1;display:grid;place-items:center}
#weekChart .grip::after{content:"";height:18px;border:2px solid white;border-radius:4px;box-shadow:0 0 3px #0008}
#weekChart .track::after,#weekScale::after{content:"";position:absolute;inset:auto 0 0;height:6px;pointer-events:none;background:linear-gradient(to right,#fff9 1px,transparent 1px) 0 0/ calc(100% / 24) 100%,linear-gradient(to right,#fff5 1px,transparent 1px) 0 bottom/ calc(100% / 72) 3px repeat-x}
#weekChart .track span{height:36px;display:grid;place-items:center;overflow:hidden;white-space:nowrap;color:white;font-size:13px;container-type:inline-size;flex:none}
#weekChart .track b{font-weight:550}
#week .levelSource{cursor:grab;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
#weekKey b.levelSource{touch-action:none;min-height:26px}
#weekKey b.levelSource:hover{color:var(--week-color)}
#week .draggingLevel{cursor:grabbing}
#weekBody.copyingLevel .grip{pointer-events:none}
#weekChart .track .dropLevel{outline:2px solid white;outline-offset:-2px;box-shadow:inset 0 0 0 4px var(--drop-color)}
#levelGhost{position:absolute;z-index:3;pointer-events:none;transform:translate(-50%,-100%);white-space:nowrap;border:1px solid #fffc;border-radius:12px;padding:5px 10px;color:white;font-size:13px;font-weight:600;box-shadow:0 2px 8px #0006}
@container(max-width:54px){#weekChart .track b{display:none}}
#weekScale{position:relative;height:25px;margin:0 var(--edge) 0 calc(var(--edge) + var(--day-width));font-size:12px;color:var(--sub)}
#weekScale::after{filter:drop-shadow(0 0 1px #555);background-color:#8884;border-radius:2px}
#weekScale span{position:absolute;transform:translateX(-50%)}
#weekChart{position:relative}
#weekNow{position:absolute;inset:0 var(--edge) 5px calc(var(--edge) + var(--day-width));pointer-events:none}
#weekNow time{position:absolute;top:-2px;left:clamp(23px,var(--now),100% - 23px);transform:translateX(-50%);width:46px;text-align:center;border-radius:6px;background:var(--ink);color:var(--card-background-color,#fff);font-size:12px;font-weight:700;line-height:18px;font-variant-numeric:tabular-nums}
#weekNow::before,#weekNow::after{content:"";position:absolute;left:var(--now);transform:translateX(-50%);border-radius:8px}
#weekNow::before{top:22px;bottom:0;width:2px;background:#fffc;box-shadow:0 0 2px #0009;mask:var(--line-mask,none)}
#weekNow::after{top:18px;width:6px;height:6px;background:var(--week-color);border:1px solid white;box-shadow:0 1px 3px #0007}
#weekDetails{margin:14px 0 0;font-size:13px}
#weekDetails>b{text-transform:capitalize}
#weekDetails div:has(select){width:100%;padding:5px 8px}
#weekDetails select.level{margin-left:auto;border-left:4px solid var(--level-color);padding-inline-start:8px;align-items:center}
#weekDetails select.level option{background:var(--level-color);color:white}
@supports (appearance:base-select) and selector(::picker(select)){
 #weekDetails select.level,#weekDetails select.level::picker(select){appearance:base-select}
 #weekDetails select.level::picker(select){background:var(--card-background-color,#fff);border:1px solid var(--divider-color,#8886);border-radius:8px;padding:4px;box-shadow:0 4px 16px #0004}
 #weekDetails select.level option{display:flex;align-items:center;gap:8px;padding:6px 10px 6px 6px;min-height:36px;border-radius:4px;background:transparent;color:var(--ink)}
 #weekDetails select.level option::before{content:"";width:4px;height:1.2em;border-radius:2px;background:var(--level-color)}
 #weekDetails select.level option::checkmark{display:none}
 #weekDetails select.level option:checked{background:color-mix(in srgb,var(--level-color) 20%,transparent);font-weight:600}
 #weekDetails select.level option:is(:hover,:focus-visible){background:color-mix(in srgb,var(--level-color) 35%,transparent)}
}
#weekDetails button{padding:0;font-size:20px}
#weekPreview{margin-right:auto;color:var(--week-color)}
#weekReview[open]{width:min(540px,96vw);display:flex;flex-direction:column;gap:10px}
#reviewBody{overflow:auto;overscroll-behavior:contain;min-height:0;font-variant-numeric:tabular-nums;container-type:inline-size}
#reviewBody .day{background:color-mix(in srgb,var(--ink) 5%,transparent);border-radius:10px;padding:10px}
#reviewBody .day b{text-transform:capitalize}
#reviewBody .periods span{padding-inline:6px;white-space:nowrap}
#reviewBody .periods:first-of-type span{padding-left:2px}
@container(max-width:325px){
 #reviewBody .periods span{font-size:12px;padding-inline:5px}
 #reviewBody .periods:first-of-type span{padding-left:1px}
}
@container(max-width:282px){#reviewBody .periods small{width:100%}}
#reviewZone,#reviewBody small,#reviewBody p{font-size:13px;color:var(--sub)}
#reviewZone{overflow-wrap:anywhere}
#weekReview .group{justify-content:flex-end;border-top:1px solid var(--divider-color,#8886);padding-top:10px}
#reviewSave{background:var(--week-color);color:white}
@container(max-width:340px){#weekFooter{gap:4px}#weekFooter button{padding:0 7px;font-size:14px}}
#weekSaveWrap{position:relative;display:flex;border-radius:12px}
#weekSave:disabled{pointer-events:none}
#weekSaveWrap[tabindex]{cursor:help}
#weekSaveTip{position:absolute;bottom:calc(100% + 8px);right:0;z-index:3;width:max-content;max-width:min(290px,90cqw);padding:9px 12px;border-radius:8px;background:var(--primary-text-color,#222);color:var(--card-background-color,#fff);font-size:13px;line-height:1.4;box-shadow:0 2px 8px #0003}
#weekFooter{justify-content:flex-end;background:var(--card-background-color,#fff);padding:10px 2px 0;margin-top:0;border-top:1px solid var(--divider-color,#8886)}
#weekBody[inert]{opacity:.55}
@container(max-width:680px){#weekScale .hour{display:none}#weekKey{width:100%;justify-content:space-between;gap:4px}#weekModes{flex:1 1 100%}#weekKey label{font-size:12px;padding:6px;gap:4px}#weekDetails>b{width:100%}#weekChart strong{font-size:12px}}
@container(max-width:430px){#weekChart{--edge:7px}#weekKey label{flex:1;display:grid;grid-template-columns:auto auto;justify-content:center;min-width:0;padding:6px 2px;gap:3px}
#weekKey label>:nth-child(2){grid-area:2/1/3/3;justify-self:center}
#weekKey label>.unit{grid-area:1/2;font-size:11px}#weekKey b{gap:2px}#weekKey input{width:100%;max-width:76px}#weekDetails div:has(select){display:grid;grid-template-columns:auto 1fr 40px 40px}#weekDetails select:last-of-type{grid-row:2;grid-column:1/3;width:100%}#weekDetails button{grid-row:2}#week h2{font-size:16px}#week>.row .group{gap:0}#week>.row button{padding:0}}
@container(max-width:300px){#weekScale .third{display:none}}
</style>
<ha-card>
 <div id="heading" class="row">
  <button id="close" aria-label="Close" hidden><ha-icon icon="mdi:close"></ha-icon></button>
  <button id="title" title="Open native panel"><span id="area"></span><span id="name"></span></button>
  <button id="mainGroup" hidden aria-label="Group settings" title="Group settings" aria-haspopup="dialog" aria-controls="groupPanel"><ha-icon icon="mdi:home-group"></ha-icon></button>
  <button id="history" aria-label="History" title="History"><ha-icon icon="mdi:chart-box-outline"></ha-icon></button>
  <button id="settings" aria-label="Settings" title="Settings"><ha-icon icon="mdi:cog-outline"></ha-icon></button>
  <button id="menuToggle" aria-label="More options" aria-expanded="false" aria-controls="menu"><ha-icon icon="mdi:dots-vertical"></ha-icon></button>
  <div id="menu" hidden>
   <button id="addTo"><ha-icon icon="mdi:plus-box-multiple-outline"></ha-icon>Add to…</button>
   <button id="deviceInfo"><ha-icon icon="mdi:devices"></ha-icon>Device info</button>
   <button id="related"><ha-icon icon="mdi:link-variant"></ha-icon>Related</button>
   <button id="details"><ha-icon icon="mdi:information-outline"></ha-icon>Details</button>
   <button id="native"><ha-icon icon="mdi:open-in-new"></ha-icon>Open native panel</button>
  </div>
 </div>
 <div id="status" hidden></div>
 <div id="hero" class="row">
  <div class="group"><ha-icon id="output" hidden></ha-icon><div class="measurements">
   <small>Current temperature</small>
   <div id="readings" class="group">
    <button id="reading" title="Temperature history"></button>
    <div id="probes">
     <button class="group" id="humidity" title="Humidity history"><ha-icon icon="mdi:water-percent"></ha-icon><span id="rh"></span></button>
     <button id="air" hidden><ha-icon icon="mdi:air-filter"></ha-icon></button>
    </div>
   </div>
   <div id="delta" hidden></div>
  </div></div>
 <button class="pill" id="power" aria-label="Power"><ha-icon icon="mdi:power"></ha-icon><span id="powerState"></span></button>
 </div>
 <div class="dialArea">
  <div id="dial">
   <svg id="face" viewBox="0 0 260 208" role="slider" aria-label="Target temperature" tabindex="0">
    <g fill="none" stroke-width="16" stroke-linecap="round">
     <path id="track" d="M 52.705 188.597 A 104 104 0 1 1 207.295 188.597"/>
     <path id="fill"/>
    </g>
    <circle id="knob" r="9"/><circle id="ambient" r="4"/>
   </svg>
   <div id="center"><small id="activity"></small><b id="target"></b></div>
   <div id="buttons" class="group"><button id="down" aria-label="Lower temperature">&minus;</button><button id="up" aria-label="Raise temperature">+</button></div>
  </div>
  <button id="dayClock" hidden aria-haspopup="dialog" aria-controls="week">
   <time id="dayTime"></time><span id="dayLevel"></span><span id="dayMarker" aria-hidden="true"></span>
  </button>
  <button id="calendar" hidden aria-label="Weekly schedule" title="Weekly schedule" aria-haspopup="dialog" aria-controls="week"><ha-icon icon="mdi:calendar-clock"></ha-icon></button>
  <button id="configureZone" hidden aria-label="Thermostat settings" title="Thermostat settings" aria-haspopup="dialog" aria-controls="zonePanel"><ha-icon icon="mdi:tune-variant"></ha-icon></button>
 </div>
 <div class="row" id="seasonRow">
 <div id="season" role="group" aria-label="Season">
  <button id="heat"><ha-icon icon="mdi:fire"></ha-icon>Heat</button>
  <button id="cool"><ha-icon icon="mdi:snowflake"></ha-icon>Cool</button>
 </div>
  <label id="mode"><span><small>Preset</small><span id="presetLabel"></span></span><select id="preset" aria-label="Preset"></select></label>
 </div>
 <section id="timer">
  <div id="durationRow" class="row wrap"><span class="group"><ha-icon icon="mdi:timer-outline"></ha-icon>Timed Manual Duration</span>
  <div class="group stepper"><button id="less" aria-label="Shorter duration">−</button><b id="duration"></b><button id="more" aria-label="Longer duration">+</button></div></div>
  <div class="row" id="remainingRow"><div>Estimated remaining<small id="end"></small></div><b id="remaining"></b></div>
 </section>
 <section id="fan">
  <div class="row wrap"><div class="group"><ha-icon icon="mdi:fan"></ha-icon><b id="percent"></b></div>
  <div id="fanMode" class="group pill"><button id="auto">Auto</button><button id="manual">Manual</button></div></div>
  <input id="speed" type="range" min="1" max="100" step="1" aria-label="Fan speed">
  <small id="fanHint"></small>
 </section>
 <div id="message" role="alert" hidden></div>
 <dialog id="zonePanel" aria-labelledby="zoneTitle">
  <div class="row"><div><h2 id="zoneTitle">Thermostat settings<span id="zoneDirty" role="img" aria-label="Unsaved changes" title="Unsaved changes" hidden>&nbsp;&#9679;</span></h2><div id="zoneName"></div></div>
   <div class="group"><button id="zoneGroup" hidden title="Group settings" aria-label="Group settings"><ha-icon icon="mdi:home-group"></ha-icon><span>Group</span></button>
    <button id="zoneClose" aria-label="Close"><ha-icon icon="mdi:close"></ha-icon></button></div></div>
  <div id="zoneFields"></div>
  <div id="zoneStatus" role="status"></div>
  <div id="zoneFooter" class="group"><button id="zoneCancel">Cancel</button>
   <button id="zoneReload" hidden>Retry</button><button id="zoneSave" disabled>Save</button></div>
 </dialog>
 <dialog id="week" aria-labelledby="weekTitle">
  <div class="row weekHeader">
   <div><h2 id="weekTitle">Weekly schedule<span id="weekDirty" role="img" aria-label="Unsaved changes" title="Unsaved changes" hidden>&nbsp;&#9679;</span></h2><div id="weekZone"></div></div>
   <div id="weekNotice">
    <div id="weekStatus" role="status"></div>
    <div id="weekHint" role="status"></div>
    <div id="weekError" role="alert"></div>
   </div>
   <div class="group">
    <button id="weekCopy" hidden title="Copy schedule" aria-label="Copy schedule"><ha-icon icon="mdi:content-copy"></ha-icon></button>
    <button id="weekEdit" hidden title="Edit" aria-label="Edit"><ha-icon icon="mdi:pencil-outline"></ha-icon></button>
    <button id="weekRetry" hidden aria-label="Retry" title="Retry"><ha-icon icon="mdi:refresh"></ha-icon></button>
    <button id="weekClose" aria-label="Close"><ha-icon icon="mdi:close"></ha-icon></button>
   </div>
  </div>
  <div id="weekBody" hidden>
   <div id="weekControls">
    <div id="weekModes" role="group" aria-label="Season">
     <button id="weekHeat"><ha-icon icon="mdi:fire"></ha-icon>Heat</button>
     <button id="weekCool"><ha-icon icon="mdi:snowflake"></ha-icon>Cool</button>
    </div>
    <div id="weekKey"></div>
   </div>
   <div id="weekChart"></div>
   <div id="weekDetails"></div>
  </div>
  <div id="levelGhost" hidden aria-hidden="true"></div>
  <div id="weekFooter" hidden><button id="weekPreview">Preview</button><button id="weekCancel">Cancel</button><span id="weekSaveWrap">
    <button id="weekSave">Save</button><span id="weekSaveTip" role="tooltip" hidden></span>
   </span></div>
  <dialog id="weekReview" aria-labelledby="reviewTitle">
   <div><h2 id="reviewTitle">Schedule changes</h2><div id="reviewZone"></div></div>
   <div id="reviewBody"></div>
   <div class="group"><button id="reviewBack">Back</button><button id="reviewSave">Save</button></div>
  </dialog>
  <dialog id="dayCopy" aria-labelledby="dayTitle">
   <div class="row"><h2 id="dayTitle">Copy day</h2><button id="dayAll">Select all</button></div>
   <div id="daySource"></div>
   <p>Replace the selected days in this draft. Save the week to apply.</p>
   <div id="dayTargets"></div>
   <div class="group"><button id="dayCancel">Cancel</button><button id="dayApply">Copy</button></div>
  </dialog>
 </dialog>
 <dialog id="groupPanel" aria-labelledby="groupTitle">
  <div class="row"><h2 id="groupTitle">Group settings</h2>
   <button id="groupClose" aria-label="Close"><ha-icon icon="mdi:close"></ha-icon></button></div>
  <div id="groupBody">
   <div id="groupForm">
    <select id="groupAction" aria-label="Group action">
     <option value="set_program_setpoints">Program temperatures · T1 / T2 / T3</option>
     <option value="set_auxiliary_setpoints">Preset temperatures</option>
     <option value="set_season">Active season</option>
    </select>
    <div class="choices" role="group" aria-label="Season">
     <button id="groupHeat"><ha-icon icon="mdi:fire"></ha-icon>Heat</button>
     <button id="groupCool"><ha-icon icon="mdi:snowflake"></ha-icon>Cool</button>
    </div>
    <section id="groupValues"></section>
    <small id="groupHint"></small>
    <div class="row"><h3>Thermostats</h3><button id="groupAll"></button></div>
    <section id="groupTargets"></section>
   </div>
   <div id="groupResults" hidden></div>
  </div>
  <div id="groupStatus" role="status"></div>
  <div id="groupFooter" class="group"><span id="groupProgress"></span><button id="groupBack">Cancel</button><button id="groupNext">Preview</button></div>
 </dialog>
 <dialog id="copyPanel" aria-labelledby="copyTitle">
  <div class="row"><div><h2 id="copyTitle">Copy schedule</h2><div id="copySource"></div></div>
   <button id="copyClose" aria-label="Close"><ha-icon icon="mdi:close"></ha-icon></button></div>
  <div id="copyBody">
   <div id="copyForm">
    <div class="choices" id="copyDirection" role="group" aria-label="Copy direction">
     <button id="copyTo"><ha-icon icon="mdi:export-variant"></ha-icon>Copy to</button>
     <button id="copyFrom"><ha-icon icon="mdi:import"></ha-icon>Copy from</button>
    </div>
    <div class="choices" role="group" aria-label="Season">
     <button id="copyHeat"><ha-icon icon="mdi:fire"></ha-icon>Heat</button>
     <button id="copyCool"><ha-icon icon="mdi:snowflake"></ha-icon>Cool</button>
     <button id="copyBoth">Both</button>
    </div>
    <div class="row"><h3>Days</h3><button id="copyAllDays"></button></div>
    <div class="choices" id="copyDays" role="group" aria-label="Days"></div>
    <div id="copyOptions"><section>
     <label><input id="copyLevels" type="checkbox">Copy T1, T2 and T3</label>
     <label id="copyExtraRow"><input id="copyExtra" type="checkbox">Copy Reduction, Economy and Protection</label>
     <small id="copyHint"></small>
    </section></div>
    <div class="row"><h3 id="copyListTitle"></h3><button id="copyAllTargets"></button></div>
    <section id="copyTargets"></section>
   </div>
   <div id="copyResults" hidden></div>
  </div>
  <div id="copyStatus" role="status"></div>
  <div id="copyFooter" class="group"><button id="copyBack">Cancel</button><button id="copyNext">Preview</button></div>
 </dialog>
</ha-card>`;

const weekDays = ["mon","tue","wed","thu","fri","sat","sun"];
const weekColors = ["#317040","#627918","#b6510e"];
const slotTime = slot => String(Math.floor(slot / 3)).padStart(2,"0") + ":" + String(slot % 3 * 20).padStart(2,"0");
const timeSlot = time => Number(time.slice(0,2)) * 3 + Number(time.slice(3)) / 20;
function scheduleTime(timeZone) {
  const parts = new Intl.DateTimeFormat("en-GB",{
    timeZone,weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"
  }).formatToParts(new Date());
  const {weekday,hour,minute} = Object.fromEntries(parts.map(p => [p.type,p.value]));
  return {day:weekDays.indexOf(weekday.toLowerCase()),minutes:Number(hour)*60+Number(minute),text:hour+":"+minute};
}
const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
function addWeekElement(parent, tag, text = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  parent.append(el);
  return el;
}

// Keep edits local to one season. Only Save may send write actions.
// Each open modal owns its lock so closing the calendar keeps the climate popup locked.
function lockBackground(dialog) {
  const style = document.createElement("style");
  style.textContent = "html,body{overflow:hidden!important;overscroll-behavior:none!important}";
  if (["week","zonePanel","groupPanel"].includes(dialog.id)) style.textContent += "dialog[data-vimar-climate]{overflow:hidden!important}";
  document.head.append(style);
  const controller = new AbortController();
  const guard = event => {
    if (event.target === dialog && event.cancelable && !event.ctrlKey &&
        (!event.touches || event.touches.length === 1)) event.preventDefault();
  };
  for (const type of ["wheel","touchmove"]) {
    dialog.addEventListener(type,guard,{passive:false,signal:controller.signal});
  }
  return () => {
    controller.abort();
    style.remove();
  };
}

class WeeklySchedule {
  constructor(card) {
    this.card = card;
    const u = this.ui = card.ui;
    // Measure each explicit error line before allowing automatic wrapping.
    const fitNotice = () => {
      if (!u.week.open || !u.weekNotice.clientWidth) return;
      const message = [...u.weekNotice.children].find(el => el.offsetWidth);
      if (!message) return;
      message.style.whiteSpace = "pre";
      for (const size of [13,12.5,12]) {
        message.style.fontSize = size+"px";
        if (message.scrollWidth <= message.clientWidth) break;
      }
      message.style.whiteSpace = "";
    };
    const notices = new MutationObserver(fitNotice);
    const resize = typeof ResizeObserver === "function" ? new ResizeObserver(fitNotice) : null;
    u.dayClock.onclick = u.calendar.onclick = event => {
      this.entity = card.config.entity;
      this.season = card.season;
      this.day = event.currentTarget === u.dayClock ? card.clock.day : 0;
      this.revision = card.zone.attributes.vimar_schedule_revision;
      u.weekZone.textContent = card.zone.attributes.friendly_name || this.entity;
      u.week.showModal();
      notices.observe(u.weekNotice,{childList:true,subtree:true});
      resize?.observe(u.weekNotice);
      this.unlock?.();
      this.unlock = lockBackground(u.week);
      this.load();
    };
    u.weekClose.onclick = () => u.week.close();
    u.week.oncancel = event => {
      this.cancelLevelDrag?.();
      if (this.draft || this.saving) event.preventDefault();
    };
    // Let a swipe scroll the chart until a long press starts a copy.
    u.weekChart.addEventListener("touchmove",event => {
      if (!u.levelGhost.hidden && event.cancelable) event.preventDefault();
    },{passive:false});
    u.week.onclose = () => {
      if (u.week.open) return;
      this.cancelLevelDrag?.();
      this.copy.close();
      u.weekReview.close();
      u.dayCopy.close();
      notices.disconnect();
      resize?.disconnect();
      this.scaleResize?.disconnect();
      clearTimeout(this.nowTimer);
      this.unlock?.();
      clearTimeout(this.timer);
      this.request++;
      this.draft = null;
    };
    u.weekRetry.onclick = u.weekCancel.onclick = () => this.load();
    u.weekHeat.onclick = () => this.draw("heat");
    u.weekCool.onclick = () => this.draw("cool");
    u.weekEdit.onclick = () => {
      this.draft = structuredClone(this.programs[this.season]);
      this.draw(this.season);
    };
    const clearHint = () => { u.weekHint.textContent = ""; };
    u.week.addEventListener("pointerdown",clearHint,true);
    u.week.addEventListener("focusin",clearHint);
    // A disabled button cannot receive focus or taps. Its wrapper exposes the reason.
    const showTip = () => { u.weekSaveTip.hidden = !u.weekSave.disabled; };
    const hideTip = () => { u.weekSaveTip.hidden = true; };
    u.weekSaveWrap.onpointerenter = event => { if (event.pointerType === "mouse") showTip(); };
    u.weekSaveWrap.onpointerleave = event => { if (event.pointerType === "mouse") hideTip(); };
    u.weekSaveWrap.onfocus = showTip;
    u.weekSaveWrap.onclick = event => { if (event.target === u.weekSaveWrap) showTip(); };
    u.weekSaveWrap.onblur = hideTip;
    u.week.addEventListener("pointerdown",event => {
      if (!u.weekSaveWrap.contains(event.target)) hideTip();
    });
    u.week.addEventListener("keydown",event => {
      if (event.key === "Escape" && !u.weekSaveTip.hidden) {
        event.preventDefault();
        hideTip();
      }
    });
    u.weekBody.addEventListener("scroll",hideTip);
    u.weekPreview.onclick = () => this.previewChanges();
    u.reviewBack.onclick = () => u.weekReview.close();
    u.reviewSave.onclick = () => {
      u.weekReview.close();
      this.save();
    };
    u.weekSave.onclick = () => this.save();
    this.copy = new ScheduleCopy(this);
    this.request = 0;
  }

  t(text) { return this.card.translateLabel(text); }

  update(zone) {
    const u = this.ui;
    if (!u.week.open) return;
    if (!live(zone) || zone.entity_id !== this.entity || !zone.attributes.vimar_weekly_schedule) {
      u.week.close();
      return;
    }
    this.copy.update();
    const revision = zone.attributes.vimar_schedule_revision;
    if (revision === this.revision) return;
    this.revision = revision;
    if (this.saving) return;
    this.request++;
    clearTimeout(this.timer);
    if (this.draft) {
      this.block("Schedule changed elsewhere. Reload to discard your edits.");
      return;
    }
    u.weekEdit.disabled = true;
    u.weekCopy.hidden = true;
    // A single gateway write can generate several intermediate reports.
    this.timer = setTimeout(() => this.load(), 600);
  }

  setSaveReason(reason) {
    const {weekSave,weekSaveWrap,weekSaveTip} = this.ui;
    this.ui.weekPreview.disabled = weekSave.disabled = !!reason;
    weekSaveTip.hidden = true;
    weekSaveTip.textContent = reason;
    if (reason) {
      weekSaveWrap.tabIndex = 0;
      weekSaveWrap.setAttribute("role","group");
      weekSaveWrap.setAttribute("aria-labelledby","weekSave");
      weekSaveWrap.setAttribute("aria-describedby","weekSaveTip");
    } else {
      for (const attr of ["tabindex","role","aria-labelledby","aria-describedby"]) weekSaveWrap.removeAttribute(attr);
    }
  }

  block(message) {
    const u = this.ui;
    this.cancelLevelDrag?.();
    u.weekReview.close();
    u.dayCopy.close();
    u.weekStatus.textContent = this.t(message);
    u.weekHint.textContent = "";
    u.weekError.textContent = "";
    u.weekBody.inert = true;
    this.setSaveReason(u.weekStatus.textContent);
    u.weekCancel.disabled = false;
    u.weekCancel.textContent = this.t("Discard and reload");
    u.weekCancel.focus({preventScroll:true});
    u.weekBody.scrollTop = 0;
  }

  async read(service, entity = this.entity) {
    const result = await this.card._hass.callWS({
      type:"call_service", domain:"vimar_byme_plus", service,
      target:{entity_id:entity}, return_response:true
    });
    return result.response[entity];
  }

  async load(message = "") {
    const u = this.ui, request = ++this.request;
    clearTimeout(this.timer);
    this.draft = null;
    u.weekError.textContent = "";
    u.weekDirty.hidden = true;
    u.weekHint.textContent = "";
    u.weekBody.inert = false;
    u.weekBody.hidden = u.weekFooter.hidden = u.weekEdit.hidden = u.weekCopy.hidden = true;
    u.weekClose.hidden = false;
    u.weekRetry.hidden = true;
    u.weekStatus.textContent = this.t("Loading schedule…");
    try {
      const programs = await this.read("get_weekly_schedule");
      if (request !== this.request || !u.week.open) return;
      this.programs = programs;
      if (!programs?.heat && !programs?.cool) {
        u.weekStatus.textContent = this.t("No schedule available");
        return;
      }
      u.weekBody.hidden = false;
      u.weekHeat.hidden = !programs.heat;
      u.weekCool.hidden = !programs.cool;
      u.weekStatus.textContent = this.t(message);
      this.draw(programs[this.season] ? this.season : programs.heat ? "heat" : "cool");
    } catch {
      if (request !== this.request || !u.week.open) return;
      u.weekRetry.hidden = false;
      u.weekStatus.textContent = this.t("Unable to load schedule");
    }
  }

  changes(mergeAdjacent = false) {
    const base = this.programs[this.season];
    const days = {};
    this.draft.days.forEach((periods,i) => {
      // Preserve splits while editing. Only the gateway payload coalesces equal levels.
      const simple = list => list.map(({start,level}) => ({start,level}));
      const day = simple(periods);
      const result = mergeAdjacent ? day.filter((p,j) => !j || p.level !== day[j-1].level) : day;
      if (!same(result,simple(base.days[i]))) days[weekDays[i]] = result;
    });
    return {days, levels:!same(base.setpoints,this.draft.setpoints)};
  }

  validate(temperatureChanged = false) {
    const u = this.ui;
    const inputs = [...u.weekKey.querySelectorAll("input")];
    const values = this.draft.setpoints;
    const invalid = inputs.map(input => !input.validity.valid);
    const errors = [];
    if (invalid.some(Boolean)) errors.push(this.t("Use 4 to 40 °C in 0.1 °C steps."));
    for (const i of [0,1]) {
      if (inputs.length && values[i] >= values[i+1]) {
        invalid[i] = invalid[i+1] = true;
        errors.push("T"+(i+1)+" "+this.t("must be lower than")+" T"+(i+2)+".");
      }
    }
    inputs.forEach((input,i) => input.setAttribute("aria-invalid",String(invalid[i])));
    u.weekError.textContent = errors.length > 1 ? errors.map(error => "• "+error).join("\n") : errors[0] || "";
    const valid = !errors.length;
    const {days,levels} = this.changes();
    const dirty = levels || Object.keys(days).length;
    this.setSaveReason(!valid ? u.weekError.textContent : dirty ? "" : this.t("No changes to save."));
    u.weekDirty.hidden = !dirty;
    u.weekStatus.textContent = "";
    u.weekHint.textContent = valid && levels && temperatureChanged ?
      this.t("All periods using this temperature will change.") : "";
  }

  previewChanges() {
    const u = this.ui, base = this.programs[this.season];
    const {days,levels} = this.changes(true);
    const change = {days:{},setpoints:{}};
    for (const [day,to] of Object.entries(days)) {
      change.days[day] = {from:base.days[weekDays.indexOf(day)],to};
    }
    this.draft.setpoints.forEach((to,i) => {
      const from = base.setpoints[i];
      if (from !== to) change.setpoints["T"+(i+1)] = {from,to};
    });
    u.reviewZone.textContent = u.weekZone.textContent+" · "+this.t(this.season === "heat" ? "Heat" : "Cool");
    u.reviewBody.replaceChildren();
    if (levels) addWeekElement(u.reviewBody,"p",this.t("Temperature changes apply to all periods using these levels this season."));
    const unchanged = !levels && !Object.keys(days).length;
    if (unchanged) addWeekElement(u.reviewBody,"p",this.t("No changes to save."));
    this.copy.renderChanges(u.reviewBody,change);
    u.reviewSave.disabled = unchanged;
    u.weekReview.showModal();
    u.reviewBody.scrollTop = 0;
  }

  async save() {
    const u = this.ui, season = this.season, request = this.request;
    if (this.saving || u.weekSave.disabled || u.weekBody.inert) return;
    const {days,levels} = this.changes(true);
    const expected = this.programs[season];
    const entity_id = this.entity;
    const write = (service,data) => this.card._hass.callService("vimar_byme_plus",service,{entity_id,season,...data});
    this.saving = true;
    u.weekBody.inert = u.weekCancel.disabled = true;
    this.setSaveReason(this.t("Saving…"));
    u.weekStatus.textContent = u.weekSaveTip.textContent;
    let written = false;
    try {
      const current = await this.read("get_weekly_schedule");
      if (!same(current,this.programs) || request !== this.request || !u.week.open) {
        this.block("Schedule changed elsewhere. Reload to discard your edits.");
        return;
      }
      if (Object.keys(days).length) {
        await write("set_weekly_schedule",{days,expected});
        written = true;
      }
      if (levels) {
        const settings = await this.read("get_climate_settings");
        if (!same(settings.values[season+"_setpoints"],expected.setpoints) ||
            request !== this.request || !u.week.open) {
          this.block(written ? "Periods saved. Temperatures changed elsewhere. Reload." :
            "Schedule changed elsewhere. Reload to discard your edits.");
          return;
        }
        const [t1,t2,t3] = this.draft.setpoints;
        await write("set_program_setpoints",{t1,t2,t3,expected:settings.values});
      }
      if (request === this.request && u.week.open) await this.load("Saved");
    } catch {
      if (request === this.request) this.block(written ?
        "Periods saved. Temperatures not confirmed. Reload." : "Save not confirmed. Reload to check the schedule.");
    } finally {
      this.saving = false;
      u.weekCancel.disabled = false;
    }
  }

  draw(season) {
    this.season = season;
    const u = this.ui, editing = !!this.draft;
    const attrs = this.card.zone.attributes;
    this.canEditDays = attrs.vimar_schedule_writable?.includes(season);
    const canEditLevels = attrs.vimar_levels_writable?.includes(season);
    this.data = this.draft || this.programs[season];
    u.weekHeat.disabled = u.weekCool.disabled = editing;
    u.weekEdit.hidden = editing || !(this.canEditDays || canEditLevels);
    u.weekCopy.hidden = editing || !this.copy.available();
    u.weekEdit.disabled = false;
    u.weekFooter.hidden = !editing;
    u.weekCancel.textContent = this.t("Cancel");
    u.weekClose.hidden = editing;
    u.week.style.setProperty("--week-color",season === "heat" ? "#d67034" : "#477bd5");
    u.weekHeat.setAttribute("aria-pressed",season === "heat");
    u.weekCool.setAttribute("aria-pressed",season === "cool");
    u.weekKey.replaceChildren();
    this.data.setpoints.forEach((v,i) => {
      if (i && editing && canEditLevels) addWeekElement(u.weekKey,"span","<").setAttribute("aria-hidden","true");
      const label = addWeekElement(u.weekKey,"label");
      label.style.borderColor = weekColors[i];
      const title = addWeekElement(label,"b");
      const icon = addWeekElement(title,"ha-icon");
      const heating = season === "heat";
      icon.setAttribute("icon",heating ? "mdi:fire" : "mdi:snowflake");
      icon.setAttribute("aria-hidden","true");
      icon.style.setProperty("--mdc-icon-size",[14,18,22][heating ? i : 2-i]+"px");
      title.append("T"+(i+1));
      if (editing && this.canEditDays) this.levelSource(title,i);
      if (editing && canEditLevels) {
        const input = addWeekElement(label,"input");
        Object.assign(input,{type:"number",min:"4",max:"40",step:"0.1",required:true,value:v.toFixed(1)});
        input.setAttribute("aria-describedby","weekError");
        input.oninput = () => {
          this.draft.setpoints[i] = input.valueAsNumber;
          this.timeline();
          this.validate(true);
        };
      } else {
        addWeekElement(label,"span",this.card.degrees.format(v));
      }
      addWeekElement(label,"span","°C").className = "unit";
    });
    this.timeline();
    if (editing) this.validate();
  }

  temp(level) {
    const v = this.data.setpoints[level];
    return Number.isFinite(v) ? this.card.degrees.format(v)+" °C" : "—";
  }

  updateNow() {
    clearTimeout(this.nowTimer);
    const {week,weekChart} = this.ui;
    const marker = weekChart.querySelector("#weekNow");
    if (!week.open || !marker || this.draft) return;
    const {minutes,text} = scheduleTime(this.card._hass.config.time_zone);
    const fraction = minutes / 1440;
    marker.style.setProperty("--now",fraction*100+"%");
    marker.firstChild.textContent = text;
    const {width,left,top} = marker.getBoundingClientRect();
    // Break the line only where it would run through a temperature label.
    const x = left + width*fraction;
    const gaps = [];
    for (const label of weekChart.querySelectorAll(".track b")) {
      const rect = label.getBoundingClientRect();
      if (!rect.width || x < rect.left-3 || x > rect.right+3) continue;
      gaps.push("black "+(rect.top-top-26)+"px,transparent "+(rect.top-top-24)+"px "+
        (rect.bottom-top-20)+"px,black "+(rect.bottom-top-18)+"px");
    }
    marker.style.setProperty("--line-mask",gaps.length ? "linear-gradient("+gaps.join(",")+")" : "none");
    const center = Math.max(23,Math.min(width-23,width*fraction));
    weekChart.querySelectorAll("#weekScale span").forEach((tick,h) => {
      tick.hidden = Math.abs(width*h/24-center) < 34;
    });
    this.nowTimer = setTimeout(() => this.updateNow(),60000 - Date.now()%60000);
  }

  timeline() {
    this.cancelLevelDrag?.();
    const u = this.ui, add = addWeekElement;
    clearTimeout(this.nowTimer);
    this.scaleResize ??= new ResizeObserver(() => this.updateNow());
    this.scaleResize.disconnect();
    const locale = this.card.numberLocale;
    const dayName = (day,weekday) => new Date(2024,0,1+day).toLocaleDateString(locale,{weekday});
    u.weekChart.replaceChildren();
    const scale = add(u.weekChart,"div");
    scale.id = "weekScale";
    for (let h=0;h<=24;h++) {
      const tick = add(scale,"span",String(h).padStart(2,"0"));
      tick.style.left = h*100/24+"%";
      tick.className = h%6===0 ? "major" : h%3===0 ? "third" : "hour";
    }
    this.data.days.forEach((periods,i) => {
      const row = add(u.weekChart,"button");
      add(row,"strong",dayName(i,"short"));
      const track = add(row,"span");
      track.className = "track";
      const names = [dayName(i,"long")];
      periods.forEach(({start,level},j) => {
        const end = periods[j+1]?.start || "24:00";
        const block = add(track,"span");
        block.style.width = (timeSlot(end)-timeSlot(start))*100/72+"%";
        block.style.backgroundColor = weekColors[level];
        block.title = start+"–"+end+" · T"+(level+1)+" · "+this.temp(level);
        names.push(block.title);
        if (this.draft && this.canEditDays) {
          block.dataset.day = i;
          block.dataset.period = j;
          this.levelSource(block,level);
        }
        add(block,"b",this.temp(level));
      });
      if (this.draft && this.canEditDays && i===this.day) {
        for (let j=1;j<periods.length;j++) this.boundary(track,periods,j);
      }
      row.setAttribute("aria-label",names.join(", "));
      row.setAttribute("aria-pressed",i===this.day);
      row.onclick = () => {
        const moved = this.day !== i;
        this.day = i;
        if (moved && this.draft && this.canEditDays) {
          this.timeline();
          u.weekChart.querySelectorAll("button")[i].focus({preventScroll:true});
          return;
        }
        for (const button of u.weekChart.querySelectorAll("button")) button.setAttribute("aria-pressed",button===row);
        this.details(dayName(i,"long"));
      };
      if (i===this.day) this.details(dayName(i,"long"));
    });
    if (!this.draft) {
      const marker = add(u.weekChart,"div");
      marker.id = "weekNow";
      add(marker,"time");
      this.scaleResize.observe(marker);
      this.updateNow();
    }
  }

  levelSource(source,level) {
    const {week,weekBody,levelGhost:ghost} = this.ui;
    const period = source.hasAttribute("data-period");
    const hint = this.t(period ? "Drag to copy the level to another period" : "Drag onto a period to assign this level");
    source.title = period ? source.title+" · "+hint : hint;
    source.classList.add("levelSource");
    source.oncontextmenu = event => { if (this.cancelLevelDrag) event.preventDefault(); };
    source.onpointerdown = start => {
      if (!start.isPrimary || start.button !== 0 || this.cancelLevelDrag || weekBody.inert) return;
      const touch = start.pointerType === "touch";
      const id = start.pointerId, controller = new AbortController();
      const options = {signal:controller.signal};
      let x = start.clientX, y = start.clientY, target, timer, frame;
      const locate = () => {
        const hit = this.card.shadowRoot.elementFromPoint(x,y);
        const next = hit?.closest("[data-period]");
        if (next === target) return;
        target?.classList.remove("dropLevel");
        target = next;
        target?.classList.add("dropLevel");
      };
      const position = () => {
        const box = week.getBoundingClientRect(), half = ghost.offsetWidth/2+4;
        ghost.style.left = Math.max(half,Math.min(box.width-half,x-box.left))+"px";
        ghost.style.top = Math.max(ghost.offsetHeight+4,y-box.top-(touch ? 40 : 14))+"px";
        locate();
        if (!frame) frame = requestAnimationFrame(scroll);
      };
      const scroll = () => {
        frame = null;
        const box = weekBody.getBoundingClientRect();
        const delta = y < box.top+32 ? -6 : y > box.bottom-32 ? 6 : 0;
        if (!delta || x < box.left || x > box.right || y < box.top || y > box.bottom) return;
        const previous = weekBody.scrollTop;
        weekBody.scrollTop += delta;
        if (weekBody.scrollTop === previous) return;
        locate();
        frame = requestAnimationFrame(scroll);
      };
      const begin = () => {
        ghost.textContent = "T"+(level+1)+" · "+this.temp(level);
        ghost.style.background = weekColors[level];
        weekBody.classList.add("copyingLevel");
        weekBody.style.setProperty("--drop-color",weekColors[level]);
        ghost.hidden = false;
        source.classList.add("draggingLevel");
        position();
      };
      const cancel = this.cancelLevelDrag = () => {
        clearTimeout(timer);
        cancelAnimationFrame(frame);
        controller.abort();
        target?.classList.remove("dropLevel");
        source.classList.remove("draggingLevel");
        weekBody.classList.remove("copyingLevel");
        weekBody.style.removeProperty("--drop-color");
        ghost.hidden = true;
        this.cancelLevelDrag = null;
      };
      source.setPointerCapture(id);
      if (touch && period) timer = setTimeout(begin,320);
      source.addEventListener("pointermove",move => {
        if (move.pointerId !== id) return;
        x = move.clientX;
        y = move.clientY;
        if (!ghost.hidden) position();
        else if (Math.hypot(x-start.clientX,y-start.clientY) >= 6) {
          if (touch && period) cancel();
          else begin();
        }
      },options);
      source.addEventListener("pointerup",end => {
        if (end.pointerId !== id) return;
        if (ghost.hidden) return cancel();
        x = end.clientX;
        y = end.clientY;
        locate();
        cancel();
        // A drop must not focus the numeric input or trigger the source day's click.
        const suppress = e => { e.preventDefault(); e.stopPropagation(); };
        week.addEventListener("click",suppress,{once:true,capture:true});
        setTimeout(() => week.removeEventListener("click",suppress,true),0);
        if (!target || weekBody.inert || !this.draft) return;
        const {day,period:index} = target.dataset;
        const destination = this.draft.days[day][index];
        if (destination.level === level) return;
        destination.level = level;
        this.day = Number(day);
        this.timeline();
        this.validate();
      },options);
      const interrupt = event => { if (event.pointerId === id) cancel(); };
      source.addEventListener("lostpointercapture",interrupt,options);
      source.addEventListener("pointercancel",interrupt,options);
      window.addEventListener("blur",cancel,options);
    };
  }

  boundary(track,periods,j) {
    const grip = addWeekElement(track,"i");
    grip.className = "grip";
    grip.title = this.t("Move boundary")+" · "+periods[j].start;
    grip.style.left = timeSlot(periods[j].start)*100/72+"%";
    grip.onpointerdown = event => {
      if (event.button !== 0 || !event.isPrimary) return;
      event.preventDefault();
      grip.setPointerCapture(event.pointerId);
      const bounds = track.getBoundingClientRect();
      const left = timeSlot(periods[j-1].start);
      const right = timeSlot(periods[j+1]?.start || "24:00");
      let slot = timeSlot(periods[j].start);
      grip.onpointermove = move => {
        if (move.pointerId !== event.pointerId) return;
        const pos = Math.round((move.clientX-bounds.left)*72/bounds.width);
        slot = Math.min(right-1,Math.max(left+1,pos));
        track.children[j-1].style.width = (slot-left)*100/72+"%";
        track.children[j].style.width = (right-slot)*100/72+"%";
        grip.style.left = slot*100/72+"%";
        if (!this.ui.weekBody.inert) this.ui.weekStatus.textContent = this.t("Start")+" "+slotTime(slot);
      };
      grip.onpointerup = grip.onpointercancel = end => {
        if (end.pointerId !== event.pointerId || this.ui.weekBody.inert) return;
        if (end.type === "pointerup") periods[j].start = slotTime(slot);
        this.timeline();
        this.validate();
      };
    };
  }

  copyDay(name) {
    const u = this.ui, add = addWeekElement, days = this.draft.days;
    const source = days[this.day], inputs = [];
    const bars = (parent,periods) => {
      const strip = add(parent,"span");
      strip.className = "bars";
      periods.forEach(({start,level},i) => {
        const end = periods[i+1]?.start || "24:00";
        const segment = add(strip,"span");
        segment.style.flex = timeSlot(end)-timeSlot(start);
        segment.style.background = weekColors[level];
        segment.title = start+"–"+end+" · T"+(level+1);
      });
    };
    u.daySource.replaceChildren();
    add(u.daySource,"b",name+" · "+this.t(this.season === "heat" ? "Heat" : "Cool"));
    bars(u.daySource,source);
    u.dayTargets.replaceChildren();
    days.forEach((periods,i) => {
      if (i === this.day) return;
      const label = add(u.dayTargets,"label");
      const input = add(label,"input");
      input.type = "checkbox";
      input.disabled = periods.length === source.length && periods.every(({start,level},j) =>
        start === source[j].start && level === source[j].level);
      if (input.disabled) label.title = this.t("Already identical");
      else inputs.push({input,i});
      add(label,"span",new Date(2024,0,1+i).toLocaleDateString(this.card.numberLocale,{weekday:"long"}));
      bars(label,periods);
    });
    const selected = () => inputs.filter(({input}) => input.checked);
    const update = () => {
      const count = selected().length;
      u.dayApply.disabled = !count;
      u.dayApply.textContent = this.t("Copy")+" ("+count+")";
      u.dayAll.disabled = !inputs.length;
      u.dayAll.textContent = this.t(!inputs.length ? "Already identical" :
        count === inputs.length ? "Clear selection" : "Select all");
    };
    u.dayTargets.onchange = update;
    u.dayAll.onclick = () => {
      const all = selected().length === inputs.length;
      for (const {input} of inputs) input.checked = !all;
      update();
    };
    u.dayCancel.onclick = () => u.dayCopy.close();
    u.dayApply.onclick = () => {
      for (const {i} of selected()) days[i] = structuredClone(source);
      u.dayCopy.close();
      this.timeline();
      this.validate();
      u.weekChart.querySelectorAll("button")[this.day].focus({preventScroll:true});
    };
    update();
    u.dayCopy.showModal();
  }

  details(name) {
    const box = this.ui.weekDetails, periods = this.data.days[this.day], add = addWeekElement;
    box.replaceChildren();
    const edit = this.draft && this.canEditDays;
    if (edit) {
      const heading = add(box,"header");
      heading.className = "row dayHeading";
      add(heading,"b",name);
      const copy = add(heading,"button");
      copy.className = "copyDay";
      add(copy,"ha-icon").setAttribute("icon","mdi:content-copy");
      copy.append(this.t("Copy day"));
      copy.onclick = () => this.copyDay(name);
    } else add(box,"b",name);
    const changed = () => {this.timeline(); this.validate();};
    periods.forEach(({start,level},i) => {
      const end = periods[i+1]?.start || "24:00";
      const line = add(box,"div");
      line.style.borderColor = weekColors[level];
      if (!edit) {
        line.textContent = start+"–"+end+" · T"+(level+1)+" · "+this.temp(level);
        return;
      }
      const select = (title,options,value,apply) => {
        const field = add(line,"select");
        field.setAttribute("aria-label",this.t(title)+" "+(i+1));
        for (const [key,label] of options) add(field,"option",label).value = key;
        field.value = value;
        field.onchange = () => {apply(field.value); changed();};
        return field;
      };
      if (i) {
        const options = [];
        for (let j=timeSlot(periods[i-1].start)+1;j<timeSlot(end);j++) options.push([slotTime(j),slotTime(j)]);
        select("Start",options,start,time => periods[i].start=time);
      } else add(line,"b",start);
      add(line,"span","– "+end);
      const levels = select("Level",weekColors.map((_,n)=>[n,"T"+(n+1)+" · "+this.temp(n)]),level,v=>periods[i].level=Number(v));
      levels.className = "level";
      levels.style.setProperty("--level-color",weekColors[level]);
      for (const option of levels.options) option.style.setProperty("--level-color",weekColors[option.value]);
      const control = (icon,title,hint,disabled,fn) => {
        const button = add(line,"button");
        add(button,"ha-icon").setAttribute("icon","mdi:"+icon);
        button.title = hint;
        button.setAttribute("aria-label",this.t(title)+" "+start+" – "+hint);
        button.disabled = disabled;
        button.onclick = () => {fn(); changed();};
      };
      const mid = Math.floor((timeSlot(start)+timeSlot(end))/2);
      const short = mid === timeSlot(start);
      control("content-cut","Split period",
        short ? this.t("Minimum period: 20 min") : this.t("Split period at")+" "+slotTime(mid),
        short,()=>periods.splice(i+1,0,{start:slotTime(mid),level}));
      control("delete-outline","Remove period",
        this.t(periods.length === 1 ? "Keep at least one period per day" :
          i ? "Remove and extend the previous period" : "Start the next period at midnight"),
        periods.length === 1,() => {
          periods.splice(i,1);
          if (i === 0) periods[0].start = "00:00";
        });
    });
  }
}

class ScheduleCopy {
  constructor(week) {
    this.week = week;
    this.card = week.card;
    const u = this.ui = week.ui;
    this.request = 0;
    this.modes = {heat:u.copyHeat, cool:u.copyCool, both:u.copyBoth};
    u.weekCopy.onclick = () => this.open();
    for (const button of [u.copyTo,u.copyFrom]) {
      button.onclick = () => {
        const importing = button === u.copyFrom;
        if (this.importing === importing) return;
        this.importing = importing;
        this.inputs = [];
        this.targets();
      };
    }
    u.copyClose.onclick = () => this.close();
    u.copyPanel.oncancel = event => {
      event.preventDefault();
      if (!this.busy) this.close();
    };
    u.copyBack.onclick = () => this.preview ? this.form() : this.close();
    u.copyNext.onclick = () => this.submit();
    for (const [season, button] of Object.entries(this.modes)) {
      button.onclick = () => { this.season = season; this.targets(); };
    }
    u.copyLevels.onchange = u.copyExtra.onchange = () => this.targets();
    u.copyTargets.onchange = () => this.validate();
    u.copyAllTargets.onclick = () => {
      const all = this.inputs.every(input => input.checked);
      for (const input of this.inputs) input.checked = !all;
      this.validate();
    };
    u.copyAllDays.onclick = () => {
      this.days = new Set(this.days.size === 7 ? [] : weekDays);
      this.validate();
    };
  }

  t(key) { return this.week.t(key); }

  available() {
    const hass = this.card._hass;
    return hass.user?.is_admin && !!hass.services?.vimar_byme_plus?.copy_weekly_schedule;
  }

  close() {
    this.request++;
    if (this.ui.copyPanel.open) this.ui.copyPanel.close();
  }

  dayName(day, weekday = "short") {
    return new Date(2024,0,1+weekDays.indexOf(day)).toLocaleDateString(this.card.numberLocale,{weekday});
  }

  open() {
    const u = this.ui;
    if (!this.available() || this.week.draft || u.weekCopy.hidden) return;
    this.local = this.week.entity;
    this.importing = false;
    this.season = this.week.season;
    this.days = new Set(weekDays);
    this.inputs = [];
    u.copyExtraRow.hidden = !this.card._hass.services.vimar_byme_plus.copy_weekly_schedule.fields?.copy_auxiliary;
    u.copyLevels.checked = u.copyExtra.checked = false;
    u.copyDays.replaceChildren();
    for (const day of weekDays) {
      const button = addWeekElement(u.copyDays,"button",this.dayName(day));
      button.setAttribute("aria-label",this.dayName(day,"long"));
      button.onclick = () => {
        if (this.days.has(day)) this.days.delete(day);
        else this.days.add(day);
        this.validate();
      };
    }
    const {heat,cool} = this.week.programs;
    u.copyHeat.hidden = !heat;
    u.copyCool.hidden = !cool;
    u.copyBoth.hidden = !heat || !cool;
    this.form();
    u.copyPanel.showModal();
  }

  form(message = "") {
    const u = this.ui;
    this.preview = null;
    this.busy = false;
    u.copyResults.hidden = true;
    u.copyForm.hidden = u.copyForm.inert = u.copyNext.hidden = false;
    u.copyBack.disabled = u.copyClose.disabled = false;
    u.copyBack.textContent = this.t("Cancel");
    u.copyNext.textContent = this.t("Preview");
    u.copyStatus.textContent = this.t(message);
    u.copyStatus.className = message ? "error" : "";
    u.copyBody.scrollTop = 0;
    this.targets();
  }

  selected() {
    return this.inputs.filter(input => input.checked).map(input => input.value);
  }

  targets() {
    const u = this.ui, hass = this.card._hass;
    const keep = this.selected(), seasons = this.season === "both" ? ["heat","cool"] : [this.season];
    const entry = hass.entities?.[this.local]?.config_entry_id;
    const writable = attrs => seasons.every(s => attrs.vimar_schedule_writable?.includes(s) &&
      (!u.copyLevels.checked || attrs.vimar_levels_writable?.includes(s)));
    u.copyTo.setAttribute("aria-pressed",!this.importing);
    u.copyFrom.setAttribute("aria-pressed",this.importing);
    u.copySource.textContent = this.t(this.importing ? "To" : "From") + " · " + u.weekZone.textContent;
    u.copyListTitle.textContent = this.t(this.importing ? "Source thermostat" : "Destinations");
    const name = zone => zone.attributes.friendly_name || zone.entity_id;
    const zones = Object.values(hass.states).filter(zone => {
      const id = zone.entity_id, a = zone.attributes;
      if (id === this.local || !id.startsWith("climate.") || !live(zone) || !a.vimar_weekly_schedule) return false;
      const other = hass.entities?.[id]?.config_entry_id;
      if (entry && other && entry !== other) return false;
      if (!this.importing) return writable(a);
      // The source only needs read access. The service verifies the actual programs.
      return writable(this.card.zone.attributes) && seasons.every(s =>
        a.vimar_schedule_writable?.includes(s) || a.hvac_modes?.includes(s));
    }).sort((a,b) => name(a).localeCompare(name(b)));
    for (const [mode, button] of Object.entries(this.modes)) button.setAttribute("aria-pressed",mode === this.season);
    u.copyPanel.style.setProperty("--copy-color",this.season === "heat" ? "#c66129" :
      this.season === "cool" ? "#3971c7" : "var(--primary-color,#147aa1)");
    u.copyHint.textContent = this.t(u.copyLevels.checked || u.copyExtra.checked ?
      "Temperatures will change for the entire season, including unselected days." :
      "Each thermostat keeps its own temperatures.");
    u.copyTargets.replaceChildren();
    this.names = new Map([[this.local,u.weekZone.textContent]]);
    this.inputs = zones.map(zone => {
      const label = addWeekElement(u.copyTargets,"label"), input = addWeekElement(label,"input");
      const id = zone.entity_id;
      Object.assign(input,{type:this.importing ? "radio" : "checkbox", name:"copyZone",
        value:id, checked:keep.includes(id)});
      const text = zones.some(other => other !== zone && name(other) === name(zone)) ?
        name(zone) + " · " + id : name(zone);
      this.names.set(id,text);
      label.append(text);
      return input;
    });
    u.copyAllTargets.hidden = this.importing || !zones.length;
    if (!zones.length) addWeekElement(u.copyTargets,"p",this.t("No compatible thermostats available."));
    this.validate();
  }

  validate() {
    const u = this.ui, count = this.selected().length;
    weekDays.forEach((day,i) => u.copyDays.children[i].setAttribute("aria-pressed",this.days.has(day)));
    u.copyAllDays.textContent = this.t(this.days.size === 7 ? "Clear selection" : "Select all");
    u.copyAllTargets.textContent = this.t(count === this.inputs.length ? "Clear selection" : "Select all");
    u.copyNext.disabled = !count || !this.days.size;
  }

  revisions() {
    return [this.local,...this.selected()].map(id => {
      const zone = this.card._hass.states[id];
      if (!live(zone)) return null;
      return this.ui.copyExtra.checked ?
        [zone.attributes.vimar_schedule_revision,zone.attributes.vimar_settings_revision] :
        zone.attributes.vimar_schedule_revision;
    });
  }

  update() {
    if (!this.ui.copyPanel.open) return;
    if (!this.available()) return this.close();
    if (!this.busy && this.preview && !same(this.snapshot,this.revisions())) {
      this.form("Schedules changed. Preview again.");
    }
  }

  async submit() {
    const u = this.ui;
    if (this.busy || u.copyNext.disabled || !this.available()) return;
    const request = ++this.request;
    const selected = this.selected(), applying = !!this.preview;
    if (!selected.length || (this.importing && selected.length !== 1)) return;
    const ids = this.importing ? [this.local] : selected;
    const data = {source_entity_id:this.importing ? selected[0] : this.local,
      season:this.season, copy_setpoints:u.copyLevels.checked,
      days:weekDays.filter(day => this.days.has(day))};
    if (u.copyExtra.checked) data.copy_auxiliary = true;
    const call = async (targets, preview) => {
      const result = await this.card._hass.callWS({
        type:"call_service",domain:"vimar_byme_plus",service:"copy_weekly_schedule",
        target:{entity_id:targets},service_data:{...data,preview},return_response:true
      });
      return result.response;
    };
    this.busy = u.copyForm.inert = u.copyBack.disabled = u.copyNext.disabled = u.copyClose.disabled = true;
    u.copyStatus.className = "";
    u.copyStatus.textContent = this.t("Checking schedules…");
    if (!applying) this.snapshot = this.revisions();
    let writing = false;
    try {
      // Recheck the plan because the copy service reads live schedules on each call.
      const plan = await call(ids,true);
      if (request !== this.request) return;
      if (!same(this.snapshot,this.revisions()) || (applying && ids.some(id => !same(plan[id],this.preview[id])))) {
        return this.form("Schedules changed. Preview again.");
      }
      const pending = ids.filter(id => plan[id]?.status === "preview");
      const failed = ids.some(id => !["preview","unchanged"].includes(plan[id]?.status));
      if (!applying) {
        this.preview = plan;
        this.results(ids,plan);
        u.copyNext.textContent = this.t("Copy") + " (" + pending.length + ")";
        u.copyNext.disabled = failed || !pending.length;
        u.copyBack.textContent = this.t("Back");
        u.copyStatus.className = failed ? "error" : "";
        u.copyStatus.textContent = this.t(failed ? "Check the selected destinations." :
          pending.length ? "Only the changes shown will be applied." : "No changes needed.");
        return;
      }
      if (failed || !pending.length) return this.form("Check the selected destinations.");
      u.copyStatus.textContent = this.t("Copying…");
      writing = true;
      const response = await call(pending,false);
      if (request !== this.request) return;
      this.results(ids,{...plan,...response},true);
      this.preview = null;
      u.copyNext.hidden = true;
      u.copyBack.textContent = this.t("Done");
      u.copyStatus.textContent = "";
    } catch {
      if (request === this.request) this.form(writing ?
        "Copy not confirmed. Check the destinations before retrying." :
        "Unable to preview. Check access and availability.");
    } finally {
      if (request === this.request) this.busy = u.copyClose.disabled = u.copyBack.disabled = false;
    }
  }

  renderChanges(section,change) {
    const add = addWeekElement;
    for (const [level, diff] of Object.entries({...change.setpoints,...change.auxiliary})) {
      const row = add(section,"div");
      row.className = "diff";
      const label = this.t(level[0].toUpperCase()+level.slice(1));
      add(row,"b",label).style.borderColor = weekColors[Number(level[1])-1] || "var(--copy-color)";
      const temp = n => this.card.degrees.format(n) + " °C";
      add(row,"span",temp(diff.from) + " → " + temp(diff.to));
    }
    for (const [day, diff] of Object.entries(change.days || {})) {
      const group = add(section,"div");
      group.className = "day";
      add(group,"b",this.dayName(day,"long"));
      for (const periods of [diff.from,diff.to]) {
        const row = add(group,"div");
        row.className = "periods";
        add(row,"small",this.t(periods === diff.to ? "After" : "Before"));
        for (const {start,level} of periods) {
          const chip = add(row,"span",start + " · T" + (level+1));
          if (periods === diff.to) chip.style.background = weekColors[level];
          else chip.style.borderLeft = "4px solid " + weekColors[level];
        }
      }
    }
  }

  results(ids, response, done = false) {
    const u = this.ui, add = addWeekElement, box = u.copyResults;
    u.copyForm.hidden = true;
    box.hidden = false;
    box.replaceChildren();
    if (this.importing) {
      add(box,"h3",this.t("From") + " · " + this.names.get(this.selected()[0]));
    }
    const mode = this.modes[this.season].textContent;
    const days = weekDays.filter(d => this.days.has(d)).map(d => this.dayName(d)).join(", ");
    add(box,"div",mode + " · " + days).id = "copySummary";
    if ((u.copyLevels.checked || u.copyExtra.checked) && !done) add(box,"p",u.copyHint.textContent);
    for (const id of ids) {
      const section = add(box,"section"), item = response[id];
      add(section,"h3",this.names.get(id));
      if (item?.status !== "preview" || done) {
        const label = {copied:"Copied",unchanged:"Already identical",partial:"Partially copied. Check this thermostat."};
        const message = add(section,"div",this.t(label[item?.status] || (done ? "Copy failed" : "Unavailable")));
        if (!["copied","unchanged"].includes(item?.status)) message.className = "error";
        continue;
      }
      for (const [season, change] of Object.entries(item.changes)) {
        add(section,"strong",this.t(season === "heat" ? "Heat" : "Cool"));
        this.renderChanges(section,change);
      }
    }
    u.copyBody.scrollTop = 0;
  }
}

class ThermostatSettings {
  constructor(card) {
    this.card = card;
    this.request = 0;
    const u = this.ui = card.ui;
    u.zoneCancel.onclick = u.zoneClose.onclick = () => this.dispose();
    u.zonePanel.oncancel = event => { if (this.saving) event.preventDefault(); };
    u.zonePanel.onclose = () => { if (!u.zonePanel.open && this.unlock) this.dispose(); };
    u.zoneReload.onclick = () => this.load();
    u.zoneSave.onclick = () => this.save();
    u.zoneFields.oninput = () => this.validate();
  }

  t(key) { return this.card.translateLabel(key); }

  dispose() {
    this.request++;
    this.unlock?.();
    this.unlock = null;
    this.saving = this.ui.zoneClose.disabled = this.ui.zoneCancel.disabled = false;
    if (this.ui.zonePanel.open) this.ui.zonePanel.close();
  }

  update(zone) {
    const u = this.ui, revision = zone?.attributes.vimar_settings_revision;
    u.configureZone.hidden = revision == null || !this.card._hass.user?.is_admin;
    u.configureZone.disabled = !live(zone);
    if (!u.zonePanel.open) return;
    if (u.configureZone.hidden || !live(zone) || zone.entity_id !== this.entity) {
      this.dispose();
      return;
    }
    if (this.saving || revision === this.revision || !u.zoneReload.hidden) return;
    if (this.dirty) this.block("Settings changed elsewhere. Reload before editing.");
    else this.load();
  }

  open() {
    const u = this.ui;
    if (u.configureZone.hidden || u.configureZone.disabled || u.zonePanel.open) return;
    this.entity = this.card.config.entity;
    u.zoneName.textContent = this.card.zone.attributes.friendly_name || this.entity;
    u.zonePanel.showModal();
    this.unlock = lockBackground(u.zonePanel);
    this.load();
  }

  status(text, error = false) {
    this.ui.zoneStatus.textContent = text;
    this.ui.zoneStatus.toggleAttribute("data-error", error);
  }

  block(message) {
    const u = this.ui;
    u.zoneGroup.disabled = u.zoneFields.inert = u.zoneSave.disabled = true;
    u.zoneReload.hidden = false;
    u.zoneReload.textContent = this.t(this.dirty ? "Discard and reload" : "Retry");
    u.zoneSave.title = this.t(message);
    this.status(this.t(message), true);
  }

  async load(message = "") {
    const u = this.ui, request = ++this.request;
    this.revision = this.card.zone.attributes.vimar_settings_revision;
    this.dirty = false;
    u.zoneDirty.hidden = true;
    u.zoneFields.replaceChildren();
    u.zoneGroup.disabled = u.zoneFields.inert = u.zoneSave.disabled = u.zoneReload.hidden = true;
    this.status(this.t("Loading settings"));
    try {
      const result = await this.card._hass.callWS({
        type:"call_service", domain:"vimar_byme_plus", service:"get_climate_settings",
        target:{entity_id:this.entity}, return_response:true
      });
      if (request !== this.request || !u.zonePanel.open) return;
      this.base = result.response[this.entity];
      this.draw();
      u.zoneFields.inert = false;
      this.validate();
      if (message) this.status(this.t(message));
    } catch {
      if (request === this.request) this.block("Unable to load settings");
    }
  }

  draw() {
    const {values, writable} = this.base, box = this.ui.zoneFields;
    const attrs = this.card.zone.attributes, celsius = this.card._hass.config.unit_system.temperature === "°C";
    this.min = celsius ? attrs.min_temp ?? 4 : 4;
    this.max = celsius ? attrs.max_temp ?? 40 : 40;
    const add = addWeekElement, title = key => this.t(key[0].toUpperCase() + key.slice(1));
    this.controls = new Map();
    const register = (field, key) => {
      field.id = "zone_" + key;
      field.disabled = !writable.includes(key);
      if (field.disabled) field.title = this.t("Read only");
      if (field.type === "checkbox") field.checked = values[key];
      else field.value = values[key];
      this.controls.set(key, field);
    };
    const presets = ["reduction", "economy", "protection"];
    const seasons = ["heat", "cool"].filter(s => presets.some(p => values[s + "_" + p] != null));
    if (seasons.length) {
      add(box,"h3",this.t("Preset temperatures"));
      const grid = add(box,"section");
      grid.style.gridTemplateColumns = "minmax(0,1.35fr) repeat(" + seasons.length + ",minmax(0,1fr))";
      add(grid,"b","°C");
      for (const season of seasons) {
        const heading = add(grid,"strong");
        heading.className = season;
        add(heading,"ha-icon").setAttribute("icon", season === "heat" ? "mdi:fire" : "mdi:snowflake");
        heading.append(title(season));
      }
      for (const preset of presets) {
        if (!seasons.some(s => values[s + "_" + preset] != null)) continue;
        add(grid,"span",title(preset));
        for (const season of seasons) {
          const key = season + "_" + preset;
          if (values[key] == null) { add(grid,"span"); continue; }
          const input = add(grid,"input");
          Object.assign(input,{type:"number",inputMode:"decimal",required:true,min:this.min,max:this.max,step:"0.1"});
          input.setAttribute("aria-label", title(season) + " · " + title(preset) + " °C");
          register(input,key);
        }
      }
    }
    const modes = {on_behaviour:["auto","manual","reduction"], off_behaviour:["off","economy","protection"]};
    if (Object.keys(modes).some(key => values[key] != null)) {
      add(box,"h3",this.t("Power behaviour"));
      const grid = add(box,"section");
      grid.style.gridTemplateColumns = "1fr 2fr";
      for (const [key, choices] of Object.entries(modes)) {
        if (values[key] == null) continue;
        add(grid,"label",key === "on_behaviour" ? "On" : "Off").htmlFor = "zone_" + key;
        const select = add(grid,"select");
        for (const mode of choices) add(select,"option",title(mode)).value = mode;
        register(select,key);
      }
      add(box,"p",this.t("Applies to future commands in both seasons."));
    }
    const display = {ambient_temperature:"Room temperature", actual_setpoint:"Target temperature",
      delta_setpoint:"Setpoint offset"};
    const limits = {heat_limited_setpoint_range:"Heating limit", cool_limited_setpoint_range:"Cooling limit"};
    const switches = {device_ui_lock:"Lock thermostat controls", start_stop_optimization:"Start/stop optimization"};
    this.deviceKeys = ["device_display_mode", ...Object.keys(limits), ...Object.keys(switches)];
    if (!this.deviceKeys.some(key => values[key] != null)) return;
    add(box,"h3",this.t("Device"));
    const device = add(box,"section");
    device.className = "device";
    if (values.device_display_mode != null) {
      const label = add(device,"label",this.t("Standby display"));
      label.className = "display";
      label.htmlFor = "zone_device_display_mode";
      const select = add(device,"select");
      for (const [mode, text] of Object.entries(display)) add(select,"option",this.t(text)).value = mode;
      register(select,"device_display_mode");
    }
    const format = new Intl.NumberFormat(this.card._hass.language || "en");
    for (const [key, text] of Object.entries(limits)) {
      if (values[key] == null) continue;
      const label = add(device,"label"), heat = key.startsWith("heat_");
      label.htmlFor = "zone_" + key;
      label.className = heat ? "heat" : "cool";
      add(label,"ha-icon").setAttribute("icon",heat ? "mdi:fire" : "mdi:snowflake");
      add(label,"span",this.t(text));
      const select = add(device,"select");
      add(select,"option",this.t("No limit")).value = 0;
      for (const n of [0.5, 1, 2, 3, 4, 5]) {
        add(select,"option","±" + format.format(n) + " °C").value = n;
      }
      register(select,key);
    }
    for (const [key, text] of Object.entries(switches)) {
      if (values[key] == null) continue;
      const label = add(device,"label",this.t(text));
      label.className = "toggle";
      const input = add(label,"input");
      input.type = "checkbox";
      input.setAttribute("role","switch");
      register(input,key);
    }
  }

  validate() {
    if (this.ui.zoneFields.inert) return;
    this.changes = {};
    let valid = true, editable = false;
    for (const [key, input] of this.controls) {
      if (input.disabled) continue;
      editable = true;
      const value = input.type === "number" ? input.valueAsNumber :
        input.type === "checkbox" ? input.checked :
        typeof this.base.values[key] === "number" ? Number(input.value) : input.value;
      const changed = value !== this.base.values[key];
      input.toggleAttribute("data-changed", changed);
      if (changed) this.changes[key] = value;
      if (!input.validity.valid) valid = false;
    }
    this.dirty = Object.keys(this.changes).length > 0;
    this.ui.zoneDirty.hidden = !this.dirty;
    this.ui.zoneGroup.disabled = this.dirty;
    this.ui.zoneGroup.title = this.t(this.dirty ? "Finish editing this thermostat first." : "Group settings");
    const reason = !editable ? this.t("Read only") : !valid ?
      this.t("Use 0.1 °C steps within this range") + " " + this.min + "–" + this.max + " °C" :
      !this.dirty ? this.t("No changes to save.") : "";
    this.ui.zoneSave.disabled = !!reason;
    this.ui.zoneSave.title = reason;
    this.status(!editable || !valid ? reason : this.dirty ? this.t("Unsaved changes") : "", !valid);
  }

  async save() {
    const u = this.ui, request = this.request;
    if (u.zoneSave.disabled || u.zoneFields.inert || this.saving) return;
    this.saving = u.zoneFields.inert = u.zoneSave.disabled = u.zoneClose.disabled = u.zoneCancel.disabled = true;
    u.zoneSave.title = this.t("Saving.");
    this.status(u.zoneSave.title);
    let expected = this.base.values, written = false;
    try {
      // Each service compares the complete snapshot, including weekly levels.
      for (const [service, season] of [
        ["set_auxiliary_setpoints","heat"], ["set_auxiliary_setpoints","cool"],
        ["set_climate_behaviour"], ["set_climate_device_settings"]
      ]) {
        const prefix = season ? season + "_" : "";
        const entries = Object.entries(this.changes).filter(([key]) => {
          if (this.deviceKeys.includes(key)) return service === "set_climate_device_settings";
          if (season) return key.startsWith(prefix);
          return service === "set_climate_behaviour" && key.endsWith("_behaviour");
        });
        if (!entries.length) continue;
        const data = Object.fromEntries(entries.map(([key,value]) => [key.slice(prefix.length),value]));
        if (season) data.season = season;
        await this.card._hass.callService("vimar_byme_plus",service,{entity_id:this.entity,expected,...data});
        if (request !== this.request || !u.zonePanel.open) return;
        written = true;
        expected = {...expected,...Object.fromEntries(entries)};
      }
    } catch {
      if (request === this.request) this.block(written ?
        "Some settings were saved. Reload to check the rest." : "Save not confirmed. Reload to verify.");
      return;
    } finally {
      if (request === this.request) this.saving = u.zoneClose.disabled = u.zoneCancel.disabled = false;
    }
    this.load("Saved");
  }
}

// Preview each zone against its own settings. Never use another room's defaults.
class ClimateGroup {
  constructor(card) {
    this.card = card;
    this.request = 0;
    const u = this.ui = card.ui;
    u.mainGroup.onclick = u.zoneGroup.onclick = () => this.open();
    u.groupClose.onclick = () => this.close();
    u.groupPanel.oncancel = event => {
      event.preventDefault();
      if (!this.busy) this.close();
    };
    u.groupBack.onclick = () => this.plan ? this.form() : this.close();
    u.groupAction.onchange = () => this.form(true);
    for (const [season, button] of [["heat",u.groupHeat],["cool",u.groupCool]]) {
      button.onclick = () => {
        if (season === this.season) return;
        this.season = season;
        this.form(true);
      };
    }
    u.groupValues.oninput = u.groupTargets.onchange = () => this.validate();
    u.groupAll.onclick = () => {
      const all = this.targets.every(row => row.input.checked);
      for (const row of this.targets) row.input.checked = !all;
      this.validate();
    };
    u.groupNext.onclick = () => this.submit();
  }

  t(key) { return this.card.translateLabel(key); }
  get hass() { return this.card._hass; }
  get action() { return this.ui.groupAction.value; }
  get switching() { return this.action === "set_season"; }
  get program() { return this.action === "set_program_setpoints"; }
  get selected() { return this.targets.filter(row => row.input.checked); }

  currentSeason(zone) {
    return zone?.state === "off" ? zone.attributes.vimar_season : zone?.state;
  }

  stamp(id) {
    const zone = this.hass.states[id];
    if (!live(zone)) return null;
    return this.switching ? this.currentSeason(zone) : zone.attributes.vimar_settings_revision;
  }

  update() {
    const u = this.ui;
    const services = this.hass.services?.vimar_byme_plus;
    u.mainGroup.disabled = u.configureZone.disabled;
    u.mainGroup.hidden = u.zoneGroup.hidden = u.configureZone.hidden || !services?.get_climate_settings ||
      ![...u.groupAction.options].some(option => services[option.value]);
    if (!u.groupPanel.open) return;
    if ((this.fromSettings && !u.zonePanel.open) || u.mainGroup.hidden || u.mainGroup.disabled ||
        this.entity !== this.card.config.entity) return this.close();
    if (this.busy) return;
    if (this.plan && this.stale()) this.form(false,"Settings changed. Preview again.");
  }

  open() {
    const u = this.ui;
    if (u.mainGroup.hidden || u.mainGroup.disabled || u.groupPanel.open) return;
    this.fromSettings = u.zonePanel.open;
    if (this.fromSettings && u.zoneGroup.disabled) return;
    this.entity = this.card.config.entity;
    this.season = this.card.season === "cool" ? "cool" : "heat";
    for (const option of u.groupAction.options) {
      option.disabled = !this.hass.services.vimar_byme_plus[option.value];
    }
    u.groupAction.value = [...u.groupAction.options].find(option => !option.disabled).value;
    this.form(true);
    u.groupPanel.showModal();
    this.unlock = lockBackground(u.groupPanel);
  }

  close() {
    this.request++;
    this.unlock?.();
    this.unlock = null;
    if (this.ui.groupPanel.open) this.ui.groupPanel.close();
  }

  form(reset = false, message = "") {
    const u = this.ui;
    this.plan = null;
    this.busy = u.groupClose.disabled = u.groupBack.disabled = u.groupForm.inert = false;
    u.groupForm.hidden = u.groupNext.hidden = false;
    u.groupResults.hidden = true;
    u.groupProgress.textContent = "";
    u.groupBack.textContent = this.t("Cancel");
    u.groupNext.textContent = this.t("Preview");
    u.groupBody.scrollTop = 0;
    const heat = this.season === "heat";
    u.groupHeat.setAttribute("aria-pressed",heat);
    u.groupCool.setAttribute("aria-pressed",!heat);
    u.groupPanel.style.setProperty("--copy-color",heat ? "#c66129" : "#3971c7");
    u.groupHint.textContent = this.switching ? this.t("Change the active season without changing power or preset.") :
      this.t("Blank fields keep each thermostat’s current value.") +
      (this.program ? " " + this.t("Applies to all periods using these levels this season.") : "");
    u.groupValues.hidden = this.switching;
    if (reset) {
      u.groupValues.replaceChildren();
      const keys = this.switching ? [] : this.program ? ["t1","t2","t3"] : ["reduction","economy","protection"];
      this.fields = keys.map((key,i) => {
        const title = this.t(key[0].toUpperCase()+key.slice(1));
        const label = addWeekElement(u.groupValues,"label");
        const heading = addWeekElement(label,"span",title + " °C");
        if (this.program) heading.style.borderBottom = "3px solid " + weekColors[i];
        const input = addWeekElement(label,"input");
        Object.assign(input,{type:"number",inputMode:"decimal",min:4,max:40,step:0.1,placeholder:this.t("Keep")});
        return {key,title,input};
      });
    }
    this.drawTargets(reset ? [] : this.selected.map(row => row.id));
    this.validate();
    if (message) this.status(message,true);
  }

  drawTargets(keep) {
    const u = this.ui, hass = this.hass;
    const entry = hass.entities?.[this.entity]?.config_entry_id;
    const name = zone => zone.attributes.friendly_name || zone.entity_id;
    const zones = Object.values(hass.states).filter(zone => {
      const id = zone.entity_id, a = zone.attributes;
      if (!id.startsWith("climate.") || !live(zone) || a.vimar_settings_revision == null) return false;
      const other = hass.entities?.[id]?.config_entry_id;
      if (entry && other && other !== entry) return false;
      const modes = a.hvac_modes || [];
      if (this.switching) return modes.includes("heat") && modes.includes("cool") &&
        ["heat","cool"].includes(this.currentSeason(zone));
      if (this.program) return a.vimar_levels_writable?.includes(this.season);
      return modes.includes(this.season);
    }).sort((a,b) => name(a).localeCompare(name(b)));
    u.groupTargets.replaceChildren();
    this.targets = zones.map(zone => {
      const id = zone.entity_id;
      const title = zones.some(z => z !== zone && name(z) === name(zone)) ? name(zone)+" · "+id : name(zone);
      const label = addWeekElement(u.groupTargets,"label"), input = addWeekElement(label,"input");
      Object.assign(input,{type:"checkbox",value:id,checked:keep.includes(id)});
      label.append(title);
      if (this.switching) addWeekElement(label,"span",this.t(this.currentSeason(zone) === "heat" ? "Heat" : "Cool"));
      return {id,title,input};
    });
    u.groupAll.hidden = !zones.length;
    if (!zones.length) addWeekElement(u.groupTargets,"p",this.t("No compatible thermostats available."));
  }

  status(text, error = false) {
    this.ui.groupStatus.textContent = this.t(text);
    this.ui.groupStatus.className = error ? "error" : "";
  }

  validate() {
    const count = this.selected.length, u = this.ui;
    const invalid = this.fields.some(({input}) => !input.validity.valid);
    u.groupAll.textContent = this.t(count === this.targets.length ? "Clear selection" : "Select all");
    u.groupNext.disabled = !count || invalid || (!this.switching && !this.fields.some(f => f.input.value !== ""));
    this.status(invalid ? "Use 4 to 40 °C in 0.1 °C steps." : "",invalid);
  }

  changes(row, settings) {
    const {id, title} = row, stamp = this.stamp(id);
    const item = {id,title,stamp,data:{season:this.season},diff:[]};
    if (stamp == null) return {...item,error:"Unavailable"};
    if (this.switching) {
      if (stamp !== this.season) item.diff.push(stamp);
      return item;
    }
    if (!settings) return {...item,error:"Unavailable"};
    const {values,writable} = settings, attrs = this.hass.states[id].attributes;
    item.data.expected = values;
    const levels = values[this.season+"_setpoints"]?.slice();
    const celsius = this.hass.config.unit_system.temperature === "°C";
    const min = celsius ? attrs.min_temp ?? 4 : 4, max = celsius ? attrs.max_temp ?? 40 : 40;
    const temp = v => this.card.degrees.format(v)+" °C";
    for (const [index,field] of this.fields.entries()) {
      if (field.input.value === "") continue;
      const key = this.season+"_"+(this.program ? "setpoints" : field.key);
      const before = this.program ? levels?.[index] : values[key], after = field.input.valueAsNumber;
      if (!Number.isFinite(before)) return {...item,error:"Unavailable"};
      if (before === after) continue;
      if (!writable.includes(key)) return {...item,error:"Read only"};
      if (after < min || after > max) return {...item,error:this.t("Use 0.1 °C steps within this range")+" "+min+"–"+max+" °C"};
      if (this.program) levels[index] = after;
      item.data[field.key] = after;
      item.diff.push(field.title+" · "+temp(before)+" → "+temp(after));
    }
    if (this.program && (!levels || levels.length !== 3)) return {...item,error:"Unavailable"};
    if (this.program && !(levels[0] < levels[1] && levels[1] < levels[2])) {
      const i = levels[0] >= levels[1] ? 1 : 2;
      item.error = "T"+i+" "+this.t("must be lower than")+" T"+(i+1)+".";
      item.diff = [levels.map((v,i) => "T"+(i+1)+" "+temp(v)).join(" · ")];
    }
    return item;
  }

  stale() {
    return this.plan.some(item => this.stamp(item.id) !== item.stamp);
  }

  async preview(request) {
    const u = this.ui, rows = this.selected;
    const stamps = rows.map(row => this.stamp(row.id));
    this.status("Loading settings");
    const result = this.switching ? {} : await this.hass.callWS({
      type:"call_service",domain:"vimar_byme_plus",service:"get_climate_settings",
      target:{entity_id:rows.map(row => row.id)},return_response:true
    });
    if (request !== this.request) return;
    if (rows.some((row,i) => this.stamp(row.id) !== stamps[i])) {
      return this.form(false,"Settings changed. Preview again.");
    }
    this.plan = rows.map(row => this.changes(row,result.response?.[row.id]));
    const failed = this.plan.some(item => item.error);
    const count = this.plan.filter(item => item.diff.length && !item.error).length;
    u.groupResults.replaceChildren();
    const previewText = (parent,text) => {
      for (const [i,part] of text.split(/\b(T[123])\b/).entries()) {
        if (i % 2 === 0) parent.append(part);
        else {
          const label = addWeekElement(parent,"b",part);
          label.className = "levelLabel";
          label.style.borderColor = weekColors[Number(part[1])-1];
        }
      }
    };
    const seasonLabel = (parent,season) => {
      const label = addWeekElement(parent,"span");
      label.className = "seasonLabel";
      const icon = addWeekElement(label,"ha-icon");
      icon.setAttribute("icon",season === "heat" ? "mdi:fire" : "mdi:snowflake");
      icon.setAttribute("aria-hidden","true");
      label.append(this.t(season === "heat" ? "Heat" : "Cool"));
    };
    const heading = addWeekElement(u.groupResults,"strong");
    previewText(heading,u.groupAction.selectedOptions[0].textContent + " · ");
    seasonLabel(heading,this.season);
    for (const item of this.plan) {
      const section = addWeekElement(u.groupResults,"section");
      addWeekElement(section,"h3",item.title);
      for (const change of item.diff) {
        const row = addWeekElement(section,"p");
        if (this.switching) {
          seasonLabel(row,change);
          row.append(" → ");
          seasonLabel(row,this.season);
        } else previewText(row,change);
      }
      item.result = addWeekElement(section,"div",item.error ? this.t(item.error) :
        item.diff.length ? "" : this.t("No change"));
      if (item.error) item.result.className = "error";
    }
    u.groupForm.hidden = true;
    u.groupResults.hidden = false;
    u.groupBody.scrollTop = 0;
    u.groupNext.disabled = failed || !count;
    u.groupNext.textContent = this.t("Apply")+" ("+count+")";
    u.groupBack.textContent = this.t("Back");
    this.status(failed ? "Check the highlighted thermostats." :
      count ? "Only the changes shown will be applied." : "No changes needed.",failed);
  }

  async apply(request) {
    if (this.stale()) return this.form(false,"Settings changed. Preview again.");
    const u = this.ui, pending = this.plan.filter(item => item.diff.length);
    this.status("Applying changes…");
    let failed = false;
    for (const [i,item] of pending.entries()) {
      if (request !== this.request) return;
      u.groupProgress.textContent = (i+1)+" / "+pending.length;
      try {
        if (this.stamp(item.id) !== item.stamp) throw new Error();
        await this.hass.callService("vimar_byme_plus",this.action,{entity_id:item.id,...item.data});
        // set_season returns before the gateway reports its new season.
        if (this.switching) {
          for (let n=0; n<40 && this.stamp(item.id)!==this.season; n++) {
            if (request !== this.request) return;
            await new Promise(resolve => setTimeout(resolve,250));
          }
          if (this.stamp(item.id) !== this.season) throw new Error();
        }
        item.result.textContent = this.t("Saved");
      } catch {
        item.result.textContent = this.t("Not confirmed. Check this thermostat.");
        item.result.className = "error";
        failed = true;
      }
    }
    if (request !== this.request) return;
    this.plan = null;
    u.groupNext.hidden = true;
    u.groupProgress.textContent = "";
    u.groupBack.textContent = this.t("Done");
    this.status(failed ? "Check the highlighted thermostats." : "Saved",failed);
  }

  async submit() {
    const u = this.ui;
    if (this.busy || u.groupNext.disabled || !u.groupPanel.open) return;
    const request = ++this.request;
    this.busy = u.groupForm.inert = u.groupBack.disabled = u.groupNext.disabled = u.groupClose.disabled = true;
    try {
      if (this.plan) await this.apply(request);
      else await this.preview(request);
    } catch {
      if (request === this.request) this.form(false,"Unable to preview. Check access and availability.");
    } finally {
      if (request === this.request) this.busy = u.groupBack.disabled = u.groupClose.disabled = false;
    }
  }
}

class VimarClimateCard extends HTMLElement {
  connectedCallback() {
    this.render();
  }

  disconnectedCallback() {
    this.stopClock();
    this.groupSettings?.close();
    this.preferences?.dispose();
    this.weekly?.unlock?.();
    if (this.ui?.week.open) this.ui.week.close();
  }

  static getConfigElement() { return document.createElement(TAG + "-editor"); }
  static getStubConfig(hass) {
    const entity = Object.keys(hass.states).find(id =>
      id.startsWith("climate.") && hass.entities?.[id]?.platform === "vimar_byme_plus");
    return {entity: entity || ""};
  }
  getCardSize() { return 11; }

  constructor() {
    super();
    this.attachShadow({mode:"open"}).append(template.content.cloneNode(true));
    this.applyLabels = staticLabels(this.shadowRoot);
    const ui = this.ui = Object.fromEntries([...this.shadowRoot.querySelectorAll("[id]")].map(el => [el.id, el]));
    this.weekly = new WeeklySchedule(this);
    this.preferences = new ThermostatSettings(this);
    this.groupSettings = new ClimateGroup(this);
    ui.reading.onclick = () => this.openNative("history");
    ui.air.onclick = () => this.openNative("history", this.links.air.entity_id);
    ui.humidity.onclick = () => {
      if (!ui.humidity.disabled) this.openNative("history", this.links.humidity.entity_id);
    };
    ui.close.onclick = () => this.closest("dialog[data-vimar-climate]")?.close();
    ui.title.onclick = ui.native.onclick = () => this.openNative();
    for (const view of ["history", "settings", "related", "details"]) {
      ui[view].onclick = () => this.openNative(view);
    }
    const showMenu = visible => {
      ui.menu.hidden = !visible;
      ui.menuToggle.setAttribute("aria-expanded", String(visible));
    };
    ui.configureZone.onclick = () => this.preferences.open();
    ui.deviceInfo.onclick = () => {
      const device = this._hass.entities?.[this.config.entity]?.device_id;
      if (!device) return;
      showMenu(false);
      this.closest("dialog[data-vimar-climate]")?.close();
      history.pushState(null, "", "/config/devices/device/" + encodeURIComponent(device));
      window.dispatchEvent(new Event("location-changed"));
    };
    ui.addTo.onclick = () => this.openAddTo();
    ui.menuToggle.onclick = () => showMenu(ui.menu.hidden);
    ui.heading.onfocusout = event => {
      if (!ui.heading.contains(event.relatedTarget)) showMenu(false);
    };
    this.shadowRoot.addEventListener("pointerdown", event => {
      if (!ui.heading.contains(event.target)) showMenu(false);
    });
    ui.heading.onkeydown = event => {
      if (event.key === "Escape" && !ui.menu.hidden) {
        event.preventDefault();
        showMenu(false);
        ui.menuToggle.focus();
      }
    };
    ui.power.onclick = () => this.send(this.zone, this.zone.state === "off" ? "turn_on" : "turn_off");
    for (const mode of ["heat", "cool"]) {
      ui[mode].onclick = () => this.send(this.zone, "set_season", {season:mode}, "vimar_byme_plus");
    }
    ui.preset.onchange = () => this.send(this.zone, "set_preset_mode", {preset_mode:ui.preset.value});
    ui.down.onclick = () => this.setTarget(this.target - this.step);
    ui.up.onclick = () => this.setTarget(this.target + this.step);
    ui.face.onkeydown = event => {
      const values = {ArrowDown:this.target-this.step, ArrowLeft:this.target-this.step,
        ArrowUp:this.target+this.step, ArrowRight:this.target+this.step, Home:this.min, End:this.max};
      if (!Object.hasOwn(values,event.key)) return;
      event.preventDefault();
      this.setTarget(values[event.key]);
    };
    ui.face.onpointerdown = event => {
      if (event.isPrimary && event.button === 0) event.preventDefault();
      if (!this.adjustable || !event.isPrimary || event.button !== 0) return;
      const point = this.dialPoint(event);
      if (Math.abs(point.radius - 104) > 24 || Math.abs(point.angle) > 140) return;
      ui.face.setPointerCapture(event.pointerId);
      this.setting = true;
      this.preview(point.angle);
    };
    ui.face.onpointermove = event => {
      if (this.setting && ui.face.hasPointerCapture(event.pointerId)) this.preview(this.dialPoint(event).angle);
    };
    ui.face.onpointerup = event => {
      if (!this.setting || !ui.face.hasPointerCapture(event.pointerId)) return;
      this.setting = false;
      this.setTarget(this.pendingTarget);
    };
    ui.face.onlostpointercapture = ui.face.onpointercancel = () => {
      if (this.setting) { this.setting = false; this.render(); }
    };
    for (const [id, sign] of [["less",-1],["more",1]]) {
      ui[id].onclick = () => this.send(this.links.duration,"set_value", {
        value: Number(this.links.duration.state) + sign * this.links.duration.attributes.step
      });
    }
    for (const mode of ["auto","manual"]) {
      ui[mode].onclick = () => this.send(this.links.fan,"set_preset_mode",{preset_mode:mode});
    }
    ui.speed.oninput = () => {
      this.dragging = true;
      ui.percent.textContent = ui.speed.value + "%";
    };
    ui.speed.onchange = () => {
      this.dragging = false;
      if (!ui.speed.disabled) this.send(this.links.fan,"set_percentage",{percentage:Number(ui.speed.value)});
    };
    ui.speed.onpointercancel = () => {this.dragging = false; this.render();};
  }

  dialPoint(event) {
    const rect = this.ui.face.getBoundingClientRect();
    const scale = 260 / rect.width;
    const x = (event.clientX - rect.left) * scale - 130;
    const y = (event.clientY - rect.top) * scale - 119;
    return {angle:Math.atan2(x, -y) * 180 / Math.PI, radius:Math.hypot(x, y)};
  }

  preview(angle) {
    const ratio = Math.max(0, Math.min(1, (angle + 132) / 264));
    this.pendingTarget = Math.min(this.max, this.min +
      Math.round(ratio * (this.max - this.min) / this.step) * this.step);
    this.drawDial(this.pendingTarget);
  }

  setTarget(value) {
    if (!this.adjustable) return;
    const temperature = +Math.min(this.max, Math.max(this.min, value)).toFixed(2);
    // M2 sends Timed manual before the setpoint when the zone is in Auto.
    if (temperature !== this.target) this.send(this.zone, "set_temperature", {temperature});
    else this.render();
  }

  drawDial(value) {
    const u = this.ui;
    const current = this.zone?.attributes.current_temperature;
    const valid = this.max > this.min && numeric(value);
    u.delta.hidden = !valid || !numeric(current);
    if (!u.delta.hidden) {
      // Subtract in tenths to match the displayed temperatures.
      const delta = (Math.round(current * 10) - Math.round(value * 10)) / 10;
      u.delta.dataset.sign = Math.sign(delta);
      const t = this.translateLabel;
      u.delta.textContent = delta === 0 ? t("At target") :
        this.signedDegrees.format(delta) + "\u00a0" + this._hass.config.unit_system.temperature +
        " " + t(delta > 0 ? "above target" : "below target");
    }
    const angle = n => Math.max(-132, Math.min(132, 264 * (n - this.min) / (this.max - this.min) - 132));
    const point = deg => {
      const rad = deg * Math.PI / 180;
      return [130 + 104 * Math.sin(rad), 119 - 104 * Math.cos(rad)];
    };
    const position = (circle, deg) => {
      const [x,y] = point(deg);
      circle.setAttribute("cx", x);
      circle.setAttribute("cy", y);
    };
    const cool = this.season === "cool";
    const start = cool ? 132 : -132;
    const end = valid ? angle(value) : start;
    u.fill.setAttribute("d", valid && end !== start ?
      "M " + point(start).join(" ") + " A 104 104 0 " + Number(Math.abs(end-start)>180) +
      " " + Number(!cool) + " " + point(end).join(" ") : "");
    u.knob.style.display = valid ? "" : "none";
    u.ambient.style.display = valid && numeric(current) ? "" : "none";
    if (valid) {
      position(u.knob, end);
      if (numeric(current)) position(u.ambient, angle(current));
      u.face.setAttribute("aria-valuenow", Number(value).toFixed(1));
    } else u.face.removeAttribute("aria-valuenow");
    u.target.textContent = valid ? this.degrees.format(value) + this._hass.config.unit_system.temperature :
      this.zone?.state === "off" ? "Off" : "—";
    u.face.setAttribute("aria-valuetext", u.target.textContent);
  }

  async openAddTo() {
    // Let HA own the destination picker and permissions. If its markup changes,
    // leave the native panel open so the entry is still reachable.
    const host = document.querySelector("home-assistant");
    const id = this.config.entity;
    this.openNative();
    if (!host) return;
    let opened = false;
    for (let attempt=0;attempt<30;attempt++) {
      await new Promise(resolve => setTimeout(resolve,50));
      const dialog = host.shadowRoot?.querySelector("ha-more-info-dialog") ||
        host.querySelector("ha-more-info-dialog") || document.querySelector("ha-more-info-dialog");
      if (!dialog?.shadowRoot || (dialog.entityId && dialog.entityId !== id)) continue;
      const menu = dialog.shadowRoot.querySelector("ha-dropdown, ha-button-menu");
      if (!menu) continue;
      const item = [...menu.querySelectorAll("ha-dropdown-item,ha-list-item,[role=menuitem]")].find(el =>
        /^(add to|aggiungi a)(…|\.\.\.)?$/i.test(el.textContent.trim()));
      if (item) { item.click(); return; }
      if (!opened) {
        menu.querySelector('[slot="trigger"]')?.click();
        opened = true;
      }
    }
  }

  openNative(view = "info", entityId = this.config.entity) {
    this.ui.menu.hidden = true;
    this.ui.menuToggle.setAttribute("aria-expanded", "false");
    const root = document.querySelector("home-assistant") || this;
    this.closest("dialog[data-vimar-climate]")?.close();
    openingNative = true;
    try {
      root.dispatchEvent(new CustomEvent("hass-more-info", {
        bubbles:true, composed:true, detail:{entityId, view, vimarNative:true}
      }));
    } finally {
      openingNative = false;
    }
  }

  setConfig(config) {
    if (!config.entity?.startsWith("climate.")) throw Error(translator(this._hass)("Select a climate entity"));
    for (const [key,[domain]] of Object.entries(fields)) {
      if (config[key] && !config[key].startsWith(domain + ".")) throw Error(translator(this._hass)("Invalid field") + ": " + translator(this._hass)(fields[key][1]));
    }
    this.config = {...config};
    this.setting = false;
    this.dragging = false;
    this.render();
  }

  set hass(value) { this._hass = value; this.render(); }

  async send(entity, service, data = {}, domain = entity?.entity_id.split(".")[0]) {
    if (this.busy || !live(entity)) return;
    this.busy = true;
    this.ui.message.hidden = true;
    this.render();
    try {
      await this._hass.callService(domain,service,{entity_id:entity.entity_id,...data});
    } catch (error) {
      this.ui.message.textContent = error.message || String(error);
      this.ui.message.hidden = false;
    } finally {
      this.busy = false;
      this.render();
    }
  }

  stopClock() {
    clearTimeout(this.clockTimer);
    this.clock = null;
    this.ui.dayClock.hidden = true;
  }

  updateClock() {
    const {calendar} = this.ui;
    const {time_zone:timeZone} = this._hass.config;
    if (!this.isConnected || calendar.hidden || calendar.disabled || !this.season ||
        !this._hass.services?.vimar_byme_plus?.get_weekly_schedule) {
      if (this.clock) this.stopClock();
      return;
    }
    const entity = this.zone.entity_id, revision = this.zone.attributes.vimar_schedule_revision;
    const previous = this.clock;
    if (previous?.entity === entity && previous.revision === revision) {
      if (previous.programs && (previous.season !== this.season || previous.lang !== this.numberLocale ||
          previous.timeZone !== timeZone)) this.drawClock();
      return;
    }
    if (previous?.entity === entity) clearTimeout(this.clockTimer);
    else this.stopClock();
    const clock = this.clock = {entity,revision};
    // Coalesce intermediate gateway reports. Minute ticks only use the local copy.
    this.clockTimer = setTimeout(async () => {
      try {
        const programs = await this.weekly.read("get_weekly_schedule",entity);
        if (this.clock !== clock) return;
        clock.programs = programs;
        this.drawClock();
      } catch {
        // Keep the calendar usable even if the schedule cannot be read.
        if (this.clock === clock) {
          this.stopClock();
          this.clock = {entity,revision};
          this.clockTimer = setTimeout(() => {
            this.stopClock();
            this.updateClock();
          },60000);
        }
      }
    },previous ? 600 : 0);
  }

  drawClock() {
    clearTimeout(this.clockTimer);
    const clock = this.clock, {dayClock,dayTime,dayLevel} = this.ui;
    clock.season = this.season;
    clock.lang = this.numberLocale;
    clock.timeZone = this._hass.config.time_zone;
    const {day,minutes,text} = scheduleTime(clock.timeZone);
    clock.day = day;
    const program = clock.programs?.[clock.season];
    const periods = program?.days?.[day];
    dayClock.hidden = !periods?.length;
    if (dayClock.hidden) return;
    const current = periods.findLast(p => timeSlot(p.start)*20 <= minutes);
    if (!current) return;
    const stops = periods.map(({start,level},i) => {
      const end = periods[i+1]?.start || "24:00";
      return weekColors[level]+" "+timeSlot(start)*5+"deg "+timeSlot(end)*5+"deg";
    });
    dayClock.style.setProperty("--periods","conic-gradient("+stops.join(",")+")");
    dayClock.style.setProperty("--now",minutes/4+"deg");
    dayClock.style.setProperty("--level",weekColors[current.level]);
    dayTime.textContent = text;
    dayClock.title = this.translateLabel("Weekly schedule")+" · "+dayTime.textContent+
      " · T"+(current.level+1)+" · "+this.degrees.format(program.setpoints[current.level])+" °C";
    dayClock.setAttribute("aria-label",dayClock.title);
    dayLevel.textContent = "T"+(current.level+1);
    this.clockTimer = setTimeout(() => this.drawClock(),60000 - Date.now()%60000);
  }

  render() {
    const hass = this._hass, config = this.config, u = this.ui;
    if (!hass || !config) return;
    const t = translator(hass);
    if (this.translateLabel !== t) {
      this.translateLabel = t;
      this.shadowRoot.querySelector("ha-card").lang = t === translateItalian ? "it" : "en";
      this.applyLabels(t);
      u.delta.title = t("Current temperature minus target");
      u.presetLabel.parentElement.dataset.longest = t("Timed manual");
      delete u.preset.dataset.modes;
    }
    const locale = hass.language || hass.locale?.language || "en";
    if (this.numberLocale !== locale) {
      this.numberLocale = locale;
      this.degrees = new Intl.NumberFormat(locale, {minimumFractionDigits:1, maximumFractionDigits:1});
      this.signedDegrees = new Intl.NumberFormat(locale, {minimumFractionDigits:1, maximumFractionDigits:1, signDisplay:"exceptZero"});
    }
    const zone = this.zone = hass.states[config.entity];
    const a = zone?.attributes || {};
    const {fan, duration, remaining, humidity, air} = this.links = related(hass, config);
    u.calendar.hidden = !a.vimar_weekly_schedule;
    u.calendar.disabled = !live(zone);
    this.weekly.update(zone);
    this.preferences.update(zone);
    this.groupSettings.update();
    const online = !!live(zone), off = zone?.state === "off";
    const locked = !online || this.busy === true;
    const unit = hass.config.unit_system.temperature;
    const temp = n => numeric(n) ? this.degrees.format(n) + unit : "—";
    const action = off ? a.vimar_output || "off" : a.hvac_action || zone?.state;
    this.toggleAttribute("standby", off);
    const protectedZone = off && ["Protection", "Absence"].includes(a.preset_mode);
    const active = online && ["heating","cooling"].includes(action);
    const season = this.season = off ? a.vimar_season : online ? zone.state : null;
    this.updateClock();
    this.style.setProperty("--accent", season === "heat" ? "#e66922" : season === "cool" ? "#327dda" : "#6c7279");
    u.name.textContent = config.name || a.friendly_name || config.entity;
    const registry = hass.entities?.[config.entity];
    const area = registry?.area_id || hass.devices?.[registry?.device_id]?.area_id;
    u.area.textContent = hass.areas?.[area]?.name || "";
    u.area.hidden = !u.area.textContent;
    u.title.disabled = u.history.disabled = u.menuToggle.disabled = !zone;
    u.deviceInfo.hidden = !registry?.device_id || !hass.user?.is_admin;
    u.addTo.hidden = u.menuToggle.hidden = !hass.user?.is_admin;
    u.settings.hidden = !registry || !hass.user?.is_admin;
    u.power.disabled = locked || !(a.supported_features & (off ? 256 : 128));
    u.power.setAttribute("aria-pressed", String(online && !off));
    u.powerState.textContent = online ? (off ? "Off" : "On") : "—";
    u.power.title = t(off ? "Turn on" : "Turn off");
    u.status.hidden = online;
    u.status.textContent = t("Unavailable");
    const label = action ? action.charAt(0).toUpperCase() + action.slice(1) : "";
    u.activity.textContent = online && action !== "off" ? t(label) : "";
    u.output.hidden = !active;
    u.output.style.color = action === "heating" ? "#ff792e" : "#409cff";
    u.output.setAttribute("icon", action === "heating" ? "mdi:fire" : "mdi:snowflake");
    u.fill.classList.toggle("active", active);
    for (const mode of ["heat", "cool"]) {
      u[mode].hidden = online && !a.hvac_modes?.includes(mode);
      u[mode].disabled = locked || mode === season || a.hvac_modes?.length < 3;
      u[mode].setAttribute("aria-pressed", String(online && mode === season));
    }
    u.reading.textContent = online ? temp(a.current_temperature) : "—";
    u.reading.disabled = !online || !numeric(a.current_temperature);
    const hasSensor = numeric(humidity?.state);
    const rh = hasSensor ? humidity.state : !config.humidity && online ? a.current_humidity : null;
    u.humidity.hidden = !numeric(rh);
    u.humidity.disabled = !hasSensor;
    u.humidity.title = t(hasSensor ? "Humidity history" : "Humidity");
    u.rh.textContent = u.humidity.hidden ? "" : Number(rh).toLocaleString(locale) + "%";
    u.air.hidden = !airColors.has(air?.state);
    u.probes.hidden = u.humidity.hidden && u.air.hidden;
    if (!u.air.hidden) {
      u.air.style.color = airColors.get(air.state);
      u.air.title = t("Air quality history") + " (" + air.state + ")";
      u.air.setAttribute("aria-label", u.air.title);
    }
    const modes = a.preset_modes || [];
    u.mode.hidden = !online || (off ? !protectedZone : !modes.length);
    if (u.preset.dataset.modes !== JSON.stringify(modes)) {
      u.preset.replaceChildren(...modes.map(m => new Option(t(m),m)));
      u.preset.dataset.modes = JSON.stringify(modes);
    }
    u.preset.value = a.preset_mode || "";
    u.presetLabel.textContent = t(a.preset_mode) || "—";
    u.preset.disabled = locked || off;
    this.target = Number(a.temperature);
    this.step = Number(a.target_temp_step) || 0.5;

    this.min = Number(a.min_temp);
    this.max = Number(a.max_temp);
    this.adjustable = !locked && !off && numeric(a.temperature) && this.max > this.min && !!(a.supported_features & 1);
    if (!this.adjustable) this.setting = false;
    u.face.setAttribute("aria-disabled", String(!this.adjustable));
    u.face.tabIndex = this.adjustable ? 0 : -1;
    if (this.max > this.min) {
      u.face.setAttribute("aria-valuemin", this.min);
      u.face.setAttribute("aria-valuemax", this.max);
    }
    u.buttons.hidden = !online || off;
    u.down.disabled = !this.adjustable || this.target - this.step < this.min - 1e-6;
    u.up.disabled = !this.adjustable || this.target + this.step > this.max + 1e-6;
    const showTarget = online && (!off || (protectedZone && numeric(a.temperature)));
    this.drawDial(!showTarget ? null : this.setting ? this.pendingTarget : a.temperature);

    const timed = online && !off && a.preset_mode === "Timed manual";
    u.durationRow.hidden = !duration;
    u.remainingRow.hidden = !remaining;
    u.remainingRow.setAttribute("aria-disabled", String(!timed));
    u.timer.hidden = !duration && !remaining;
    u.duration.textContent = time(duration?.state);
    const limits = duration?.attributes;
    const fixed = locked || off || !live(duration) || !numeric(duration.state) || !limits.step;
    u.less.disabled = fixed || Number(duration.state) - limits.step < limits.min;
    u.more.disabled = fixed || Number(duration.state) + limits.step > limits.max;
    u.remaining.textContent = timed ? time(remaining?.state) : "—";
    const deadline = remaining?.attributes.estimated_end;
    const end = deadline ? new Date(deadline) : null;
    u.end.textContent = !timed ? t("Inactive") : end && !isNaN(end) ? t("Until") + " " + end.toLocaleTimeString(locale, {
      hour:"2-digit", minute:"2-digit", timeZone:hass.config.time_zone
    }) : t("No estimate available");

    u.fan.hidden = !fan;
    if (!fan) { this.dragging = false; return; }
    const f = fan.attributes;
    const inactive = locked || off || !active || !live(fan) || f.speed_control_available !== true;
    u.fan.setAttribute("aria-disabled", String(inactive));
    if (inactive) this.dragging = false;
    for (const mode of ["auto","manual"]) {
      u[mode].disabled = inactive || f.preset_mode === mode;
      u[mode].setAttribute("aria-pressed", String(f.preset_mode === mode));
    }
    u.speed.disabled = inactive;
    if (!this.dragging) {
      u.percent.textContent = !live(fan) ? t("Unavailable") : fan.state === "off" ? "0% · Off" :
        numeric(f.percentage) ? f.percentage + "%" : "—";
      u.speed.value = fan.state === "off" ? 1 : f.percentage || 1;
    }
    // Only remember confirmed manual feedback, never a requested slider value.
    const key = TAG + ":" + (hass.entities?.[fan.entity_id]?.device_id || "") + ":" + fan.entity_id;
    let last;
    try {
      if (live(fan) && fan.state === "on" && f.preset_mode === "manual" && f.percentage > 0) {
        if (localStorage.getItem(key) !== String(f.percentage)) localStorage.setItem(key, f.percentage);
      }
      last = Number(localStorage.getItem(key));
    } catch { /* Storage may be disabled in an embedded browser. */ }
    const hint = !online || !live(fan) ? "Fan unavailable" :
      protectedZone ? "Fan control unavailable in " + a.preset_mode + " mode" :
      off || !active || !f.speed_control_available ? "Fan control inactive until the output is active" : f.preset_mode === "manual" ? "Manual speed" : "Adjusting speed selects Manual";
    u.fanHint.textContent = t(hint) + (last > 0 && last <= 100 && (inactive || f.preset_mode !== "manual")
      ? " · " + t("Last manual") + ": " + last + "%" : "");
  }
}

const miniOptions = {
  background:"Background", show_name:"Show name", show_temperature:"Current temperature",
  show_delta:"Current temperature minus target", show_humidity:"Humidity",
  show_air_quality:"Air quality", show_action:"Output", show_mode:"Preset",
  show_fan:"Fan", animated:"Animate fan"
};
const miniDefaults = Object.fromEntries(Object.keys(miniOptions).map(key =>
  [key, key !== "background" && key !== "show_name"]));
const layouts = ["vertical","horizontal","compact"];
const miniTemplate = document.createElement("template");
miniTemplate.innerHTML = `
<style>
:host{display:block;width:fit-content;max-width:100%;font-variant-numeric:tabular-nums}
button{display:flex;flex-direction:column;align-items:flex-end;gap:2px;box-sizing:border-box;
  border:0;background:transparent;color:inherit;padding:0;cursor:pointer;
  font-family:inherit;font-size:12px;line-height:1.1;font-weight:500;white-space:nowrap;margin:auto}
button.panel{padding:var(--mini-padding,7px 10px);background:var(--ha-card-background,var(--card-background-color,#fff));
  color:var(--primary-text-color,#202124);border:1px solid var(--ha-card-border-color,#8884);
  border-radius:var(--ha-card-border-radius,12px);box-shadow:var(--ha-card-box-shadow,none)}
span{display:inline-flex;align-items:center;gap:3px}
[hidden],.line:not(:has(> :not([hidden]))){display:none}
#name{font-weight:600;max-width:130px;overflow:hidden;text-overflow:ellipsis;display:block}
#name[hidden]{display:none}
#temperature{font-size:18px;font-weight:600}
#humidity{font-size:14px;color:var(--mini-humidity,#1976d2)}
#delta{font-size:11px;font-weight:600;font-variant-numeric:tabular-nums}
#delta[data-sign="1"]{color:var(--mini-warmer,color-mix(in srgb,#ff7020 70%,currentColor))}
#delta[data-sign="-1"]{color:var(--mini-cooler,color-mix(in srgb,#1882eb 75%,currentColor))}
#delta[data-sign="0"]{opacity:.7}
ha-icon{--mdc-icon-size:16px;width:16px;height:16px;display:inline-flex}
#air{--mdc-icon-size:19px;width:19px;height:19px}
#fan{gap:2px}
#fan.spin ha-icon{animation:rotate var(--period) linear infinite}
@keyframes rotate{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){#fan.spin ha-icon{animation:none}}
</style>
<button type="button"><span id="name"></span>
  <span class="line"><span id="humidity"></span><ha-icon id="air" icon="mdi:air-filter"></ha-icon></span>
  <span class="line"><span id="temperature"></span></span>
  <span class="line"><span id="delta"></span><ha-icon id="action"></ha-icon><span id="mode"></span></span>
  <span class="line"><span id="fan"><ha-icon icon="mdi:fan"></ha-icon><span id="speed"></span></span>
</button>`;

class VimarClimateMiniCard extends HTMLElement {
  static getConfigElement() { return document.createElement(MINI+"-editor"); }
  static getStubConfig(hass) { return VimarClimateCard.getStubConfig(hass); }
  getCardSize() { return this.config?.layout === "horizontal" && !this.config.show_name ? 1 : 2; }

  constructor() {
    super();
    this.attachShadow({mode:"open"});
  }
  setConfig(config) {
    if (!config.entity?.startsWith("climate.")) throw new Error("Expected a climate entity");
    const layout = config.layout ?? "vertical";
    if (!layouts.includes(layout)) throw new Error("Invalid climate mini layout");
    this.config = {...miniDefaults,...config};
    this.shadowRoot.replaceChildren(miniTemplate.content.cloneNode(true));
    const u = this.ui = Object.fromEntries([...this.shadowRoot.querySelectorAll("[id]")].map(e=>[e.id,e]));
    const button = this.shadowRoot.querySelector("button");
    const [probes,reading,status] = button.querySelectorAll(".line");
    if (layout !== "vertical") {
      reading.append(u.delta);
      probes.before(reading);
      if (layout === "horizontal") reading.append(u.humidity,u.air);
      status.append(u.fan);
    }
    button.classList.toggle("panel",!!config.background);
    button.onclick = event => {
      event.stopPropagation();
      openClimateDialog(this,config.entity,config);
    };
    this.render();
  }
  get hass() { return this._hass; }
  set hass(value) { this._hass = value; this.render(); }
  render() {
    const {config:c,ui:u,hass} = this;
    if (!c || !hass) return;
    const zone = hass.states[c.entity], a = zone?.attributes || {};
    const {fan,humidity,air} = related(hass,c);
    const t = translator(hass), locale = hass.language || hass.locale?.language || "en";
    const sources = [c,zone,fan,humidity,air,locale];
    if (this.sources && sources.every((value,i) => value === this.sources[i])) return;
    this.sources = sources;
    const online = live(zone), off = zone?.state === "off";
    const current = online ? a.current_temperature : null;
    const rh = numeric(humidity?.state) ? humidity.state : !c.humidity && online ? a.current_humidity : null;
    const name = c.name || a.friendly_name || c.entity;
    const labels = [name];
    function show(key,text,label=text) {
      const el = u[key === "air_quality" ? "air" : key];
      el.hidden = !c["show_"+key] || !text;
      if (el.hidden) return;
      if (key === "fan") u.speed.textContent = text;
      else if (key !== "action" && key !== "air_quality") el.textContent = text;
      el.title = label;
      if (key !== "name") labels.push(label);
    }
    show("name",name);
    const temp = numeric(current) ? Number(current).toLocaleString(locale,{maximumFractionDigits:1})+"°" : "—";
    show("temperature",temp,online ? temp : t("Unavailable"));
    const delta = numeric(current) && numeric(a.temperature) && !off ?
      (Math.round(current*10)-Math.round(a.temperature*10))/10 : null;
    const diff = delta == null ? "" : delta.toLocaleString(locale,{signDisplay:"exceptZero"})+"°";
    show("delta",diff,t("Current temperature minus target")+" "+diff);
    u.delta.dataset.sign = Math.sign(delta);
    show("humidity",numeric(rh) ? Math.round(rh)+"%" : "");
    show("air_quality",airColors.has(air?.state),t("Air quality")+" ("+air?.state+")");
    if (!u.air.hidden) u.air.style.color = airColors.get(air.state);
    const action = off ? a.vimar_output || "off" : a.hvac_action;
    const cool = action === "cooling" || (action !== "heating" && (off ? a.vimar_season : zone?.state) === "cool");
    show("action",online && action,action && t(action[0].toUpperCase()+action.slice(1)));
    u.action.setAttribute("icon",cool ? "mdi:snowflake" : "mdi:fire");
    u.action.style.color = action === "heating" ? "#e66922" : action === "cooling" ? "#327dda" : "#969696";
    const mode = !online ? "Unavailable" : off ? "Off" : a.preset_mode || "On";
    const codes = {Auto:"A",Manual:"M","Timed manual":"T",Reduction:"R",Economy:"E",Protection:"P",Absence:"AB",Off:"OFF",On:"ON",Unavailable:"—"};
    show("mode",codes[mode] || mode,t(mode));
    const speed = !live(fan) ? null : fan.state === "off" ? 0 :
      numeric(fan.attributes.percentage) ? Number(fan.attributes.percentage) : null;
    const percent = speed == null ? "—" : speed+"%";
    show("fan",fan && percent,t("Fan")+" "+percent);
    u.fan.classList.toggle("spin",c.animated && speed > 0);
    if (speed > 0) u.fan.style.setProperty("--period",60/speed+"s");
    this.shadowRoot.querySelector("button").setAttribute("aria-label",labels.join(", "));
  }
}

class VimarClimateEditor extends HTMLElement {
  setConfig(config) {this.config = config; this.update();}
  set hass(value) {this._hass = value; this.update();}
  update() {
    if (!this.config || !this._hass) return;
    if (!this.form) {
      this.form = document.createElement("ha-form");
      this.form.addEventListener("value-changed", event => {
        event.stopPropagation();
        const config = {...this.config};
        for (const {name:key} of this.form.schema) {
          const value = event.detail.value[key];
          if (value != null && value !== "") config[key] = value;
          else delete config[key];
        }
        this.dispatchEvent(new CustomEvent("config-changed", {bubbles:true,composed:true,detail:{config}}));
      });
      this.append(this.form);
    }
    const t = translator(this._hass);
    if (this.translateLabel !== t) {
      this.translateLabel = t;
      const schema = Object.entries(fields)
        .filter(([name]) => !this.mini || !["duration","remaining"].includes(name))
        .map(([name,[domain]]) => ({name,required:name === "entity",selector:{entity:{domain}}}));
      if (this.mini) {
        schema.push({name:"layout",selector:{select:{options:layouts.map(value =>
          ({value,label:t(value[0].toUpperCase()+value.slice(1))}))}}});
        for (const name of Object.keys(miniOptions)) schema.push({name,selector:{boolean:{}}});
      }
      this.form.schema = schema;
      this.form.computeLabel = ({name}) => fields[name] ? t(fields[name][1]) +
        (name === "entity" ? "" : " (" + t("optional") + ")") : t(miniOptions[name] || "Layout");
    }
    this.form.hass = this._hass;
    this.form.data = this.mini ? {...miniDefaults,layout:"vertical",...this.config} : this.config;
  }
}

if (!customElements.get(MINI)) {
  customElements.define(MINI+"-editor",class extends VimarClimateEditor { get mini() { return true; } });
  customElements.define(MINI,VimarClimateMiniCard);
  (window.customCards ||= []).push({
    type:MINI,name:"Vimar Climate Mini",preview:true,
    get description() { return translator()("Compact thermostat and room sensors"); }
  });
}

if (!customElements.get(TAG)) {
  customElements.define(TAG + "-editor", VimarClimateEditor);
  customElements.define(TAG, VimarClimateCard);
  (window.customCards ||= []).push({
    type:TAG, name:"Vimar Climate", preview:true,
    get description() { return translator()("Thermostat, timed override and fan controls"); }
  });
}

// Intercept only the normal info view for opted-in Vimar thermostats.
let currentDialog;
let openingNative = false;

function openClimateDialog(root, entityId, config) {
  const dialog = document.createElement("dialog");
  dialog.dataset.vimarClimate = "";
  dialog.setAttribute("aria-label", "Vimar Climate");
  dialog.style.cssText = "width:min(420px,94vw);max-height:90dvh;overflow:auto;overscroll-behavior:contain;padding:0;border:0;border-radius:20px;background:var(--card-background-color,#fff);color:var(--primary-text-color);box-shadow:0 12px 70px #0005";
  const card = document.createElement(TAG);
  const links = Object.fromEntries(Object.keys(fields).filter(key => config?.[key]).map(key => [key,config[key]]));
  card.setConfig({...links,entity: entityId});
  card.setAttribute("popup", "");
  card.ui.close.hidden = false;
  let last = root.hass;
  card.hass = last;
  dialog.append(card);
  dialog.onclick = event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right ||
        event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  };
  let timer, unlock;
  function cleanup() {
    unlock?.();
    clearInterval(timer);
    dialog.remove();
    if (currentDialog === dialog) currentDialog = null;
  }
  dialog.onclose = cleanup;
  try {
    document.body.append(dialog);
    dialog.showModal();
    unlock = lockBackground(dialog);
    timer = setInterval(() => {
      if (!dialog.open || !dialog.isConnected || !root.isConnected) return cleanup();
      if (root.hass === last) return;
      last = root.hass;
      const zone = last?.states[entityId];
      if (!zone || (!config && !zone.attributes.vimar_climate_popup)) return dialog.close();
      card.hass = last;
    }, 300);
  } catch (error) {
    cleanup();
    throw error;
  }
  currentDialog?.close();
  currentDialog = dialog;
}

function handleClimateInfo(event) {
  const detail = event.detail;
  if (openingNative || event.defaultPrevented || !detail || detail.vimarNative) return;
  const direct = event.type === "show-dialog";
  if (direct && detail.dialogTag !== "ha-more-info-dialog") return;
  const params = direct ? detail.dialogParams : detail;
  if (params?.fromUrl || params?.vimarNative || (params?.view ?? params?.tab ?? "info") !== "info") return;
  const id = params?.entityId;
  if (typeof id !== "string" || !id.startsWith("climate.")) return;
  const root = document.querySelector("home-assistant");
  const hass = root?.hass;
  if (hass?.states[id]?.attributes.vimar_climate_popup !== true) return;
  const platform = hass.entities?.[id]?.platform;
  if (platform && platform !== "vimar_byme_plus") return;
  try {
    openClimateDialog(root, id);
    event.stopImmediatePropagation();
    event.preventDefault();
  } catch (error) {
    console.warn("Vimar Climate unavailable, using Home Assistant details", error);
  }
}

const handlerKey = Symbol.for("vimar_byme_plus.climateInfo");
for (const type of ["hass-more-info", "show-dialog"]) {
  if (window[handlerKey]) window.removeEventListener(type, window[handlerKey], true);
  window.addEventListener(type, handleClimateInfo, true);
}
window[handlerKey] = handleClimateInfo;
