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

## Timed manual duration

Climate zones with enabled `SFE_State_TimedManual` and `SFE_Cmd_TimedManual`
expose a **Timed manual duration** number on the thermostat device.
It shows the duration stored by Vimar in minutes (30–1410 in 30-minute steps),
not a countdown. Setting the number sends only the duration command.

Changing the temperature in Auto selects Timed manual and sets the target.
Once Timed manual is active, further temperature changes send only the new
target. To adjust the duration from an automation, use `number.set_value`
on the zone's duration entity, for example with `value: 90`.

### Estimated time remaining

The thermostat's **Estimated timed manual remaining** sensor shows whole
minutes rounded up. Its `estimated_end` attribute provides the estimated
UTC deadline for dashboards. Home Assistant starts the estimate when it
observes entry into Timed manual, restarts it on a confirmed change of
duration and keeps it across temperature changes.

The sensor reads 0 outside Timed manual. On restart, it reuses a saved
future deadline only if the duration still matches. An active override
without a valid estimate shows `unknown`, including when the deadline has
passed but Vimar still reports Timed manual. The gateway controls the actual
return to Auto. The sensor never sends commands or polls the gateway.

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

<!-- ROADMAP -->
## Optional climate card

| Heating · Timed manual | Cooling · Timed manual |
| :---: | :---: |
| <img src="images/climate-heating.svg" alt="Heating at 26.2 °C with automatic fan at 100%" width="280"> | <img src="images/climate-cooling.svg" alt="Cooling at 17.1 °C with 59 minutes remaining" width="280"> |
| **Auto · Idle** | **Off · Protection** |
| <img src="images/climate-idle.svg" alt="Idle in Auto with fan controls disabled" width="280"> | <img src="images/climate-protection.svg" alt="Protection at 18 °C with power off" width="280"> |

The integration automatically registers **Vimar Climate**. Refresh the browser
after installation and add the card to a dashboard. Select a thermostat in the visual editor
or use a manual card with your own entity ID.

```yaml
type: custom:vimar-climate-card
entity: climate.studio
```

**Vimar Climate Mini** uses the same resource. Tap it to open the full
thermostat controls. For a dashboard tile, enable the optional background
and room name. Both are off by default for floor plans.

```yaml
type: custom:vimar-climate-mini-card
entity: climate.studio
layout: compact
background: true
show_name: true
```

For a floor plan, add an entry under the picture-elements card's `elements` list.

```yaml
- type: custom:vimar-climate-mini-card
  entity: climate.studio
  layout: vertical
  style:
    left: 48%
    top: 63%
    color: black
```

Choose `vertical` (default), `horizontal` or `compact`. The mini card finds
related sensors like the full card. Set `humidity`, `air_quality` or `fan`
to explicit entity IDs if needed. The signed difference is room temperature
minus target. A colored flame or snowflake indicates active output, even
when protection runs with the thermostat off. A, M, T and R indicate Auto,
Manual, Timed manual and Reduction. The percentage is the current fan speed.

Set any of `show_temperature`, `show_delta`, `show_humidity`, `show_air_quality`,
`show_action`, `show_mode`, `show_fan` or `animated` to `false` to hide a reading
or stop the fan animation.

Use the calendar at the top left of the temperature dial to open the weekly
schedule for a supported zone. Select
a day to see the exact times and temperatures. Switching between Heat and
Cool in this window only selects the program to view or edit.

On writable zones, choose **Edit** to adjust periods in 20-minute steps.
Drag a boundary or select a start time. Use the scissors to split a period
or the trash icon to extend the previous period over it. Removing the first
period moves the next one to midnight. Each day needs at least one period.
Each period refers to T1, T2 or T3. Changing a
temperature updates the preview for every period using that level in the
selected season. Keep T1 < T2 < T3.

**Save** writes changed days first, then program temperatures. If only
the days are confirmed, reload to check the temperatures before retrying.
The calendar refreshes when Home Assistant receives schedule changes.
If the program changes during editing, choose **Discard and reload** to
start again with the latest version.

On supported zones, administrators can open **Thermostat settings** using
the sliders icon at the top right of the temperature dial.
Set Reduction, Economy and Protection temperatures separately for heating and
cooling. Choose what future On and Off commands do in both seasons. The gear
still opens Home Assistant's entity settings. Read-only values are disabled.
Save sends only changed values, one season at a time, then the On/Off choices.
If VIEW changes the settings during editing, discard the draft and reload.
After an interrupted save, reload to check which changes reached the gateway.

The card looks for one matching fan, duration, remaining time and humidity
entity on the thermostat device. For separate devices or ambiguous matches,
set the optional `fan`, `duration`, `remaining` or `humidity` entity IDs in the
editor or YAML. An explicit `humidity` entity takes priority. Otherwise the
card uses a humidity sensor on the same device, then the thermostat's own
reading. If neither is present, it looks for a single Vimar humidity sensor
in the same Home Assistant area.

Select the current temperature to open Home Assistant's native thermostat
history. Select humidity to open the corresponding sensor's history.
Humidity reported only as a thermostat attribute is displayed as read-only.

The filter icon next to humidity opens the native history of the Vimar air
quality gradient sensor. It shows red (−2), orange (−1), green (0) or gray
(+1 and +2, meaning unconfirmed). The card looks for a unique matching sensor
on the thermostat device or in the same area. Use `air_quality` to select
the gradient sensor explicitly if needed.

The last observed manual fan speed is stored in this browser only. Inactive
outputs cannot be adjusted. The card never sends commands on its own.

By default, selecting a thermostat opens Home Assistant's standard dialog.
Under **Climate card** in the integration options, enable **Open Vimar Climate
when selecting a thermostat** to use the card as the dialog for this gateway.
Select the thermostat name in the card to open the standard dialog. Disabling
the option leaves dashboard cards in place.

The Heat and Cool buttons use `vimar_byme_plus.set_season` with `season: heat`
or `season: cool`. This sends only the changeover command, even when the zone
is off. The power button uses the standard climate on/off services.

When Home Assistant reports Off, a Vimar zone can still be in Protection or
Absence. The card displays its reported setpoint as read-only, with subdued
colors. The flame or snowflake reflects the reported output, independently
of the selected season.

*Climate card contributed by [@Mauxx91](https://github.com/Mauxx91).*

## Proportional climate fans

A climate zone that reports an enabled continuous fan speed gets a separate
`fan` entity on the thermostat device. On first installation, let the output
run once so the integration can distinguish it from a three-speed fan.
After discovery the entity remains present across restarts even when idle.

Use `fan.set_percentage` (1–100) for manual control and `fan.set_preset_mode`
with `preset_mode: auto` to return control to the thermostat. The percentage
is the reported output level, not measured RPM. The thermostat controls
start and stop. Check `speed_control_available` before sending commands and
the climate entity's `hvac_action` for heating, cooling or idle.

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
