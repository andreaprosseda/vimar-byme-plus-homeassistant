<a id="readme-top"></a>
<!-- *** Don't forget to give the project a star! -->

<!-- PROJECT SHIELDS -->
<div align="center">

[![Releases][release-shield]][release-url]
[![Commits][commits-shield]][commits-url]
[![Stars][stars-shield]][stars-url]
[![License][license-shield]][license-url]
[![Builds][build-shield]][build-url]
[![Bugs][bugs-shield]][bugs-url]
[![Enhancements][enhancements-shield]][enhancements-url]

</div>

<!-- PROJECT LOGO -->
<br />
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/andreaprosseda/vimar-byme-plus-homeassistant/main/images/logo-on-dark.png" />
    <img src="https://raw.githubusercontent.com/andreaprosseda/vimar-byme-plus-homeassistant/main/images/logo-on-light.png" alt="Vimar By-me Plus Logo" height="80" />
  </picture>

  <h3 align="center">Vimar By-me Plus for HomeAssistant</h3>

  <p align="center">An unofficial Home Assistant Custom Integration for Vimar Gateway 01410/01411</p>

<a href="https://paypal.me/AndreaProsseda"><img src="https://img.shields.io/badge/PayPal-Donate-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate with PayPal" height="48" /></a>
&nbsp;&nbsp;
<a href="https://www.buymeacoffee.com/andreaprosseda"><img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee" height="45" /></a>

If this project has been helpful to you, leave a ⭐ or consider making a small donation.<br/>
Every contribution, no matter how small, makes a big difference.

</div>

<br/>

<table>
<tr>
<td width="50%" valign="top" align="center">

### 🔊 Un Messaggio Importante
<sub>Ciao a tutti! 👋</sub></br>
<sub>Quello che era nato come un progetto di puro divertimento è diventato qualcosa di molto più grande di quanto immaginassi. In tanti avete supportato questa integrazione, e sono sinceramente grato a **ognuno di voi**. Grazie. ❤️</sub></br></br>
<sub>Negli ultimi tempi, il sopraggiungere di nuovi impegni personali e di lieti impegni familiari (unito al fatto che il supporto a questa integrazione richiede molto più tempo del previsto) fa sì che il tempo che posso dedicarle sia ormai **davvero limitato**. Trattandosi di un progetto interamente **open-source e gratuito**, è tutto tempo personale, prezioso.</sub></br></br>
<sub>Continuerò a **mantenere e supportare** l'integrazione, ma vi chiedo di comprendere che **i tempi di risposta e risoluzione saranno più lunghi** di quanto vorrei.</sub></br>
<sub>E inoltre...a chi mi ha scritto e ha atteso a lungo una risposta (o sta ancora aspettando), chiedo scusa, forse ho perso il messaggio, oppure è semplicemente una questione di tempo. Grazie per la pazienza e per il continuo supporto. 🙏</sub></br></br>

</td>
<td width="50%" valign="top" align="center">

### 🔊 An Important Message
<sub>Hey there! 👋</sub></br>
<sub>What started as a fun project has turned into something much bigger than I ever expected. So many of you have supported this integration along the way, and I'm genuinely grateful to **every single one of you**. Thank you. ❤️</sub></br></br>
<sub>Lately, the arrival of new personal and happy family commitments (together with the fact that supporting this integration takes far more time than expected) means the time I can dedicate to it is now **very limited**. Since everything here is **open-source and free**, it's all precious personal time.</sub></br></br>
<sub>I will **keep maintaining and supporting** this integration, but please understand that **response and resolution times will be longer than I'd like**.</sub></br>
<sub>And also… to those who wrote to me and have been waiting a long time for a reply (or are still waiting), I apologize. I may have missed your message, or it may simply be a matter of time. Thank you for your patience and continued support. 🙏</sub></br></br>

</td>
</tr>
</table>


