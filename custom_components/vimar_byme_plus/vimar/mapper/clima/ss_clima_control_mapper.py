from decimal import Decimal, InvalidOperation

from ...model.component.vimar_climate import (
    ChangeOverMode,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
    OutStatus,
    PresetMode,
    VimarClimate,
)
from ...model.component.vimar_component import VimarComponent
from ...model.component.vimar_sensor import (
    SensorDeviceClass,
    SensorMeasurementUnit,
    VimarSensor,
)
from ...model.enum.sfetype_enum import SfeType
from ...model.enum.sstype_enum import SsType
from ...model.repository.user_component import UserComponent

# The four values SFE_Cmd_HVACModeControl accepts, per the Vimar spec. The
# first is the command's "on", the last is its "off"; the two in between are
# offered as presets. Anything else makes the gateway answer
# IP_CONNECTOR_ERR_ELEMENT_VALUE.
MODO_AUTO = "Auto"
MODO_COMFORT = "Comfort"
MODO_ECONOMY = "Economy"
MODO_OFF = "Off"
PRESET = (MODO_AUTO, MODO_COMFORT, MODO_ECONOMY)

# I tre valori che SFE_State_OutStatus ammette su questo sottoinsieme.
STATI_USCITA = (OutStatus.OFF.value, OutStatus.HEAT.value, OutStatus.COOL.value)


