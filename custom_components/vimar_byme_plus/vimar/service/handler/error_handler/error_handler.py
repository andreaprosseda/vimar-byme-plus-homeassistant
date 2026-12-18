import ssl

from ....database.database import Database
from ....model.enum.error_response_enum import ErrorResponse
from ....model.gateway.gateway_info import GatewayInfo
from ....model.web_socket.base_request_response import BaseRequestResponse
from ....model.web_socket.base_response import BaseResponse
from ....utils.logger import log_error, log_info, log_warning


class ErrorHandler:
    _gateway_info: GatewayInfo

    def __init__(self, gateway_info: GatewayInfo):
        self._gateway_info = gateway_info

    def error_message_received(
        self,
        last_client_message: BaseRequestResponse,
        last_server_message: BaseRequestResponse,
        exception: Exception,
    ) -> BaseRequestResponse:
        if self.is_temporary_error(exception, last_client_message):
            return self.handle_temporary_error(last_client_message)
        if self.is_permanent_error(last_server_message):
            return self.handle_permanent_error()
        return None

    def is_temporary_error(
        self, exception: Exception, message: BaseRequestResponse = None
    ) -> bool:
        if self.is_ssl_error(exception):
            return True
        if self.is_gateway_unreachable_error(exception):
            return True
        if self.is_vimar_temporary_error(message):
            log_error(__name__, f"Not valid request:\n{message.to_json()}")
            return True
        return False

    def is_permanent_error(self, message: BaseRequestResponse) -> BaseRequestResponse:
        return bool(self.is_vimar_permanent_error(message))

    def handle_temporary_error(
        self, last_client_message: BaseRequestResponse
    ) -> BaseRequestResponse:
        return last_client_message

    def handle_permanent_error(self):
        self.remove_database()

    def remove_database(self):
        gw_id = self._gateway_info.deviceuid
        log_info(__name__, f"Removing database for gateway {gw_id} ...")
        Database.remove(gw_id, delete_file=True)

    def is_ssl_error(self, exception: Exception) -> bool:
        if not isinstance(exception, ssl.SSLError):
            return False
        if isinstance(exception, ssl.SSLCertVerificationError):
            return False
        log_warning(__name__, f"TLS error ({exception}), retrying...")
        return True

    def is_gateway_unreachable_error(self, exception: Exception) -> bool:
        """A network failure between Home Assistant and the gateway."""
        if not self._is_network_error(exception):
            return False
        log_warning(__name__, f"Gateway connection lost ({exception}), retrying...")
        return True

    @staticmethod
    def _is_network_error(exception: Exception) -> bool:
        if isinstance(exception, (ConnectionError, TimeoutError)):
            return True
        # A plain OSError is what the socket raises for EHOSTUNREACH,
        return type(exception) is OSError

    def is_vimar_permanent_error(self, message: BaseRequestResponse) -> bool:
        if isinstance(message, BaseResponse):
            errors = [
                ErrorResponse.IP_CONNECTOR_ERR_INVALID_PWD,
                ErrorResponse.IP_CONNECTOR_ERR_PERMISSION_DENIED,
            ]
            values = [error.value for error in errors]
            if message.error in values:
                return True
        return False

    def is_vimar_temporary_error(self, message: BaseRequestResponse) -> bool:
        if isinstance(message, BaseResponse):
            errors = [
                ErrorResponse.IP_CONNECTOR_ERR_MALFORMED_ARGS,
                ErrorResponse.IP_CONNECTOR_ERR_MALFORMED_MESSAGE,
                ErrorResponse.IP_CONNECTOR_ERR_MALFORMED_PARAMS,
                ErrorResponse.IP_CONNECTOR_ERR_ELEMENT_VALUE,
            ]
            values = [error.value for error in errors]
            if message.error in values:
                return True
        return False
