from dataclasses import dataclass
from typing import Any, List, Optional

from base.RpcClient import rpc_call, RpcResponse


@dataclass
class ControlResult:
    """Enhanced result container for Control methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None


class Control:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> ControlResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return ControlResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            return ControlResult(
                success=True,
                data=result.data,
                status_code=result.status_code
            )

    def get_memory_info(self) -> ControlResult:
        """Get memory usage information from the node."""
        result = rpc_call(self.rpc_object, 'getmemoryinfo')

        return self._handle_rpc_result(result)

    def get_rpc_info(self) -> ControlResult:
        """Get RPC server information and statistics."""
        result = rpc_call(self.rpc_object, 'getrpcinfo')

        return self._handle_rpc_result(result)

    def help(self, command: Optional[str] = None) -> ControlResult:
        """List all commands or get help for a specific command."""
        params = [command] if command else []
        result = rpc_call(self.rpc_object, 'help', params)

        return self._handle_rpc_result(result)

    def stop(self) -> ControlResult:
        """Stop the node server."""
        result = rpc_call(self.rpc_object, 'stop')

        return self._handle_rpc_result(result)

    def logging(
            self,
            include: Optional[List[str]] = None,
            exclude: Optional[List[str]] = None
    ) -> ControlResult:
        """Get and set logging configuration."""
        params = []
        if include:
            params.append(include)
        if exclude:
            if not include:
                params.append([])
            params.append(exclude)

        result = rpc_call(self.rpc_object, 'logging', params)

        return self._handle_rpc_result(result)

    def uptime(self) -> ControlResult:
        """Get the node uptime in seconds."""
        result = rpc_call(self.rpc_object, 'uptime')

        return self._handle_rpc_result(result)
