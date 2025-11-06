from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from base.RpcClient import rpc_call, RpcResponse


@dataclass
class UtilResult:
    """Enhanced result container for Util methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None


@dataclass
class AddressInfo:
    """Structured address information"""
    is_valid: bool
    address: Optional[str] = None
    script_pub_key: Optional[str] = None
    is_script: Optional[bool] = None
    is_witness: Optional[bool] = None
    witness_version: Optional[int] = None
    witness_program: Optional[str] = None


@dataclass
class FeeEstimation:
    """Structured fee estimation"""
    feerate: Optional[float] = None
    blocks: Optional[int] = None
    errors: List[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class Util:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> UtilResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return UtilResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            return UtilResult(
                success=True,
                data=result.data,
                status_code=result.status_code
            )

    def create_multisig(
            self,
            nrequired: int,
            keys: List[str],
            address_type: str = "legacy"
    ) -> UtilResult:
        """
        Creates a multi-signature address with n signature of m keys required.

        Args:
            nrequired: The number of required signatures out of the n keys
            keys: A list of hex-encoded public keys
            address_type: The address type to use (legacy, p2sh-segwit, bech32)

        Returns:
            UtilResult with multisig information
        """
        if nrequired <= 0 or nrequired > len(keys):
            return UtilResult(
                success=False,
                error="nrequired must be between 1 and number of keys"
            )

        if address_type not in ["legacy", "p2sh-segwit", "bech32"]:
            return UtilResult(
                success=False,
                error="address_type must be 'legacy', 'p2sh-segwit', or 'bech32'"
            )

        result = rpc_call(self.rpc_object, 'createmultisig', [nrequired, keys, address_type])
        return self._handle_rpc_result(result)

    def derive_addresses(
            self,
            descriptor: str,
            _range: Optional[List[int]] = None
    ) -> UtilResult:
        """
        Derives one or more addresses corresponding to an output descriptor.

        Args:
            descriptor: The descriptor
            _range: If a ranged descriptor is used, specify the range [start, end] to derive

        Returns:
            UtilResult with derived addresses
        """
        params = [descriptor]
        if _range:
            if len(_range) != 2:
                return UtilResult(
                    success=False,
                    error="range must be a list of two integers [start, end]"
                )
            params.append(_range)

        result = rpc_call(self.rpc_object, 'deriveaddresses', params)
        return self._handle_rpc_result(result)

    def estimate_smart_fee(
            self,
            conf_target: int,
            estimate_mode: str = "CONSERVATIVE",
            threshold: Optional[float] = None
    ) -> UtilResult:
        """
        Estimates the approximate fee per kilobyte needed for a transaction.

        Args:
            conf_target: Confirmation target in blocks (1-1008)
            estimate_mode: "UNSET", "ECONOMICAL", or "CONSERVATIVE"
            threshold: The proportion of transactions in a given feerate range

        Returns:
            UtilResult with fee estimation
        """
        if not 1 <= conf_target <= 1008:
            return UtilResult(
                success=False,
                error="conf_target must be between 1 and 1008"
            )

        if estimate_mode not in ["UNSET", "ECONOMICAL", "CONSERVATIVE"]:
            return UtilResult(
                success=False,
                error="estimate_mode must be 'UNSET', 'ECONOMICAL', or 'CONSERVATIVE'"
            )

        params = [conf_target, estimate_mode]
        if threshold is not None:
            params.append(threshold)

        result = rpc_call(self.rpc_object, 'estimatesmartfee', params)
        return self._handle_rpc_result(result)

    def get_descriptor_info(self, descriptor: str) -> UtilResult:
        """
        Analyses a descriptor.

        Args:
            descriptor: The descriptor string to analyze

        Returns:
            UtilResult with descriptor information
        """
        result = rpc_call(self.rpc_object, 'getdescriptorinfo', [descriptor])
        return self._handle_rpc_result(result)

    def get_index_info(self, descriptor: Optional[str] = None) -> UtilResult:
        """
        Returns the status of one or all available indices currently running in the node.

        Args:
            descriptor: Filter results for the descriptor (optional)

        Returns:
            UtilResult with index information
        """
        params = []
        if descriptor:
            params.append(descriptor)

        result = rpc_call(self.rpc_object, 'getindexinfo', params)
        return self._handle_rpc_result(result)

    def sign_message_with_priv_key(
            self,
            privkey: str,
            message: str
    ) -> UtilResult:
        """
        Sign a message with the private key of an address.

        Args:
            privkey: The private key to sign the message with
            message: The message to create a signature of

        Returns:
            UtilResult with base64 encoded signature
        """
        result = rpc_call(self.rpc_object, 'signmessagewithprivkey', [privkey, message])
        return self._handle_rpc_result(result)

    def validate_address(self, address: str) -> UtilResult:
        """
        Return information about the given bitcoin address.

        Args:
            address: The bitcoin address to validate

        Returns:
            UtilResult with address validation information
        """
        result = rpc_call(self.rpc_object, 'validateaddress', [address])
        return self._handle_rpc_result(result)

    def verify_message(
            self,
            address: str,
            signature: str,
            message: str
    ) -> UtilResult:
        """
        Verify a signed message.

        Args:
            address: The bitcoin address to use for the signature
            signature: The signature provided by the signer in base64 encoding
            message: The message that was signed

        Returns:
            UtilResult with verification result
        """
        result = rpc_call(self.rpc_object, 'verifymessage', [address, signature, message])
        return self._handle_rpc_result(result)

    def get_structured_address_info(self, address: str) -> AddressInfo:
        """
        Get structured address information with proper typing.

        Args:
            address: The bitcoin address to validate

        Returns:
            Structured address information
        """
        result = self.validate_address(address)

        if not result.success:
            return AddressInfo(is_valid=False)

        data = result.data

        return AddressInfo(
            is_valid=data.get('isvalid', False),
            address=data.get('address'),
            script_pub_key=data.get('scriptPubKey'),
            is_script=data.get('isscript', False),
            is_witness=data.get('iswitness', False),
            witness_version=data.get('witness_version'),
            witness_program=data.get('witness_program')
        )

    def get_fee_estimation(
            self,
            conf_target: int,
            estimate_mode: str = "CONSERVATIVE"
    ) -> FeeEstimation:
        """
        Get structured fee estimation with error handling.

        Args:
            conf_target: Confirmation target in blocks
            estimate_mode: Estimation mode

        Returns:
            Structured fee estimation
        """
        result = self.estimate_smart_fee(conf_target, estimate_mode)

        if not result.success:
            return FeeEstimation(errors=[f"Failed to estimate fee: {result.error}"])

        data = result.data

        if 'errors' in data and data['errors']:
            return FeeEstimation(errors=data['errors'])

        return FeeEstimation(
            feerate=data.get('feerate'),
            blocks=data.get('blocks'),
            errors=data.get('errors', [])
        )

    def create_multisig_with_descriptor(
            self,
            nrequired: int,
            keys: List[str],
            address_type: str = "legacy"
    ) -> Tuple[UtilResult, UtilResult]:
        """
        Create multisig address and get descriptor information in one call.

        Args:
            nrequired: Number of required signatures
            keys: List of public keys
            address_type: Address type

        Returns:
            Tuple of (multisig_result, descriptor_result)
        """
        # Create multisig
        multisig_result = self.create_multisig(nrequired, keys, address_type)

        if not multisig_result.success:
            return multisig_result, UtilResult(success=False, error="Multisig creation failed")

        # Get descriptor info
        descriptor = multisig_result.data.get('descriptor', '')
        descriptor_result = self.get_descriptor_info(descriptor)

        return multisig_result, descriptor_result

    def sign_and_verify_message(
            self,
            privkey: str,
            address: str,
            message: str
    ) -> Tuple[UtilResult, UtilResult]:
        """
        Sign a message and then verify it in one operation.

        Args:
            privkey: Private key for signing
            address: Address for verification
            message: Message to sign and verify

        Returns:
            Tuple of (sign_result, verify_result)
        """
        # Sign the message
        sign_result = self.sign_message_with_priv_key(privkey, message)

        if not sign_result.success:
            return sign_result, UtilResult(success=False, error="Signing failed")

        # Verify the signature
        signature = sign_result.data
        verify_result = self.verify_message(address, signature, message)

        return sign_result, verify_result

    def batch_validate_addresses(self, addresses: List[str]) -> List[AddressInfo]:
        """
        Validate multiple addresses in batch.

        Args:
            addresses: List of addresses to validate

        Returns:
            List of address information
        """
        results = []
        for address in addresses:
            results.append(self.get_structured_address_info(address))
        return results

    def get_optimal_fee_rates(self, conf_targets: List[int] = None) -> Dict[int, FeeEstimation]:
        """
        Get fee rates for multiple confirmation targets.

        Args:
            conf_targets: List of confirmation targets (default: [1, 3, 6, 12, 24])

        Returns:
            Dictionary mapping confirmation targets to fee estimations
        """
        if conf_targets is None:
            conf_targets = [1, 3, 6, 12, 24]

        fee_estimations = {}
        for target in conf_targets:
            fee_estimations[target] = self.get_fee_estimation(target)

        return fee_estimations

    def is_segwit_address(self, address: str) -> bool:
        """
        Check if an address is a SegWit address.

        Args:
            address: The address to check

        Returns:
            True if SegWit address, False otherwise
        """
        address_info = self.get_structured_address_info(address)
        return address_info.is_witness or False

    def get_address_type(self, address: str) -> str:
        """
        Determine the type of address.

        Args:
            address: The address to check

        Returns:
            Address type as string
        """
        address_info = self.get_structured_address_info(address)

        if not address_info.is_valid:
            return "invalid"
        elif address_info.is_witness:
            if address_info.witness_version == 0:
                return "bech32"
            else:
                return f"witness_v{address_info.witness_version}"
        elif address_info.is_script:
            return "p2sh"
        else:
            return "legacy"