class SsClimaControlMapper:
    """The plant's main climate controller: the Vimar 01465, 3M DIN.

    Issues #97 and #100 are the same device. It used to sit among the SsTypes
    without a mapper and produced no entity at all, so it was visible in the
    VIEW app and absent from Home Assistant.

    What #97 asks for, and nothing else this time round: on/off, the current
    temperature, the outdoor temperature, the heating water setpoint, the
    operating mode and the operating status. The type also carries the four
    pairs of fixed and modulating setpoints and the weekly programmes; those
    stay out.

    Two restrictions the spec states for THIS subset, narrower than the
    generic SF_Clima element:

        SFE_State_HVACMode        Auto / Comfort / Economy / Off
        SFE_State_ChangeOverMode  Heating / Cooling   (no "Dead zone", which
                                  belongs to SS_Clima_Zone)

    So there is no asymmetry to absorb between what the controller reports and
    what it accepts: the same four values both ways.
    """

    SSTYPE = SsType.CLIMA_CONTROL.value

    def from_obj(self, component: UserComponent, *args) -> list[VimarComponent]:
        entita: list[VimarComponent] = [self._climate_from_obj(component)]
        entita.extend(self._sensori_from_obj(component))
        return entita

    # ── Il climate ───────────────────────────────────────────────────────────

    def _climate_from_obj(self, component: UserComponent) -> VimarClimate:
        return VimarClimate(
            id=component.idsf,
            name=component.name,
            device_group=component.sftype,
            device_name=component.sstype,
            device_class="climate",
            area=component.ambient.name,
            current_temperature=self.current_temperature(component),
            min_temp=4,
            max_temp=40,
            target_temperature=None,
            target_temperature_step=None,
            target_temperature_high=None,
            target_temperature_low=None,
            hvac_mode=self.hvac_mode(component),
            hvac_modes=self.hvac_modes(component),
            hvac_action=self.hvac_action(component),
            change_over_mode=self.change_over_mode(component),
            preset_mode=self.preset_mode(component),
            preset_modes=list(PRESET),
            fan_mode=None,
            fan_modes=None,
            swing_mode=None,
            swing_modes=None,
            supported_features=[
                # TURN_ON/TURN_OFF servono o il tasto power della card e
                # `climate.turn_off` nelle automazioni rispondono
                # ServiceNotSupported: e' il punto 1 della #97, la funzione
                # principale del dispositivo.
                ClimateEntityFeature.TURN_ON,
                ClimateEntityFeature.TURN_OFF,
                ClimateEntityFeature.PRESET_MODE,
            ],
            current_humidity=None,
            target_humidity=None,
            min_humidity=0,
            max_humidity=0,
            on_behaviour=PresetMode.AUTO,
            off_behaviour=PresetMode.OFF,
            can_change_mode=self.can_change_mode(component),
            # `climate.set_hvac_mode` usa `permission_granted` SOLO per il
            # passaggio caldo/freddo, quindi deve guardare lo stesso elemento
            # di `can_change_mode`. Agganciarlo a SFE_Cmd_HVACModeControl
            # rifarebbe la #85: un impianto che concede il cambio stagione ma
            # non il comando del modo si vedrebbe offrire il freddo e poi
            # rifiutare con un messaggio sui permessi che non c'entra.
            permission_granted=self.can_change_mode(component),
        )

    def current_temperature(self, component: UserComponent) -> float | None:
        """The flow water temperature the controller reads.

        The spec gives SS_Clima_Control no ambient temperature at all - it
        governs a water circuit, not a room - so the temperature it measures
        is SFE_State_WaterTemperature. That is what #97 calls "current
        temperature reading".
        """
        valore = self._numero(component, SfeType.STATE_WATER_TEMPERATURE)
        return float(valore) if valore is not None else None

    def hvac_mode(self, component: UserComponent) -> HVACMode | None:
        """Off comes from the MODE, not from the output status.

        SFE_State_OutStatus at `Off` means "not heating right now", which a
        controller in Auto does all the time between cycles. What switches the
        controller off is SFE_State_HVACMode.
        """
        if self.stato_modo(component) == MODO_OFF:
            return HVACMode.OFF
        change_over = self.change_over_mode(component)
        if change_over == ChangeOverMode.COOL:
            return HVACMode.COOL
        if change_over == ChangeOverMode.HEAT:
            return HVACMode.HEAT
        return None

    def hvac_modes(self, component: UserComponent) -> list[HVACMode]:
        """Only the modes the gateway would actually accept.

        Same gate as issue #85: with SFE_Cmd_ChangeOverMode disabled the
        season is not ours to change, so the mode the controller is not in
        must not even be offered - offering it means a command that comes back
        as an error the person cannot act on.
        """
        if self.can_change_mode(component):
            return [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL]
        if self.change_over_mode(component) == ChangeOverMode.COOL:
            return [HVACMode.OFF, HVACMode.COOL]
        return [HVACMode.OFF, HVACMode.HEAT]

    def hvac_action(self, component: UserComponent) -> HVACAction | None:
        """What the outputs are doing, from SFE_State_OutStatus."""
        status = OutStatus.get_out_status(component.get_value(SfeType.STATE_OUT_STATUS))
        if status is None:
            return None
        if status.is_heat():
            return HVACAction.HEATING
        if status.is_cool():
            return HVACAction.COOLING
        return HVACAction.IDLE

    def change_over_mode(self, component: UserComponent) -> ChangeOverMode | None:
        value = component.get_value(SfeType.STATE_CHANGE_OVER_MODE)
        return ChangeOverMode.get_change_over_mode(value)

    def can_change_mode(self, component: UserComponent) -> bool:
        # bool() esplicito: `is_enabled` torna il valore grezzo della colonna
        # `enable`, cioe' un int, e il dataclass dichiara un bool.
        return bool(component.is_enabled(SfeType.CMD_CHANGE_OVER_MODE))

    def stato_modo(self, component: UserComponent) -> str | None:
        return component.get_value(SfeType.STATE_HVAC_MODE)

    def preset_mode(self, component: UserComponent) -> str | None:
        """Only a value the spec lists for this subset gets reported back.

        A gateway that sends something else - `Manual`, which belongs to
        SS_Clima_Zone - leaves the preset unknown instead of putting a value
        in the list of modes that Home Assistant would then let someone pick.
        """
        value = self.stato_modo(component)
        return value if value in PRESET else None

    # ── I sensori di contorno ────────────────────────────────────────────────

    def _sensori_from_obj(self, component: UserComponent) -> list[VimarSensor]:
        """Outdoor temperature, water setpoint, operating status.

        Separate entities and not attributes of the climate, the same way the
        humidity mapper treats its own setpoint: an attribute has no history
        and cannot be put on a dashboard by itself.

        The water setpoint is a sensor and not a target of the climate because
        the spec has SFE_State_WaterSetpoint as a State with no matching
        SFE_Cmd_WaterSetpoint: there is nothing to write it with.
        """
        sensori = [
            self._sensore(
                component,
                suffisso="external_temperature",
                etichetta="External Temperature",
                valore=self._numero(component, SfeType.STATE_EXTERNAL_TEMPERATURE),
                sfetype=SfeType.STATE_EXTERNAL_TEMPERATURE,
                device_class=SensorDeviceClass.TEMPERATURE,
                unita=SensorMeasurementUnit.CELSIUS,
            ),
            self._sensore(
                component,
                suffisso="water_setpoint",
                etichetta="Water Setpoint",
                valore=self._numero(component, SfeType.STATE_WATER_SETPOINT),
                sfetype=SfeType.STATE_WATER_SETPOINT,
                device_class=SensorDeviceClass.TEMPERATURE,
                unita=SensorMeasurementUnit.CELSIUS,
            ),
            self._sensore(
                component,
                suffisso="out_status",
                etichetta="Out Status",
                valore=component.get_value(SfeType.STATE_OUT_STATUS),
                sfetype=SfeType.STATE_OUT_STATUS,
                # Home Assistant pretende device_class ENUM quando si
                # dichiarano le `options`, e senza options non mostrerebbe
                # l'elenco dei valori possibili.
                device_class=SensorDeviceClass.ENUM,
                unita=None,
                # Le specifiche per QUESTO sottoinsieme ammettono tre
                # valori: Heat + Boost e Cool + Boost appartengono
                # all'elemento generico di SF_Clima, non a SS_Clima_Control.
                opzioni=list(STATI_USCITA),
            ),
        ]
        return [s for s in sensori if s]

    def _sensore(
        self,
        component: UserComponent,
        suffisso: str,
        etichetta: str,
        valore,
        sfetype: SfeType,
        device_class,
        unita,
        opzioni: list[str] | None = None,
    ) -> VimarSensor | None:
        """Created only where the gateway exposes the element.

        SFE_State_WaterSetpoint and SFE_State_ExternalTemperature are optional
        per the spec: an installation without the outdoor probe must not gain
        an entity that sits at `unknown` for good.
        """
        if not component.is_enabled(sfetype):
            return None
        return VimarSensor(
            id=str(component.idsf) + "_" + suffisso,
            name=component.name + " - " + etichetta,
            device_group=component.sftype,
            device_name=component.sstype,
            device_class=device_class,
            area=component.ambient.name,
            main_id=component.idsf,
            native_value=valore,
            last_update=None,
            decimal_precision=1 if unita else None,
            unit_of_measurement=unita,
            state_class=None,
            options=opzioni,
        )

    @staticmethod
    def _numero(component: UserComponent, sfetype: SfeType) -> Decimal | None:
        value = component.get_value(sfetype)
        if not value:
            return None
        try:
            return Decimal(value)
        except InvalidOperation:
            return None