> [!NOTE]
> This is a personal project developed by me and is not affiliated with, maintained, authorized, or endorsed by Vimar S.p.A. in any way. Use at your own risk.

<br/>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About The Project</a></li>
    <li><a href="#requirements">Requirements</a></li>
    <li>
      <a href="#installation">Installation</a>
      <ul>
        <li><a href="#step-15-home-assistant---install-integration">[Step 1/5] Home Assistant - Install Integration</a></li>
        <li><a href="#step-25-vimar-view-pro---initial-setup">[Step 2/5] Vimar VIEW PRO - Initial Setup</a></li>
        <li><a href="#step-35-vimar-view-pro---generate-setup-code">[Step 3/5] Vimar VIEW PRO - Generate Setup Code</a></li>
        <li><a href="#step-45-home-assistant---enable-integration">[Step 4/5] Home Assistant - Enable Integration</a></li>
        <li><a href="#step-55-vimar-view---grant-right-permissions">[Step 5/5] Vimar VIEW - Grant Right Permissions</a></li>
      </ul>
    </li>
    <li><a href="#debugging">Debugging</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
  </ol>
</details>


<br/>

<!-- ABOUT THE PROJECT -->
## About The Project

![Product Name Screen Shot][product-screenshot]

This integration uses the Web Socket protocol to communicate with the Vimar Gateway and integrate in Home Assistant all elements found on the plant.
The component follows the Vimar Official integration process and provides an interface that can be used to read the states and to send commands to the managed devices, in a similar way to what is possible using the Vimar VIEW application. The interface is usable only in the local network where the By-me home automation Gateway is configured and is based on a proprietary IP Connector protocol.

