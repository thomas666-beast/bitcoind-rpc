from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from base.RpcClient import rpc_call, RpcResponse


@dataclass
class MiningResult:
    """Enhanced result container for Mining methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None


@dataclass
class BlockTemplate:
    """Structured block template data"""
    version: int
    previousblockhash: str
    transactions: List[Dict[str, Any]]
    coinbasevalue: int
    target: str
    mintime: int
    mutable: List[str]
    noncerange: str
    sigoplimit: int
    sizelimit: int
    curtime: int
    bits: str
    height: int


class Mining:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> MiningResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return MiningResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            return MiningResult(
                success=True,
                data=result.data,
                status_code=result.status_code
            )

    def get_block_template(
            self,
            template_request: Optional[Dict[str, Any]] = None
    ) -> MiningResult:
        """
        Get a block template for mining.

        Args:
            template_request: Optional template request parameters

        Returns:
            MiningResult with block template data
        """
        params = [template_request] if template_request else []
        result = rpc_call(self.rpc_object, 'getblocktemplate', params)
        return self._handle_rpc_result(result)

    def get_mining_info(self) -> MiningResult:
        """
        Returns mining-related information.

        Returns:
            MiningResult with mining information
        """
        result = rpc_call(self.rpc_object, 'getmininginfo')
        return self._handle_rpc_result(result)

    def get_network_hash_ps(
            self,
            nblocks: int = 120,
            height: Optional[int] = None
    ) -> MiningResult:
        """
        Returns the estimated network hashes per second.

        Args:
            nblocks: Number of blocks to average (default: 120)
            height: Estimate at specific block height

        Returns:
            MiningResult with hashes per second
        """
        params = [nblocks]
        if height is not None:
            params.append(height)

        result = rpc_call(self.rpc_object, 'getnetworkhashps', params)
        return self._handle_rpc_result(result)

    def prioritise_transaction(
            self,
            txid: str,
            fee_delta: int
    ) -> MiningResult:
        """
        Accepts the transaction into mined blocks at a higher (or lower) priority.

        Args:
            txid: The transaction id
            fee_delta: The fee value (in satoshis) to add/subtract

        Returns:
            MiningResult with prioritization result
        """
        params = [txid, 0, fee_delta]  # dummy parameter for compatibility
        result = rpc_call(self.rpc_object, 'prioritisetransaction', params)
        return self._handle_rpc_result(result)

    def submit_block(
            self,
            hex_data: str,
            parameters: Optional[Dict[str, Any]] = None
    ) -> MiningResult:
        """
        Submit a new block to the network.

        Args:
            hex_data: The hex-encoded block data to submit
            parameters: Optional parameters object

        Returns:
            MiningResult with submission result
        """
        params = [hex_data]
        if parameters is not None:
            params.append(parameters)

        result = rpc_call(self.rpc_object, 'submitblock', params)

        # submitblock returns null on success, error string on failure
        if result.error:
            return MiningResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        elif result.data is not None:
            return MiningResult(
                success=False,
                error=f"Block submission rejected: {result.data}",
                status_code=422  # Unprocessable Entity
            )
        else:
            return MiningResult(
                success=True,
                data="Block accepted",
                status_code=200
            )

    def submit_header(
            self,
            hex_header: str
    ) -> MiningResult:
        """
        Decode the given hexdata as a header and submit it as a candidate chain tip.

        Args:
            hex_header: The hex-encoded block header

        Returns:
            MiningResult with submission result
        """
        result = rpc_call(self.rpc_object, 'submitheader', [hex_header])
        return self._handle_rpc_result(result)

    def estimate_smart_fee(
            self,
            conf_target: int,
            estimate_mode: str = "CONSERVATIVE"
    ) -> MiningResult:
        """
        Estimates the approximate fee per kilobyte needed for a transaction.

        Args:
            conf_target: Confirmation target in blocks (1-1008)
            estimate_mode: "UNSET", "ECONOMICAL", or "CONSERVATIVE"

        Returns:
            MiningResult with fee estimation
        """
        if not 1 <= conf_target <= 1008:
            return MiningResult(
                success=False,
                error="conf_target must be between 1 and 1008"
            )

        params = [conf_target, estimate_mode]
        result = rpc_call(self.rpc_object, 'estimatesmartfee', params)
        return self._handle_rpc_result(result)

    def validate_address(self, address: str) -> MiningResult:
        """
        Validate a given address for mining payouts.

        Args:
            address: The bitcoin address to validate

        Returns:
            MiningResult with validation information
        """
        result = rpc_call(self.rpc_object, 'validateaddress', [address])

        return self._handle_rpc_result(result)
