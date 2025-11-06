from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from base.RpcClient import rpc_call, RpcResponse


@dataclass
class NetworkResult:
    """Enhanced result container for Network methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None


class Network:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> NetworkResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return NetworkResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            return NetworkResult(
                success=True,
                data=result.data,
                status_code=result.status_code
            )

    def add_node(
            self,
            node: str,
            command: str = "add"
    ) -> NetworkResult:
        """Attempts to add or remove a node from the addnode list."""
        if command not in ["add", "remove", "onetry"]:
            return NetworkResult(
                success=False,
                error="Command must be 'add', 'remove', or 'onetry'"
            )

        result = rpc_call(self.rpc_object, 'addnode', [node, command])
        return self._handle_rpc_result(result)

    def clear_banned(self) -> NetworkResult:
        """Clear all banned IPs."""
        result = rpc_call(self.rpc_object, 'clearbanned')
        return self._handle_rpc_result(result)

    def disconnect_node(
            self,
            address: Optional[str] = None,
            node_id: Optional[int] = None
    ) -> NetworkResult:
        """Immediately disconnects from the specified node."""
        if not address and node_id is None:
            return NetworkResult(
                success=False,
                error="Either address or node_id must be specified"
            )

        params = []
        if address:
            params.append(address)
        elif node_id is not None:
            params.append(node_id)

        result = rpc_call(self.rpc_object, 'disconnectnode', params)
        return self._handle_rpc_result(result)

    def get_added_node_info(
            self,
            node: Optional[str] = None
    ) -> NetworkResult:
        """Returns information about the given added node, or all added nodes."""
        params = [node] if node else []
        result = rpc_call(self.rpc_object, 'getaddednodeinfo', params)
        return self._handle_rpc_result(result)

    def get_connection_count(self) -> NetworkResult:
        """Returns the number of connections to other nodes."""
        result = rpc_call(self.rpc_object, 'getconnectioncount')
        return self._handle_rpc_result(result)

    def get_net_totals(self) -> NetworkResult:
        """Returns information about network traffic."""
        result = rpc_call(self.rpc_object, 'getnettotals')
        return self._handle_rpc_result(result)

    def get_network_info(self) -> NetworkResult:
        """Returns various state info regarding P2P networking."""
        result = rpc_call(self.rpc_object, 'getnetworkinfo')
        return self._handle_rpc_result(result)

    def get_node_addresses(
            self,
            count: Optional[int] = None
    ) -> NetworkResult:
        """Return known addresses which can potentially be used to find new nodes."""
        params = [count] if count else []
        result = rpc_call(self.rpc_object, 'getnodeaddresses', params)
        return self._handle_rpc_result(result)

    def get_peer_info(self) -> NetworkResult:
        """Returns data about each connected network node."""
        result = rpc_call(self.rpc_object, 'getpeerinfo')
        return self._handle_rpc_result(result)

    def list_banned(self) -> NetworkResult:
        """List all manually banned IPs/Subnets."""
        result = rpc_call(self.rpc_object, 'listbanned')
        return self._handle_rpc_result(result)

    def set_ban(
            self,
            subnet: str,
            command: str = "add",
            bantime: Optional[int] = None,
            absolute: bool = False
    ) -> NetworkResult:
        """Attempts to add or remove an IP/Subnet from the banned list."""
        if command not in ["add", "remove"]:
            return NetworkResult(
                success=False,
                error="Command must be 'add' or 'remove'"
            )

        params = [subnet, command]
        if bantime is not None:
            params.append(bantime)
            if absolute:
                params.append(absolute)

        result = rpc_call(self.rpc_object, 'setban', params)
        return self._handle_rpc_result(result)

    def set_network_active(self, state: bool) -> NetworkResult:
        """Disable/enable all p2p network activity."""
        result = rpc_call(self.rpc_object, 'setnetworkactive', [state])
        return self._handle_rpc_result(result)

    def ping(self) -> NetworkResult:
        """Requests that a ping be sent to all other nodes."""
        result = rpc_call(self.rpc_object, 'ping')
        return self._handle_rpc_result(result)
