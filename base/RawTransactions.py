from typing import Any, Dict, List, Optional, Union, Tuple
from dataclasses import dataclass
from base.RpcClient import rpc_call, RpcResponse


@dataclass
class RawTxResult:
    """Enhanced result container for RawTransactions methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None
    txid: Optional[str] = None
    hex: Optional[str] = None


@dataclass
class TransactionAnalysis:
    """Structured transaction analysis"""
    inputs_valid: bool
    estimated_size: int
    estimated_vsize: int
    estimated_feerate: float
    estimated_fee: int
    errors: List[str]
    warnings: List[str]


class RawTransactions:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> RawTxResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return RawTxResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            # Extract transaction ID and hex from common response formats
            txid = None
            hex_data = None

            if isinstance(result.data, dict):
                if 'txid' in result.data:
                    txid = result.data['txid']
                if 'hex' in result.data:
                    hex_data = result.data['hex']
                if 'psbt' in result.data:
                    hex_data = result.data['psbt']
            elif isinstance(result.data, str) and len(result.data) == 64:
                txid = result.data

            return RawTxResult(
                success=True,
                data=result.data,
                txid=txid,
                hex=hex_data,
                status_code=result.status_code
            )

    def analyze_psbt(self, psbt: str) -> RawTxResult:
        """Analyzes and provides information about the current status of a PSBT and its inputs."""
        result = rpc_call(self.rpc_object, 'analyzepsbt', [psbt])
        return self._handle_rpc_result(result)

    def combine_psbt(self, psbts: List[str]) -> RawTxResult:
        """Combine multiple partially signed Bitcoin transactions into one transaction."""
        result = rpc_call(self.rpc_object, 'combinepsbt', [psbts])
        return self._handle_rpc_result(result)

    def combine_raw_transaction(self, txs: List[str]) -> RawTxResult:
        """Combine multiple partially signed transactions into one transaction."""
        result = rpc_call(self.rpc_object, 'combinerawtransaction', [txs])
        return self._handle_rpc_result(result)

    def convert_to_psbt(
            self,
            hexstring: str,
            permitsigdata: bool = False,
            iswitness: Optional[bool] = None
    ) -> RawTxResult:
        """Converts a network serialized transaction to a PSBT."""
        params = [hexstring, permitsigdata]
        if iswitness is not None:
            params.append(iswitness)

        result = rpc_call(self.rpc_object, 'converttopsbt', params)
        return self._handle_rpc_result(result)

    def create_psbt(
            self,
            inputs: List[Dict[str, Any]],
            outputs: List[Dict[str, Any]],
            locktime: int = 0,
            replaceable: bool = False
    ) -> RawTxResult:
        """Creates a transaction in the Partially Signed Transaction format."""
        result = rpc_call(self.rpc_object, 'createpsbt', [inputs, outputs, locktime, replaceable])
        return self._handle_rpc_result(result)

    def create_raw_transaction(
            self,
            inputs: List[Dict[str, Any]],
            outputs: List[Dict[str, Any]],
            locktime: int = 0,
            replaceable: bool = False
    ) -> RawTxResult:
        """Create a transaction spending the given inputs and creating new outputs."""
        result = rpc_call(self.rpc_object, 'createrawtransaction', [inputs, outputs, locktime, replaceable])
        return self._handle_rpc_result(result)

    def decode_psbt(self, psbt: str) -> RawTxResult:
        """Return a JSON object representing the serialized, base64-encoded PSBT."""
        result = rpc_call(self.rpc_object, 'decodepsbt', [psbt])
        return self._handle_rpc_result(result)

    def decode_raw_transaction(
            self,
            hexstring: str,
            iswitness: Optional[bool] = None
    ) -> RawTxResult:
        """Return a JSON object representing the serialized, hex-encoded transaction."""
        params = [hexstring]
        if iswitness is not None:
            params.append(iswitness)

        result = rpc_call(self.rpc_object, 'decoderawtransaction', params)
        return self._handle_rpc_result(result)

    def decode_script(self, hexstring: str) -> RawTxResult:
        """Decode a hex-encoded script."""
        result = rpc_call(self.rpc_object, 'decodescript', [hexstring])
        return self._handle_rpc_result(result)

    def finalize_psbt(
            self,
            psbt: str,
            extract: bool = True
    ) -> RawTxResult:
        """Finalize the inputs of a PSBT."""
        result = rpc_call(self.rpc_object, 'finalizepsbt', [psbt, extract])
        return self._handle_rpc_result(result)

    def fund_raw_transaction(
            self,
            hexstring: str,
            options: Optional[Dict[str, Any]] = None,
            iswitness: Optional[bool] = None
    ) -> RawTxResult:
        """Add inputs to a transaction until it has enough in value to meet its out value."""
        params = [hexstring]
        if options:
            params.append(options)
        if iswitness is not None:
            params.append(iswitness)

        result = rpc_call(self.rpc_object, 'fundrawtransaction', params)
        return self._handle_rpc_result(result)

    def get_raw_transaction(
            self,
            txid: str,
            verbose: bool = False,
            block_hash: Optional[str] = None
    ) -> RawTxResult:
        """Return the raw transaction data."""
        params = [txid, verbose]
        if block_hash:
            params.append(block_hash)

        result = rpc_call(self.rpc_object, 'getrawtransaction', params)
        return self._handle_rpc_result(result)

    def join_psbts(self, psbts: List[str]) -> RawTxResult:
        """Joins multiple distinct PSBTs with different inputs and outputs into one PSBT."""
        result = rpc_call(self.rpc_object, 'joinpsbts', [psbts])
        return self._handle_rpc_result(result)

    def send_raw_transaction(
            self,
            hexstring: str,
            maxfeerate: float = 0
    ) -> RawTxResult:
        """Submit a raw transaction to the network."""
        params = [hexstring]
        if maxfeerate > 0:
            params.append(maxfeerate)

        result = rpc_call(self.rpc_object, 'sendrawtransaction', params)
        return self._handle_rpc_result(result)

    def sign_raw_transaction_with_key(
            self,
            hexstring: str,
            privkeys: List[str],
            prevtxs: Optional[List[Dict[str, Any]]] = None,
            sighashtype: str = "ALL"
    ) -> RawTxResult:
        """Sign inputs for raw transaction (serialized, hex-encoded)."""
        params = [hexstring, privkeys]
        if prevtxs:
            params.append(prevtxs)
        params.append(sighashtype)

        result = rpc_call(self.rpc_object, 'signrawtransactionwithkey', params)
        return self._handle_rpc_result(result)

    def test_mempool_accept(
            self,
            raw_txs: List[str],
            maxfeerate: float = 0
    ) -> RawTxResult:
        """Returns result of mempool acceptance tests."""
        params = [raw_txs]
        if maxfeerate > 0:
            params.append(maxfeerate)

        result = rpc_call(self.rpc_object, 'testmempoolaccept', params)
        return self._handle_rpc_result(result)

    def utxo_update_psbt(
            self,
            psbt: str,
            descriptors: Optional[List[str]] = None
    ) -> RawTxResult:
        """Updates a PSBT with information from output descriptors."""
        params = [psbt]
        if descriptors:
            params.append(descriptors)

        result = rpc_call(self.rpc_object, 'utxoupdatepsbt', params)
        return self._handle_rpc_result(result)

    def create_and_sign_transaction(
            self,
            inputs: List[Dict[str, Any]],
            outputs: List[Dict[str, Any]],
            privkeys: List[str],
            options: Optional[Dict[str, Any]] = None
    ) -> RawTxResult:
        """
        Create, fund, and sign a transaction in one operation.

        Args:
            inputs: Transaction inputs
            outputs: Transaction outputs
            privkeys: Private keys for signing
            options: Funding options

        Returns:
            Complete signed transaction
        """
        # Create raw transaction
        create_result = self.create_raw_transaction(inputs, outputs)
        if not create_result.success:
            return create_result

        # Fund the transaction
        fund_result = self.fund_raw_transaction(create_result.data, options)
        if not fund_result.success:
            return fund_result

        # Sign the transaction
        signed_result = self.sign_raw_transaction_with_key(
            fund_result.hex if fund_result.hex else fund_result.data['hex'],
            privkeys
        )

        return signed_result

    def broadcast_transaction(
            self,
            hexstring: str,
            test_first: bool = True,
            maxfeerate: float = 0
    ) -> RawTxResult:
        """
        Broadcast a transaction with optional mempool acceptance test.

        Args:
            hexstring: Signed transaction hex
            test_first: Test mempool acceptance before broadcasting
            maxfeerate: Maximum fee rate

        Returns:
            Broadcast result
        """
        if test_first:
            # Test mempool acceptance first
            test_result = self.test_mempool_accept([hexstring], maxfeerate)
            if not test_result.success:
                return test_result

            if (isinstance(test_result.data, list) and
                    len(test_result.data) > 0 and
                    not test_result.data[0].get('allowed', False)):
                return RawTxResult(
                    success=False,
                    error=f"Transaction rejected: {test_result.data[0].get('reject-reason', 'Unknown reason')}"
                )

        # Broadcast the transaction
        return self.send_raw_transaction(hexstring, maxfeerate)

    def analyze_transaction(self, hexstring: str) -> TransactionAnalysis:
        """
        Analyze a transaction for potential issues.

        Args:
            hexstring: Transaction hex

        Returns:
            Transaction analysis
        """
        # Decode the transaction
        decode_result = self.decode_raw_transaction(hexstring)
        errors = []
        warnings = []

        if not decode_result.success:
            return TransactionAnalysis(
                inputs_valid=False,
                estimated_size=0,
                estimated_vsize=0,
                estimated_feerate=0.0,
                estimated_fee=0,
                errors=[f"Failed to decode transaction: {decode_result.error}"],
                warnings=warnings
            )

        tx_data = decode_result.data
        estimated_size = tx_data.get('size', 0)
        estimated_vsize = tx_data.get('vsize', estimated_size)

        # Calculate fee rate if possible
        total_in = sum(vin.get('value', 0) for vin in tx_data.get('vin', []))
        total_out = sum(vout.get('value', 0) for vout in tx_data.get('vout', []))
        estimated_fee = int((total_in - total_out) * 100000000)  # Convert to satoshis

        if estimated_vsize > 0:
            estimated_feerate = estimated_fee / estimated_vsize
        else:
            estimated_feerate = 0.0

        # Check for common issues
        if estimated_feerate < 1.0:
            warnings.append("Low fee rate - transaction may take longer to confirm")

        if len(tx_data.get('vin', [])) == 0:
            errors.append("No inputs in transaction")

        if len(tx_data.get('vout', [])) == 0:
            errors.append("No outputs in transaction")

        return TransactionAnalysis(
            inputs_valid=len(errors) == 0,
            estimated_size=estimated_size,
            estimated_vsize=estimated_vsize,
            estimated_feerate=estimated_feerate,
            estimated_fee=estimated_fee,
            errors=errors,
            warnings=warnings
        )
