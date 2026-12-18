// Standalone dashboard card. All commands go through Home Assistant services.
const TAG = "vimar-climate-card";
const fields = {
  entity: ["climate", "Thermostat"],
  fan: ["fan", "Fan"],
  duration: ["number", "Duration"],
  remaining: ["sensor", "Remaining time"],
  humidity: ["sensor", "Humidity"],
};
const live = s => s && !["unknown", "unavailable"].includes(s.state);
const numeric = n => n != null && n !== "" && Number.isFinite(Number(n));
const time = n => numeric(n) ? Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0") : "—";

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
  return {
    fan: find("fan", a => "speed_control_available" in a),
    duration: find("duration", a => a.unit_of_measurement === "min" && a.step === 30),
    remaining: find("remaining", a => "estimated_end" in a),
    humidity: find("humidity", a => a.device_class === "humidity"),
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
#power[aria-pressed=true],button[aria-pressed=true]{color:var(--ink);background:color-mix(in srgb,var(--accent) 24%,transparent)}
#hero{background:linear-gradient(115deg,color-mix(in srgb,var(--accent) 13%,transparent),color-mix(in srgb,var(--accent) 3%,transparent));border-radius:18px;padding:16px;flex-wrap:wrap}
#reading{font-size:clamp(34px,12cqw,48px);font-weight:450;letter-spacing:-1.6px}
small{display:block;color:var(--sub);font-size:12px;line-height:1.55}
b,output,#reading{font-variant-numeric:tabular-nums}
b{font-size:16px;font-weight:550}
#humidity{font-size:14px;color:var(--sub);gap:3px}
ha-icon{--mdc-icon-size:20px}
.stepper{gap:0;justify-content:space-between}
.stepper button{font-size:22px;font-weight:400}
.stepper b{min-width:50px;text-align:center}
section{border-top:1px solid var(--divider-color,#8883);padding-top:14px;display:grid;gap:10px}
input[type=range]{width:100%;margin:0;height:30px;accent-color:var(--accent)}
#fanMode{gap:0}
#fanMode button{font-size:13px}
#message{font-size:13px;color:var(--error-color,#c43b40);overflow-wrap:anywhere}
.wrap{flex-wrap:wrap}
#mode{max-width:100%}
@container(max-width:290px){#hero{padding:12px}.wrap{gap:10px}.stepper{flex:1}#mode{width:100%}}
</style>
<ha-card>
 <div class="row"><div style="min-width:0"><button id="title"><span id="name"></span><ha-icon icon="mdi:chevron-right"></ha-icon></button><div id="status"></div></div>
 <button class="pill" id="power" aria-label="Power"><ha-icon icon="mdi:power"></ha-icon></button></div>
 <div id="hero" class="row">
  <div><small>Room temperature</small><div id="reading"></div></div>
  <div class="group" id="humidity"><ha-icon icon="mdi:water-percent"></ha-icon><span id="rh"></span></div>
 </div>
 <div class="row wrap" id="controls">
  <label id="mode"><small>Preset</small><select id="preset"></select></label>
  <div><small>Target</small><div class="group stepper"><button id="down" aria-label="Lower temperature">−</button><b id="target"></b><button id="up" aria-label="Raise temperature">+</button></div></div>
 </div>
 <input id="setpoint" type="range" aria-label="Target temperature">
 <section id="timer">
  <div id="durationRow" class="row wrap"><span class="group"><ha-icon icon="mdi:timer-outline"></ha-icon>Duration</span>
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
</ha-card>`;

class VimarClimateCard extends HTMLElement {
  static getConfigElement() { return document.createElement(TAG + "-editor"); }
  static getStubConfig(hass) {
    const entity = Object.keys(hass.states).find(id =>
      id.startsWith("climate.") && hass.entities?.[id]?.platform === "vimar_byme_plus");
    return {entity: entity || ""};
  }
  getCardSize() { return 7; }

  constructor() {
    super();
    this.attachShadow({mode:"open"}).append(template.content.cloneNode(true));
    const ui = this.ui = Object.fromEntries([...this.shadowRoot.querySelectorAll("[id]")].map(el => [el.id, el]));
    ui.title.onclick = () => this.openNative();
    ui.power.onclick = () => this.send(this.zone, this.zone.state === "off" ? "turn_on" : "turn_off");
    ui.preset.onchange = () => this.send(this.zone, "set_preset_mode", {preset_mode:ui.preset.value});
    for (const [id, sign] of [["down",-1],["up",1]]) {
      ui[id].onclick = () => this.send(this.zone,"set_temperature", {
        temperature: +(this.target + sign * this.step).toFixed(2)
      });
    }
    for (const [id, sign] of [["less",-1],["more",1]]) {
      ui[id].onclick = () => this.send(this.links.duration,"set_value", {
        value: Number(this.links.duration.state) + sign * this.links.duration.attributes.step
      });
    }
    for (const mode of ["auto","manual"]) {
      ui[mode].onclick = () => this.send(this.links.fan,"set_preset_mode",{preset_mode:mode});
    }
    ui.setpoint.oninput = () => {
      this.setting = true;
      ui.target.textContent = Number(ui.setpoint.value).toFixed(1) + this._hass.config.unit_system.temperature;
    };
    ui.setpoint.onchange = () => {
      this.setting = false;
      if (!ui.setpoint.disabled) this.send(this.zone,"set_temperature",{temperature:Number(ui.setpoint.value)});
    };
    ui.setpoint.onpointercancel = () => {this.setting = false; this.render();};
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

  openNative() {
    const root = document.querySelector("home-assistant") || this;
    this.closest("dialog[data-vimar-climate]")?.close();
    openingNative = true;
    try {
      root.dispatchEvent(new CustomEvent("hass-more-info", {
        bubbles:true, composed:true, detail:{entityId:this.config.entity, vimarNative:true}
      }));
    } finally {
      openingNative = false;
    }
  }

  setConfig(config) {
    if (!config.entity?.startsWith("climate.")) throw Error("Select a climate entity");
    for (const [key,[domain]] of Object.entries(fields)) {
      if (config[key] && !config[key].startsWith(domain + ".")) throw Error("Invalid " + key);
    }
    this.config = {...config};
    this.setting = false;
    this.dragging = false;
    this.render();
  }

  set hass(value) { this._hass = value; this.render(); }

  async send(entity, service, data = {}) {
    if (this.busy || !live(entity)) return;
    this.busy = true;
    this.ui.message.hidden = true;
    this.render();
    try {
      await this._hass.callService(entity.entity_id.split(".")[0],service,{entity_id:entity.entity_id,...data});
    } catch (error) {
      this.ui.message.textContent = error.message || String(error);
      this.ui.message.hidden = false;
    } finally {
      this.busy = false;
      this.render();
    }
  }

  render() {
    const hass = this._hass, config = this.config, u = this.ui;
    if (!hass || !config) return;
    const zone = this.zone = hass.states[config.entity];
    const a = zone?.attributes || {};
    const {fan, duration, remaining, humidity} = this.links = related(hass, config);
    const online = !!live(zone), off = zone?.state === "off";
    const locked = !online || this.busy === true;
    const unit = hass.config.unit_system.temperature;
    const temp = n => numeric(n) ? Number(n).toFixed(1) + unit : "—";
    const action = a.hvac_action || zone?.state;
    this.style.setProperty("--accent", action === "heating" ? "#ed813a" : action === "cooling" ? "#269ada" : "var(--primary-color,#008f99)");
    u.name.textContent = config.name || a.friendly_name || config.entity;
    u.title.disabled = !zone;
    u.status.textContent = online ? [action, action === "idle" && zone.state].filter(Boolean)
      .map(v => v.charAt(0).toUpperCase()+v.slice(1)).join(" · ") : "Unavailable";
    u.power.disabled = locked || !(a.supported_features & (off ? 256 : 128));
    u.power.setAttribute("aria-pressed", String(online && !off));
    u.reading.textContent = online ? temp(a.current_temperature) : "—";
    const rh = config.humidity ? humidity?.state : a.current_humidity ?? humidity?.state;
    u.humidity.hidden = !numeric(rh) || (!online && !live(humidity));
    u.rh.textContent = rh + "%";
    const modes = a.preset_modes || [];
    u.controls.hidden = !online || off;
    u.mode.hidden = !modes.length;
    if (u.preset.dataset.modes !== JSON.stringify(modes)) {
      u.preset.replaceChildren(...modes.map(m => new Option(m,m)));
      u.preset.dataset.modes = JSON.stringify(modes);
    }
    u.preset.value = a.preset_mode || "";
    u.preset.disabled = locked;
    this.target = Number(a.temperature);
    this.step = Number(a.target_temp_step) || 0.5;

    const noTarget = locked || !numeric(a.temperature) || !(a.supported_features & 1);
    u.setpoint.hidden = u.controls.hidden || !numeric(a.min_temp) || !numeric(a.max_temp);
    u.setpoint.disabled = noTarget || off;
    if (u.setpoint.disabled) this.setting = false;
    if (!this.setting) {
      u.target.textContent = temp(a.temperature);
      if (!u.setpoint.hidden) Object.assign(u.setpoint, {
        min:a.min_temp, max:a.max_temp, step:this.step, value:this.target
      });
    }
    u.down.disabled = noTarget || this.target - this.step < a.min_temp - 1e-6;
    u.up.disabled = noTarget || this.target + this.step > a.max_temp + 1e-6;

    const timed = a.preset_mode === "Timed manual";
    u.durationRow.hidden = !duration;
    u.remainingRow.hidden = !timed || !remaining;
    u.timer.hidden = !online || off || (!duration && u.remainingRow.hidden);
    u.duration.textContent = time(duration?.state);
    const limits = duration?.attributes;
    const fixed = locked || !live(duration) || !numeric(duration.state) || !limits.step;
    u.less.disabled = fixed || Number(duration.state) - limits.step < limits.min;
    u.more.disabled = fixed || Number(duration.state) + limits.step > limits.max;
    u.remaining.textContent = time(remaining?.state);
    const deadline = remaining?.attributes.estimated_end;
    const end = deadline ? new Date(deadline) : null;
    u.end.textContent = end && !isNaN(end) ? "Until " + end.toLocaleTimeString(hass.language, {
      hour:"2-digit", minute:"2-digit", timeZone:hass.config.time_zone
    }) : "No estimate available";

    u.fan.hidden = !fan;
    if (!fan) { this.dragging = false; return; }
    const f = fan.attributes;
    const inactive = locked || off || !live(fan) || f.speed_control_available !== true;
    if (inactive) this.dragging = false;
    for (const mode of ["auto","manual"]) {
      u[mode].disabled = inactive || f.preset_mode === mode;
      u[mode].setAttribute("aria-pressed", String(f.preset_mode === mode));
    }
    u.speed.disabled = inactive;
    if (!this.dragging) {
      u.percent.textContent = !live(fan) ? "Unavailable" : fan.state === "off" ? "Off" :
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
      off || !f.speed_control_available ? "Fan control inactive" : f.preset_mode === "manual" ? "Manual speed" : "Adjusting speed selects Manual";
    u.fanHint.textContent = hint + (last > 0 && last <= 100 && (inactive || f.preset_mode !== "manual") ? " · Last manual: " + last + "%" : "");
  }
}

class VimarClimateEditor extends HTMLElement {
  setConfig(config) {this.config = config; this.update();}
  set hass(value) {this._hass = value; this.update();}
  update() {
    if (!this.config || !this._hass) return;
    if (!this.form) {
      this.form = document.createElement("ha-form");
      this.form.schema = Object.entries(fields).map(([name,[domain]]) => ({
        name, required:name === "entity", selector:{entity:{domain}}
      }));
      this.form.computeLabel = field => fields[field.name][1] + (field.name === "entity" ? "" : " (optional)");
      this.form.addEventListener("value-changed", event => {
        event.stopPropagation();
        const config = {...this.config};
        for (const key of Object.keys(fields)) {
          if (event.detail.value[key]) config[key] = event.detail.value[key];
          else delete config[key];
        }
        this.dispatchEvent(new CustomEvent("config-changed", {bubbles:true,composed:true,detail:{config}}));
      });
      this.append(this.form);
    }
    this.form.hass = this._hass;
    this.form.data = this.config;
  }
}

if (!customElements.get(TAG)) {
  customElements.define(TAG + "-editor", VimarClimateEditor);
  customElements.define(TAG, VimarClimateCard);
  (window.customCards ||= []).push({
    type:TAG, name:"Vimar Climate", description:"Thermostat, timed override and fan controls", preview:true
  });
}

// Intercept only the normal info view for opted-in Vimar thermostats.
let currentDialog;
let openingNative = false;

function openClimateDialog(root, entityId) {
  const dialog = document.createElement("dialog");
  dialog.dataset.vimarClimate = "";
  dialog.setAttribute("aria-label", "Vimar Climate");
  dialog.style.cssText = "width:min(420px,94vw);max-height:90dvh;overflow:auto;padding:0;border:0;border-radius:20px;background:var(--card-background-color,#fff);color:var(--primary-text-color);box-shadow:0 12px 70px #0005";
  const card = document.createElement(TAG);
  card.setConfig({entity: entityId});
  let last = root.hass;
  card.hass = last;
  const footer = document.createElement("div");
  footer.style.cssText = "display:flex;justify-content:space-between;padding:4px 12px";
  function button(label, action) {
    const el = document.createElement("button");
    el.textContent = label;
    el.style.cssText = "color:inherit;background:transparent;border:0;cursor:pointer;min-height:44px;font:inherit";
    el.onclick = action;
    footer.append(el);
  }
  const it = last.language?.startsWith("it");
  button(it ? "Dettagli Home Assistant" : "Home Assistant details", () => card.openNative());
  button(it ? "Chiudi" : "Close", () => dialog.close());
  dialog.append(card, footer);
  dialog.onclick = event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right ||
        event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  };
  let timer;
  function cleanup() {
    clearInterval(timer);
    dialog.remove();
    if (currentDialog === dialog) currentDialog = null;
  }
  dialog.onclose = cleanup;
  try {
    document.body.append(dialog);
    dialog.showModal();
    timer = setInterval(() => {
      if (!dialog.open || !dialog.isConnected || !root.isConnected) return cleanup();
      if (root.hass === last) return;
      last = root.hass;
      if (!last?.states[entityId]?.attributes.vimar_climate_popup) return dialog.close();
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