Further information here: [Vimar Official Website][vimar-integration-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- Requirements -->
## Requirements

* Vimar Gateway:
  - 01410 - By-me home automation Light Gateway
  - 01411 - By-me home automation Gateway
* Vimar Components (at least one):
  - Access
  - Audio
  - Clima
  - Energy
  - Irrigation
  - Light
  - Scene
  - Sensor
  - Switch
  - Shutter
* Vimar VIEW PRO app access (credentials)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- Installation -->
## Installation
The installation phase is divided in five steps:
* [Step 1/5](#step-15-home-assistant---install-integration) Home Assistant - Install Integration
* [Step 2/5](#step-25-vimar-view-pro---initial-setup) Vimar VIEW PRO - Initial Setup
* [Step 3/5](#step-35-vimar-view-pro---generate-setup-code) Vimar VIEW PRO - Generate Setup Code
* [Step 4/5](#step-45-home-assistant---enable-integration) Home Assistant - Enable Integration
* [Step 5/5](#step-55-vimar-view---grant-right-permissions) Vimar VIEW - Grant Right Permissions

N.B. Steps 1 and 2 are needed only the first time, while others are required everytime the integration is reinstalled or cleaned

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### [Step 1/5] Home Assistant - Install Integration

> [!NOTE]  
> 🚀 Great news! The integration has been <strong>officially approved by HACS</strong>, no need to add it manually anymore! 🎉

[![Add to my Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=andreaprosseda&repository=vimar-byme-plus-homeassistant&category=integration)

#### Method 1: [HACS][hacs-url]
> 1. Open HACS
> 5. Search now for `Vimar By-me Plus HUB` in HACS
> 6. Click the blue download in the right bottom side
> 7. Restart Home Assistant


<details>
  <summary>Can't you find the integration on HACS?</summary>
  <br/>
  :warning: This component has been approved by HACS and is directly visible, but your instance may not have been updated.
  Try with the following method:
  <ol>
    <li>Open HACS</li>
    <li>Click on the three dots (in the top right corner)</li>
    <li>Select Custom Repositories (Archivi digitali personalizzati)</li>
    <li>Copy `https://github.com/andreaprosseda/vimar-byme-plus-homeassistant` as Repository and Type as `Integration`</li>
    <li>Add Custom Repository</li>
    <li>Search now for `Vimar By-me Plus HUB` in HACS</li>
    <li>Click the blue download in the right bottom side</li>
    <li>Restart Home Assistant</li>
  </ol>
</details>


#### Method 2: Manual
> 1. Download the latest release from `GitHub`
> 2. Copy `vimar_by_me_plus` (custom_components/vimar_byme_plus) 
> 3. Paste it in `custom_components` folder in your Home Assistant config folder
> 3. Restart Home Assistant

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### [Step 2/5] Vimar VIEW PRO - Initial Setup

The insertion of the public key in the By-me Gateway is required to enable the communication between this integration and the Gateway.

<details>
  <summary>Why?</summary>
For security reasons, it is required that the client using the integration interface is identified and authenticated by the By-me home automation Gateway. 

For this purpose, an asymmetric encryption mechanism is used which requires the client to encrypt the access credentials to the server using its private key, while the server verifies the correctness of the credentials and the identity of the client using the public key (which must be previously inserted into the By-me home automation Gateway).
</details>

<br/>

Here the steps to follow:
steps:
1. Open Vimar VIEW PRO app
2. Click on the plant name
3. Click on `i` on the right of the Gateway name
4. Click on 
   * `Device Maintenance`
   * `Third Party Client Management`
   * `Associate New Client`
   * `Add Integration`
5. Fill the `identifier` field with `xm7r1`
6. Click on `Add`

<div align="center">
    <img src="https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/images/vimar_pro_first_setup.gif" alt="Gif" width="200">
</div>

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### [Step 3/5] Vimar VIEW PRO - Generate Setup Code

Here the steps to follow to generate a Setup Code, needed for the integration phase on HomeAssistant (see <a href="#usage">Usage</a>):
1. Open Vimar VIEW PRO app
2. Click on the plant name
3. Click on `i` on the right of the Gateway name
4. Click on 
   * `Device Maintenance`
   * `Third Party Client Management`
   * `Associate New Client`
5. Fill the `Name` field with a name you prefer
6. Select `Vimar By-me Plus HomeAssistant` from the integration list (if not available <a href="#step-23-vimar-pro---initial-setup">add it</a>)
7. Click on `Generate Setup Code`
8. Save `Setup Code`
9. Click on this [link](https://vimar-byme-plus-authenticator.onrender.com/api/vimar/identifier) to awake the Authenticator Backend and wait for its response. (It may take up to 5 minutes!)

<details>
  <summary>Why Step 9?</summary>
The Authenticator Backend is deployed on a Free Instance and it is spin down after 15 minutes of inactivity, causing delays upon reactivation. Opening the link leads to the reactivation of the Backend and speeds up the next phase.

N.B. The Backend is invoked only for the Setup Phase and not during the operational phase.
</details>

<br/>

:warning: `Setup Code` expires in few minutes, create a new one if it doesn't work

<div align="center">
    <img src="https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/images/vimar_pro_setup_code.gif" alt="Gif" width="200">
</div>

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### [Step 4/5] Home Assistant - Enable Integration

It's almost done! Let's proceed to integrate the custom component on Home Assistant:
1. Open Home Assistant
2. Click on `Settings`
3. The Gateway will be automatically discovered and ready to configure
4. Click on `Configure`
5. Fill `Setup Code` with the one you created in the previous step
6. Wait for the integration

:warning: This process may take up to 5 minutes. Be patient and wait for the process to be completed!

![Usage Tutorial][usage-tutorial]

> [!IMPORTANT]
> Some of the implemented entities can produce custom events. For example, the integration fires events related to scenes activation. You can check these events going to Developer Tools > Events and listening to `vimar_byme_plus_event`

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### [Step 5/5] Vimar VIEW - Grant Right Permissions
After associating the integration using the Vimar VIEW PRO app, you need to grant the correct access permissions through the Vimar VIEW app

Here the steps to follow:
1. Open the `Vimar VIEW` app on your device (not `View PRO!`).
2. Go to `Settings`
3. Tap on `Users and Permissions`
4. Scroll down to the `Integrations` section: here you’ll find the new integration created during `Step 3/5`
5. Tap on the integration name and enable all permissions for:
   * `Objects` (preferably all, climate mandatory)
   * `Rooms` (as you prefer)
   * `Settings` (preferably all, climate mandatory) 

> [!IMPORTANT]
> Make sure all devices and features you want to control from Home Assistant have the proper permissions enabled. For example, climate devices require these permissions to allow switching between Heat and Cool modes.

<div align="center">
    <img src="https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/images/vimar_grant_permissions.gif" alt="Gif" width="200">
</div>

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Debugging
To enable debug add this link on your Home Assistant config YAML:

```yaml
logger:
  default: info
  logs:
    custom_components.vimar_byme_plus: debug
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Read a zone's weekly schedule

In Developer Tools → Actions, select a Vimar zone thermostat and run

```yaml
action: vimar_byme_plus.get_weekly_schedule
target:
  entity_id: climate.studio
```

The response is keyed by entity ID. Each available season (`heat` or `cool`)
contains three Celsius `setpoints` and seven `days` from Monday to Sunday. Each day
starts at midnight and lists changes as `start` (HH:MM), `level` (zero-based)
and `temperature` (°C). Monday is `days[0]`.

The action reads the last program received from the gateway. It omits missing,
disabled or invalid programs and returns an empty object for a zone without
a supported program. A temporary override does not change the stored schedule.

## Update a weekly schedule

Use `vimar_byme_plus.get_weekly_schedule` first and keep a copy of the original
program. This example replaces **all of Monday** in the cooling schedule.
The other six days, active mode and temperature levels stay unchanged.

```yaml
action: vimar_byme_plus.set_weekly_schedule
target:
  entity_id: climate.studio
data:
  season: cool
  days:
    mon:
      - {start: "00:00", level: 2}
      - {start: "07:00", level: 0}
      - {start: "19:40", level: 1}
```

Choose `heat` or `cool` and supply one or more days (`mon` through `sun`).
Each day starts at midnight. Use increasing 20-minute boundaries and the
existing levels 0 (T1), 1 (T2) or 2 (T3). The last period runs to midnight.

The gateway accepts a whole week per write. For interactive edits, pass the
original season object (both `days` and `setpoints`) as `data.expected`.
Home Assistant rejects the edit if its latest schedule differs from that copy.
Avoid editing the same zone in VIEW during a save. If confirmation times out,
check the schedule before retrying. A timeout does not imply a rollback.

## Copy a weekly schedule

Use `vimar_byme_plus.copy_weekly_schedule` to copy periods between zones
on the same gateway. The targets are the destinations. For example, preview
the weekday heating schedule on two zones:

```yaml
action: vimar_byme_plus.copy_weekly_schedule
target:
  entity_id:
    - climate.living_room
    - climate.bedroom
data:
  source_entity_id: climate.studio
  season: heat
  days: [mon, tue, wed, thu, fri]
  copy_setpoints: false
  preview: true
```

With `preview: true`, each destination reports only changed days and
temperature levels under `changes`, grouped by season. Each entry shows
the destination's current value (`from`) and proposed value (`to`).
For example, `changes.heat.setpoints.T2` might show `{"from": 19.9, "to": 20.8}`.
Days compare lists of start times and zero-based levels (0 = T1).
Identical schedules and selected temperatures return `status: unchanged`.

Set `preview: false` to apply the copy using the latest values. Omit `days`
for the entire week. Choose `heat`, `cool` or `both`. A target missing a
requested season fails before any writes to that target. The source is
skipped if included among the targets. Only changed days are replaced.
The active season and preset stay unchanged.

By default, T1/T2/T3 refer to each destination's own temperatures.
**Setting `copy_setpoints: true` replaces all three temperatures for the
entire selected season, including days you did not copy.** Set
`copy_auxiliary: true` to also copy Reduction, Economy and Protection for
the entire selected season independently of T1/T2/T3. It defaults to false.
The preview lists only changed presets under `auxiliary` and only those
fields are written. When requesting a response, check each
target's `status` and any `confirmed` fields. Destinations are independent.
A failure does not roll back earlier writes. Check the affected programs
before retrying a failed or partial copy.

## Climate zone settings

Call `vimar_byme_plus.get_climate_settings` with a climate entity target to
read its `values` and the list of `writable` keys. For example, `cool_setpoints`
contains the three summer temperatures in °C. Before saving, optionally pass
the complete original `values` object as `expected` to detect conflicting edits.

| Action in `vimar_byme_plus` | Fields |
| --- | --- |
| `set_program_setpoints` | `season` (heat/cool) and one or more of `t1`, `t2`, `t3` |
| `set_auxiliary_setpoints` | `season` and one or more of `reduction`, `economy`, `protection` |
| `set_climate_behaviour` | `on_behaviour` (auto/manual/reduction), `off_behaviour` (off/economy/protection), or both |
| `set_climate_device_settings` | One or more supported thermostat settings listed below |

Use `get_climate_settings` to check which fields appear in `writable`.
Only send the settings you want to change.
When targeting several zones, omit fields that should stay unchanged.
For example, sending only `season: heat` and `reduction: 18` preserves
each zone's Economy and Protection temperatures. Zones already at 18 °C
for Reduction receive no write. For T1/T2/T3 the gateway expects a full
triple, so the integration fills omitted levels from each zone's own values.

- `device_display_mode` selects the standby display. Choose `ambient_temperature`,
  `actual_setpoint` or `delta_setpoint`.
- `heat_limited_setpoint_range` and `cool_limited_setpoint_range` limit adjustment
  around the setpoint in each season. Use 0 for no limit or choose 0.5, 1, 2,
  3, 4 or 5 °C. For example, 2 allows adjustment by ±2 °C.
- `device_ui_lock` locks or unlocks the physical controls (`true` or `false`).
- `start_stop_optimization` enables or disables automatic anticipation
  (`true` or `false`).

To change only the standby display:

```yaml
action: vimar_byme_plus.set_climate_device_settings
target:
  entity_id: climate.studio
data:
  device_display_mode: actual_setpoint
```

For example, to change only the upper summer level for every period using T3:

```yaml
action: vimar_byme_plus.set_program_setpoints
target:
  entity_id: climate.studio
data:
  season: cool
  t3: 25.0
```

Temperatures use 0.1 °C steps. The gateway receives all three program levels
together. Omitted levels keep their current values. Invalid ordering
(T1 ≥ T2 or T2 ≥ T3) rejects the request. Auxiliary temperatures may be equal.
Changing On/Off behaviour does not send a power or preset command.

The gateway can briefly report intermediate targets such as 4.1 °C during
a program temperature update. Consider this when triggering automations.
Actions wait for all requested settings to match. If confirmation times out,
read the values again before retrying. Some changes may already have applied.

<!-- ROADMAP -->
## Roadmap

- [x] Add direct integration with Vimar Gateway 01410/01411
- [x] Add Access
  - [x] Gate
  - [x] DoorWindow
- [X] Add Audio
  - [x] Zone
  - [X] RadioFM
  - [X] RCA
  - [X] Bluetooth (not tested)
- [X] Add Automation
  - [X] On Off
  - [X] Technical Alarm
- [X] Add Clima
  - [x] Clima Zone
- [x] Add Energy
  - [x] Energy Load
  - [x] Energy Measure (1P & 3P)
  - [x] Energy Load Control (1P & 3P)
  - [x] Energy Load Control Production (1P & 3P)
- [x] Add Irrigation
  - [x] Multi Zone
- [x] Add Light
  - [x] Switch (On/Off)
  - [x] Dimmer (Brightness)
  - [x] Dimmer RGB (Brightness + RGB)
- [x] Add Scene
  - [x] Scene Executor
- [x] Add Sensor
  - [x] Air Quality Gradient
  - [x] Humidity
  - [x] Interface Contact
  - [x] Weather Station
- [X] Add Shutter
  - [x] Shutter with Position
  - [x] Shutter without Position
  - [x] Shutter Slat with Position
  - [x] Shutter Slat without Position
  - [x] Curtain with Position
  - [x] Curtain without Position
- [x] Code and Readme cleaning
- [ ] Add not implemented types of:
  - [ ] Audio (Bluetooth)
  - [ ] Clima (Mitsubishi, Daikin, LG, etc)
  - [ ] Light (Philips, etc)
- [ ] ~~Add Alarm~~
- [ ] ~~Add Video Intercom/Door Bell~~

<br/>

> [!IMPORTANT]
> Although the initial roadmap included the support for the Alarm System and the Video Intercom, the official Vimar specifications do not currently allow for their integration. This development is on hold until Vimar provides official support for these features.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

#### Current Contributors:

<a href="https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=andreaprosseda/vimar-byme-plus-homeassistant" alt="contrib.rocks image" />
</a>

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- LICENSE -->
## License

Distributed under the GPL-3.0 License. See `LICENSE` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>


<!-- ACKNOWLEDGMENTS -->
<!-- ## Acknowledgments

Use this space to list resources you find helpful and would like to give credit to. I've included a few of my favorites to kick things off!
<p align="right">(<a href="#readme-top">back to top</a>)</p> -->



<!-- MARKDOWN LINKS & IMAGES -->
[release-shield]: https://img.shields.io/github/v/release/andreaprosseda/vimar-byme-plus-homeassistant?include_prereleases&style=for-the-badge
[release-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/releases

[commits-shield]: https://img.shields.io/github/commit-activity/t/andreaprosseda/vimar-byme-plus-homeassistant?style=for-the-badge
[commits-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/commits/main/

[build-shield]: https://img.shields.io/github/actions/workflow/status/andreaprosseda/vimar-byme-plus-homeassistant/release.yml?style=for-the-badge
[build-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/actions/workflows/release.yml

[bugs-shield]: https://img.shields.io/github/issues/andreaprosseda/vimar-byme-plus-homeassistant/bug?style=for-the-badge&label=Bugs
[bugs-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/issues?q=is%3Aissue%20state%3Aopen%20label%3Abug

[enhancements-shield]: https://img.shields.io/github/issues/andreaprosseda/vimar-byme-plus-homeassistant/enhancement?style=for-the-badge&label=Enhancement%20Requests
[enhancements-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/issues?q=is%3Aissue%20state%3Aopen%20label%3Aenhancement

[stars-shield]: https://img.shields.io/github/stars/andreaprosseda/vimar-byme-plus-homeassistant?style=for-the-badge
[stars-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/stargazers

[license-shield]: https://img.shields.io/github/license/andreaprosseda/vimar-byme-plus-homeassistant?style=for-the-badge
[license-url]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/LICENSE

[coffee-shield]: https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png
[coffee-url]: https://www.buymeacoffee.com/andreaprosseda

[paypal-shield]: https://villageatithaca.org/wp-content/uploads/2020/03/paypal-donate-button.png
[paypal-url]: https://paypal.me/AndreaProsseda

[vimar-integration-url]: https://www.vimar.com/it/it/integrazione-con-il-sistema-domotico-by-me-plus-17577122.html
[hacs-url]: https://hacs.xyz

[product-screenshot]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/images/screenshot.png
[usage-tutorial]: https://github.com/andreaprosseda/vimar-byme-plus-homeassistant/blob/main/images/usage.gif
