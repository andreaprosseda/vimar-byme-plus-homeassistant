from decimal import Decimal, InvalidOperation

from ...model.component.vimar_component import VimarComponent
from ...model.component.vimar_number import VimarNumber
from ...model.component.vimar_sensor import (
    SensorDeviceClass,
    SensorMeasurementUnit,
    VimarSensor,
)
from ...model.enum.sfetype_enum import SfeType
from ...model.enum.sstype_enum import SsType
from ...model.repository.user_component import UserComponent
from .ss_sensor_generic_mapper import SsSensorGenericMapper


class SsSensorHumidityMapper(SsSensorGenericMapper):
    SSTYPE = SsType.SENSOR_HUMIDITY.value

    def from_obj(self, component: UserComponent, *args) -> list[VimarComponent]:
        """The ambient reading, plus the configured threshold when there is one.

        Per the Vimar spec a humidity component is a humidistat, not just a
        probe: besides SFE_State_Humidity it carries SFE_State_HumiditySetpoint
        (issue #95). The gateway was already storing the setpoint - it simply
        had no entity, so a threshold changed in the Vimar app was invisible
        to Home Assistant.
        """
        values = super().from_obj(component, *args)
        setpoint = self._setpoint_from_obj(component)
        if setpoint:
            values.append(setpoint)
        return values

    def _setpoint_from_obj(self, component: UserComponent) -> VimarComponent | None:
        """The threshold: writable where the gateway takes the command.

        Three firmwares, three outcomes. With SFE_Cmd_HumiditySetpoint the
        threshold is a `number` and can be changed from Home Assistant; with
        only SFE_State_HumiditySetpoint it stays the read-only sensor it has
        always been; with neither, nothing is created at all.

        That last case is the common one: in a sample of 20 real installations
        none of the 13 humidity components carried a setpoint. Guarding on
        is_enabled means those keep exactly the entities they have today,
        instead of gaining one that would sit at `unknown` forever.

        Writable and read-only are mutually exclusive on purpose. Emitting
        both would put the same value on two entities, and only one of them
        comes back from the gateway after a write.
        """
        if component.is_enabled(SfeType.CMD_HUMIDITY_SETPOINT):
            return self._setpoint_number(component)
        if component.is_enabled(SfeType.STATE_HUMIDITY_SETPOINT):
            return self._setpoint_sensor(component)
        return None

    def _setpoint_number(self, component: UserComponent) -> VimarNumber:
        """Range and step come from the spec for SFE_Cmd_HumiditySetpoint:
        floating, min 0, max 100.0, step 0.1, expressed in %.

        The command reaches 100.0 while SFE_State_HumiditySetpoint stops at
        99.9: the bound that matters here is the command's, because this is
        the entity that writes.
        """
        return VimarNumber(
            id=str(component.idsf) + "_humidity_setpoint",
            name=component.name + " - " + "Humidity Setpoint",
            device_group=component.sftype,
            device_name=component.sstype,
            device_class=SensorDeviceClass.HUMIDITY,
            area=component.ambient.name,
            main_id=component.idsf,
            native_value=self.setpoint_value(component),
            native_min_value=0,
            native_max_value=100.0,
            native_step=0.1,
            unit_of_measurement=SensorMeasurementUnit.PERCENTAGE,
            decimal_precision=1,
        )

    def _setpoint_sensor(self, component: UserComponent) -> VimarSensor:
        return VimarSensor(
            id=str(component.idsf) + "_humidity_setpoint",
            name=component.name + " - " + "Humidity Setpoint",
            device_group=component.sftype,
            device_name=component.sstype,
            device_class=SensorDeviceClass.HUMIDITY,
            area=component.ambient.name,
            main_id=component.idsf,
            native_value=self.setpoint_value(component),
            last_update=None,
            decimal_precision=self.decimal_precision(component),
            unit_of_measurement=SensorMeasurementUnit.PERCENTAGE,
            state_class=None,
            options=None,
        )

    def setpoint_value(self, component: UserComponent) -> Decimal | None:
        return self._decimale(component, SfeType.STATE_HUMIDITY_SETPOINT)

    def _from_obj(self, component: UserComponent, *args) -> VimarSensor:
        return VimarSensor(
            id=component.idsf,
            name=component.name,
            device_group=component.sftype,
            device_name=component.sstype,
            device_class=SensorDeviceClass.HUMIDITY,
            area=component.ambient.name,
            main_id=component.idsf,
            native_value=self.native_value(component),
            last_update=None,
            decimal_precision=self.decimal_precision(component),
            unit_of_measurement=SensorMeasurementUnit.PERCENTAGE,
            state_class=None,
            options=None,
        )

    def _button_real_time(self, component: UserComponent, *args):
        return None  # Optional by Vimar

    def native_value(self, component: UserComponent) -> Decimal | None:
        return self._decimale(component, SfeType.STATE_HUMIDITY)

    @staticmethod
    def _decimale(component: UserComponent, sfetype: SfeType) -> Decimal | None:
        """Un valore non convertibile diventa None, non un'eccezione.

        Il raggio d'azione non e' l'entita' ma l'integrazione intera:
        `SensorMapper.from_obj` cattura solo `NotImplementedError`, quindi un
        `InvalidOperation` risale per `VimarDataMapper.from_list` fino a
        `coordinator._update_data`, che e' un callback senza try/except.
        `async_set_updated_data` non viene mai chiamato e nessuna entita' del
        gateway si aggiorna piu', finche' quel valore resta nel database.
        """
        value = component.get_value(sfetype)
        if not value:
            return None
        try:
            return Decimal(value)
        except InvalidOperation:
            return None

    def decimal_precision(self, component: UserComponent) -> int:
        return 0
