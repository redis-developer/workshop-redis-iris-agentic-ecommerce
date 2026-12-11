from redis_iris import ContextGateway
from redis_iris.context_gateway import ContextGatewaySettings

from backend.config import config

# The Redis Context Gateway client. It talks to your Gateway's MCP endpoint over HTTP.
gateway = ContextGateway(
    ContextGatewaySettings(
        url=config.context_gateway_url,
        gateway_id=config.context_gateway_id,
        api_key=config.context_gateway_api_key,
    )
)
