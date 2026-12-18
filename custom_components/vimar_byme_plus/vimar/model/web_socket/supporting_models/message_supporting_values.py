from dataclasses import dataclass, field

from ...component.vimar_action import VimarAction
from ...repository.user_component import UserComponent


@dataclass
class MessageSupportingValues:
    ip_address: str
    target: str
    token: str
    msgid: str
    protocol_version: str
    actions: list[VimarAction]
    idsf: int
    sfcategory: str | None = None
    # The components gathered by the sfdiscovery responses of this session,
    # by idsf. Owned by MessageHandler, which outlives the phase handlers.
    discovered_components: dict[int, UserComponent] = field(default_factory=dict)
