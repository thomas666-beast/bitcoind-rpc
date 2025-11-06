from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from base.RpcClient import rpc_call, RpcResponse


@dataclass
class WalletResult:
    """Enhanced result container for Wallet methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None
    txid: Optional[str] = None
    address: Optional[str] = None
    amount: Optional[float] = None


@dataclass
class WalletBalance:
    """Structured wallet balance information"""
    total: float
    confirmed: float
    unconfirmed: float
    immature: float
    watchonly: float


@dataclass
class TransactionSummary:
    """Summary of transaction information"""
    txid: str
    amount: float
    fee: Optional[float]
    confirmations: int
    category: str
    address: Optional[str]
    time: int


class Wallet:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> WalletResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return WalletResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            txid = None
            address = None
            amount = None

            if isinstance(result.data, dict):
                txid = result.data.get('txid')
                address = result.data.get('address')
                amount = result.data.get('amount')
            elif isinstance(result.data, str):
                if len(result.data) == 64:
                    txid = result.data
                elif result.data.startswith(('1', '3', 'bc1')):
                    address = result.data

            return WalletResult(
                success=True,
                data=result.data,
                txid=txid,
                address=address,
                amount=amount,
                status_code=result.status_code
            )

    # Original methods - all preserved with enhanced return types

    def abandon_transaction(self, txid: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'abandontransaction', [txid])
        return self._handle_rpc_result(result)

    def abort_rescan(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'abortrescan')
        return self._handle_rpc_result(result)

    def add_multisig_address(
            self,
            nrequired: int,
            keys: List[str],
            label: str = "",
            address_type: str = ""
    ) -> WalletResult:
        params = [nrequired, keys]
        if label:
            params.append(label)
        if address_type:
            params.append(address_type)
        result = rpc_call(self.rpc_object, 'addmultisigaddress', params)
        return self._handle_rpc_result(result)

    def backup_wallet(self, destination: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'backupwallet', [destination])
        return self._handle_rpc_result(result)

    def bump_fee(self, txid: str, options: Optional[Dict[str, Any]] = None) -> WalletResult:
        params = [txid]
        if options:
            params.append(options)
        result = rpc_call(self.rpc_object, 'bumpfee', params)
        return self._handle_rpc_result(result)

    def create_wallet(
            self,
            wallet_name: str,
            disable_private_keys: bool = False,
            blank: bool = False,
            passphrase: str = "",
            avoid_reuse: bool = False,
            descriptors: bool = False,
            load_on_startup: bool = True
    ) -> WalletResult:
        params = [wallet_name, disable_private_keys, blank, passphrase, avoid_reuse]
        if descriptors:
            params.append(descriptors)
        if load_on_startup is not None:
            params.append(load_on_startup)
        result = rpc_call(self.rpc_object, 'createwallet', params)
        return self._handle_rpc_result(result)

    def dump_priv_key(self, address: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'dumpprivkey', [address])
        return self._handle_rpc_result(result)

    def dump_wallet(self, filename: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'dumpwallet', [filename])
        return self._handle_rpc_result(result)

    def encrypt_wallet(self, passphrase: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'encryptwallet', [passphrase])
        return self._handle_rpc_result(result)

    def get_addresses_by_label(self, label: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getaddressesbylabel', [label])
        return self._handle_rpc_result(result)

    def get_address_info(self, address: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getaddressinfo', [address])
        return self._handle_rpc_result(result)

    def get_balance(
            self,
            dummy: str = "*",
            minconf: int = 0,
            include_watchonly: bool = True,
            avoid_reuse: bool = False
    ) -> WalletResult:
        params = [dummy, minconf, include_watchonly, avoid_reuse]
        result = rpc_call(self.rpc_object, 'getbalance', params)
        return self._handle_rpc_result(result)

    def get_balances(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getbalances')
        return self._handle_rpc_result(result)

    def get_new_address(self, label: str = "", address_type: str = "") -> WalletResult:
        params = []
        if label:
            params.append(label)
        if address_type:
            params.append(address_type)
        result = rpc_call(self.rpc_object, 'getnewaddress', params)
        return self._handle_rpc_result(result)

    def get_raw_change_address(self, address_type: str = "") -> WalletResult:
        params = []
        if address_type:
            params.append(address_type)
        result = rpc_call(self.rpc_object, 'getrawchangeaddress', params)
        return self._handle_rpc_result(result)

    def get_received_by_address(self, address: str, minconf: int = 1) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getreceivedbyaddress', [address, minconf])
        return self._handle_rpc_result(result)

    def get_received_by_label(self, label: str, minconf: int = 1) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getreceivedbylabel', [label, minconf])
        return self._handle_rpc_result(result)

    def get_transaction(
            self,
            txid: str,
            include_watchonly: bool = False,
            verbose: bool = True
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'gettransaction', [txid, include_watchonly, verbose])
        return self._handle_rpc_result(result)

    def get_unconfirmed_balance(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getunconfirmedbalance')
        return self._handle_rpc_result(result)

    def get_wallet_info(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'getwalletinfo')
        return self._handle_rpc_result(result)

    def import_address(
            self,
            address: str,
            label: str = "",
            rescan: bool = True,
            p2sh: bool = False
    ) -> WalletResult:
        params = [address, label, rescan]
        if p2sh:
            params.append(p2sh)
        result = rpc_call(self.rpc_object, 'importaddress', params)
        return self._handle_rpc_result(result)

    def import_descriptors(self, requests: List[Dict[str, Any]]) -> WalletResult:
        result = rpc_call(self.rpc_object, 'importdescriptors', [requests])
        return self._handle_rpc_result(result)

    def import_multi(
            self,
            requests: List[Dict[str, Any]],
            options: Optional[Dict[str, Any]] = None
    ) -> WalletResult:
        params = [requests]
        if options:
            params.append(options)
        result = rpc_call(self.rpc_object, 'importmulti', params)
        return self._handle_rpc_result(result)

    def import_priv_key(
            self,
            privkey: str,
            label: str = "",
            rescan: bool = True
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'importprivkey', [privkey, label, rescan])
        return self._handle_rpc_result(result)

    def import_pruned_funds(self, rawtransaction: str, txoutproof: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'importprunedfunds', [rawtransaction, txoutproof])
        return self._handle_rpc_result(result)

    def import_pubkey(
            self,
            pubkey: str,
            label: str = "",
            rescan: bool = True
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'importpubkey', [pubkey, label, rescan])
        return self._handle_rpc_result(result)

    def import_wallet(self, filename: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'importwallet', [filename])
        return self._handle_rpc_result(result)

    def key_pool_refill(self, newsize: int = 100) -> WalletResult:
        result = rpc_call(self.rpc_object, 'keypoolrefill', [newsize])
        return self._handle_rpc_result(result)

    def list_address_groupings(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listaddressgroupings')
        return self._handle_rpc_result(result)

    def list_labels(self, purpose: str = "") -> WalletResult:
        params = []
        if purpose:
            params.append(purpose)
        result = rpc_call(self.rpc_object, 'listlabels', params)
        return self._handle_rpc_result(result)

    def list_lock_unspent(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listlockunspent')
        return self._handle_rpc_result(result)

    def list_received_by_address(
            self,
            minconf: int = 1,
            include_empty: bool = False,
            include_watchonly: bool = False,
            address_filter: str = ""
    ) -> WalletResult:
        params = [minconf, include_empty, include_watchonly]
        if address_filter:
            params.append(address_filter)
        result = rpc_call(self.rpc_object, 'listreceivedbyaddress', params)
        return self._handle_rpc_result(result)

    def list_received_by_label(
            self,
            minconf: int = 1,
            include_empty: bool = False,
            include_watchonly: bool = False
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listreceivedbylabel', [minconf, include_empty, include_watchonly])
        return self._handle_rpc_result(result)

    def list_since_block(
            self,
            blockhash: str = "",
            target_confirmations: int = 1,
            include_watchonly: bool = False,
            include_removed: bool = False
    ) -> WalletResult:
        params = [blockhash, target_confirmations, include_watchonly, include_removed]
        result = rpc_call(self.rpc_object, 'listsinceblock', params)
        return self._handle_rpc_result(result)

    def list_transactions(
            self,
            label: str = "*",
            count: int = 10,
            skip: int = 0,
            include_watchonly: bool = False
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listtransactions', [label, count, skip, include_watchonly])
        return self._handle_rpc_result(result)

    def list_unspent(
            self,
            minconf: int = 1,
            maxconf: int = 9999999,
            addresses: Optional[List[str]] = None,
            include_unsafe: bool = True,
            query_options: Optional[Dict[str, Any]] = None
    ) -> WalletResult:
        params = [minconf, maxconf]
        if addresses:
            params.append(addresses)
        params.append(include_unsafe)
        if query_options:
            params.append(query_options)
        result = rpc_call(self.rpc_object, 'listunspent', params)
        return self._handle_rpc_result(result)

    def list_wallet_dir(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listwalletdir')
        return self._handle_rpc_result(result)

    def list_wallets(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'listwallets')
        return self._handle_rpc_result(result)

    def load_wallet(self, filename: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'loadwallet', [filename])
        return self._handle_rpc_result(result)

    def lock_unspent(
            self,
            unlock: bool,
            transactions: Optional[List[Dict[str, Any]]] = None
    ) -> WalletResult:
        params = [unlock]
        if transactions:
            params.append(transactions)
        result = rpc_call(self.rpc_object, 'lockunspent', params)
        return self._handle_rpc_result(result)

    def psbt_bump_fee(self, txid: str, options: Optional[Dict[str, Any]] = None) -> WalletResult:
        params = [txid]
        if options:
            params.append(options)
        result = rpc_call(self.rpc_object, 'psbtbumpfee', params)
        return self._handle_rpc_result(result)

    def remove_pruned_funds(self, txid: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'removeprunedfunds', [txid])
        return self._handle_rpc_result(result)

    def rescan_blockchain(
            self,
            start_height: int = 0,
            stop_height: Optional[int] = None
    ) -> WalletResult:
        params = [start_height]
        if stop_height is not None:
            params.append(stop_height)
        result = rpc_call(self.rpc_object, 'rescanblockchain', params)
        return self._handle_rpc_result(result)

    def send(
            self,
            outputs: List[Dict[str, Any]],
            conf_target: int = 6,
            estimate_mode: str = "UNSET",
            fee_rate: Optional[float] = None
    ) -> WalletResult:
        params = [outputs, conf_target, estimate_mode]
        if fee_rate is not None:
            params.append(fee_rate)
        result = rpc_call(self.rpc_object, 'send', params)
        return self._handle_rpc_result(result)

    def send_many(
            self,
            outputs: Dict[str, float],
            minconf: int = 1,
            comment: str = "",
            subtractfeefrom: Optional[List[str]] = None,
            replaceable: bool = False,
            conf_target: int = 6,
            estimate_mode: str = "UNSET",
            fee_rate: Optional[float] = None
    ) -> WalletResult:
        params = [outputs, minconf, comment]
        if subtractfeefrom:
            params.append(subtractfeefrom)
        params.append(replaceable)
        params.append(conf_target)
        params.append(estimate_mode)
        if fee_rate is not None:
            params.append(fee_rate)
        result = rpc_call(self.rpc_object, 'sendmany', params)
        return self._handle_rpc_result(result)

    def send_to_address(
            self,
            address: str,
            amount: float,
            comment: str = "",
            comment_to: str = "",
            subtractfeefromamount: bool = False,
            replaceable: bool = False,
            conf_target: int = 6,
            estimate_mode: str = "UNSET",
            fee_rate: Optional[float] = None
    ) -> WalletResult:
        params = [address, amount, comment, comment_to, subtractfeefromamount, replaceable, conf_target, estimate_mode]
        if fee_rate is not None:
            params.append(fee_rate)
        result = rpc_call(self.rpc_object, 'sendtoaddress', params)
        return self._handle_rpc_result(result)

    def set_hd_seed(self, newkeypool: bool = True, seed: str = "") -> WalletResult:
        params = [newkeypool]
        if seed:
            params.append(seed)
        result = rpc_call(self.rpc_object, 'sethdseed', params)
        return self._handle_rpc_result(result)

    def set_label(self, address: str, label: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'setlabel', [address, label])
        return self._handle_rpc_result(result)

    def set_tx_fee(self, amount: float) -> WalletResult:
        result = rpc_call(self.rpc_object, 'settxfee', [amount])
        return self._handle_rpc_result(result)

    def set_wallet_flag(self, flag: str, value: bool) -> WalletResult:
        result = rpc_call(self.rpc_object, 'setwalletflag', [flag, value])
        return self._handle_rpc_result(result)

    def sign_message(self, address: str, message: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'signmessage', [address, message])
        return self._handle_rpc_result(result)

    def sign_raw_transaction_with_wallet(
            self,
            hexstring: str,
            prevtxs: Optional[List[Dict[str, Any]]] = None,
            sighashtype: str = "ALL"
    ) -> WalletResult:
        params = [hexstring]
        if prevtxs:
            params.append(prevtxs)
        params.append(sighashtype)
        result = rpc_call(self.rpc_object, 'signrawtransactionwithwallet', params)
        return self._handle_rpc_result(result)

    def unload_wallet(
            self,
            wallet_name: str = "",
            load_on_startup: Optional[bool] = None
    ) -> WalletResult:
        params = []
        if wallet_name:
            params.append(wallet_name)
        if load_on_startup is not None:
            params.append(load_on_startup)
        result = rpc_call(self.rpc_object, 'unloadwallet', params)
        return self._handle_rpc_result(result)

    def upgrade_wallet(self, version: Optional[int] = None) -> WalletResult:
        params = []
        if version is not None:
            params.append(version)
        result = rpc_call(self.rpc_object, 'upgradewallet', params)
        return self._handle_rpc_result(result)

    def wallet_create_funded_psbt(
            self,
            inputs: List[Dict[str, Any]],
            outputs: List[Dict[str, Any]],
            locktime: int = 0,
            options: Optional[Dict[str, Any]] = None,
            bip32derivs: bool = False
    ) -> WalletResult:
        params = [inputs, outputs, locktime]
        if options:
            params.append(options)
        params.append(bip32derivs)
        result = rpc_call(self.rpc_object, 'walletcreatefundedpsbt', params)
        return self._handle_rpc_result(result)

    def wallet_lock(self) -> WalletResult:
        result = rpc_call(self.rpc_object, 'walletlock')
        return self._handle_rpc_result(result)

    def wallet_passphrase(self, passphrase: str, timeout: int) -> WalletResult:
        result = rpc_call(self.rpc_object, 'walletpassphrase', [passphrase, timeout])

        return self._handle_rpc_result(result)

    def wallet_passphrase_change(self, oldpassphrase: str, newpassphrase: str) -> WalletResult:
        result = rpc_call(self.rpc_object, 'walletpassphrasechange', [oldpassphrase, newpassphrase])

        return self._handle_rpc_result(result)

    def wallet_process_psbt(
            self,
            psbt: str,
            sign: bool = True,
            sighashtype: str = "ALL",
            bip32derivs: bool = False
    ) -> WalletResult:
        result = rpc_call(self.rpc_object, 'walletprocesspsbt', [psbt, sign, sighashtype, bip32derivs])

        return self._handle_rpc_result(result)

    # Additional utility methods

    def get_detailed_balance(self) -> Optional[WalletBalance]:
        """
        Get comprehensive balance breakdown.

        Returns:
            Structured balance information or None if error
        """
        result = self.get_balances()
        if not result.success or not isinstance(result.data, dict):
            return None

        data = result.data
        mine = data.get('mine', {})
        watchonly = data.get('watchonly', {})

        return WalletBalance(
            total=mine.get('trusted', 0.0) + mine.get('untrusted_pending', 0.0) + mine.get('immature', 0.0),
            confirmed=mine.get('trusted', 0.0),
            unconfirmed=mine.get('untrusted_pending', 0.0),
            immature=mine.get('immature', 0.0),
            watchonly=watchonly.get('trusted', 0.0) + watchonly.get('untrusted_pending', 0.0) + watchonly.get(
                'immature', 0.0)
        )

    def get_transaction_summary(self, count: int = 10) -> List[TransactionSummary]:
        """
        Get summarized transaction history.

        Args:
            count: Number of transactions to return

        Returns:
            List of transaction summaries
        """
        result = self.list_transactions("*", count, 0, True)
        if not result.success or not isinstance(result.data, list):
            return []

        summaries = []
        for tx in result.data:
            try:
                summary = TransactionSummary(
                    txid=tx['txid'],
                    amount=tx['amount'],
                    fee=tx.get('fee'),
                    confirmations=tx['confirmations'],
                    category=tx['category'],
                    address=tx.get('address'),
                    time=tx['time']
                )
                summaries.append(summary)
            except (KeyError, TypeError):
                continue

        return summaries

    def create_receiving_address(self, label: str = "", address_type: str = "bech32") -> Optional[str]:
        """
        Create a new receiving address with optional label.

        Args:
            label: Address label
            address_type: Address type (legacy, p2sh-segwit, bech32)

        Returns:
            New address or None if error
        """
        result = self.get_new_address(label, address_type)
        return result.address if result.success else None

    def send_payment(
            self,
            to_address: str,
            amount: float,
            description: str = "",
            subtract_fee: bool = False
    ) -> Optional[str]:
        """
        Send a payment with simplified parameters.

        Args:
            to_address: Destination address
            amount: Amount to send in BTC
            description: Payment description
            subtract_fee: Whether to subtract fee from amount

        Returns:
            Transaction ID or None if error
        """
        result = self.send_to_address(
            address=to_address,
            amount=amount,
            comment=description,
            subtractfeefromamount=subtract_fee
        )
        return result.txid if result.success else None

    def get_address_balance(self, address: str) -> Optional[float]:
        """
        Get balance for a specific address.

        Args:
            address: Bitcoin address

        Returns:
            Balance or None if error
        """
        result = self.get_received_by_address(address)

        return result.data if result.success and isinstance(result.data, (int, float)) else None

    def is_wallet_encrypted(self) -> bool:
        """
        Check if wallet is encrypted.

        Returns:
            True if wallet is encrypted
        """
        result = self.get_wallet_info()
        if result.success and isinstance(result.data, dict):
            return result.data.get('unlocked_until') is not None

        return False

    def get_utxo_count(self) -> int:
        """
        Get number of UTXOs in wallet.

        Returns:
            Number of UTXOs
        """
        result = self.list_unspent()
        if result.success and isinstance(result.data, list):
            return len(result.data)

        return 0

    def get_total_received(self, minconf: int = 1) -> Optional[float]:
        """
        Get total amount ever received by wallet.

        Args:
            minconf: Minimum confirmations

        Returns:
            Total received amount or None if error
        """
        result = self.list_received_by_address(minconf, False, False)
        if not result.success or not isinstance(result.data, list):
            return None

        total = 0.0
        for item in result.data:
            total += item.get('amount', 0.0)

        return total

    def batch_create_addresses(self, count: int, label_prefix: str = "") -> List[str]:
        """
        Create multiple addresses in batch.

        Args:
            count: Number of addresses to create
            label_prefix: Prefix for address labels

        Returns:
            List of created addresses
        """
        addresses = []
        for i in range(count):
            label = f"{label_prefix}_{i + 1}" if label_prefix else ""
            result = self.get_new_address(label)
            if result.success and result.address:
                addresses.append(result.address)
        return addresses

    def validate_addresses(self, addresses: List[str]) -> Dict[str, bool]:
        """
        Validate multiple addresses.

        Args:
            addresses: List of addresses to validate

        Returns:
            Dictionary mapping addresses to validation results
        """
        validation_results = {}
        for address in addresses:
            result = self.get_address_info(address)
            validation_results[address] = (
                    result.success and
                    isinstance(result.data, dict) and
                    result.data.get('isvalid', False)
            )
        return validation_results

    def get_wallet_status(self) -> Dict[str, Any]:
        """
        Get comprehensive wallet status.

        Returns:
            Wallet status information
        """
        status = {
            'loaded': False,
            'encrypted': False,
            'balance': 0.0,
            'transaction_count': 0,
            'utxo_count': 0,
            'address_count': 0
        }

        # Check if wallet is loaded
        wallets_result = self.list_wallets()
        if wallets_result.success and wallets_result.data:
            status['loaded'] = True

        # Get wallet info
        info_result = self.get_wallet_info()
        if info_result.success and isinstance(info_result.data, dict):
            info = info_result.data
            status['encrypted'] = info.get('unlocked_until') is not None
            status['transaction_count'] = info.get('txcount', 0)

        # Get balance
        balance_result = self.get_balance()
        if balance_result.success and isinstance(balance_result.data, (int, float)):
            status['balance'] = balance_result.data

        # Get UTXO count
        status['utxo_count'] = self.get_utxo_count()

        return status

    def estimate_transaction_fee(
            self,
            outputs: Dict[str, float],
            conf_target: int = 6
    ) -> Optional[float]:
        """
        Estimate fee for a transaction.

        Args:
            outputs: Outputs as address:amount pairs
            conf_target: Confirmation target

        Returns:
            Estimated fee or None if error
        """
        # Create a test transaction to estimate fee
        result = self.send_many(
            outputs=outputs,
            minconf=1,
            conf_target=conf_target,
            estimate_mode="UNSET"
        )

        if result.success:
            # If successful, get the transaction details to find the fee
            tx_result = self.get_transaction(result.txid)
            if tx_result.success and isinstance(tx_result.data, dict):
                return tx_result.data.get('fee', 0.0)

        return None


# Example usage:
"""
wallet = Wallet(rpc_object)

# Use original methods with enhanced results
balance_result = wallet.get_balance()
if balance_result.success:
    print(f"Balance: {balance_result.data}")

# Use utility methods
detailed_balance = wallet.get_detailed_balance()
if detailed_balance:
    print(f"Confirmed: {detailed_balance.confirmed}")
    print(f"Unconfirmed: {detailed_balance.unconfirmed}")

# Send payment easily
txid = wallet.send_payment(
    to_address="bc1q...",
    amount=0.001,
    description="Test payment"
)
if txid:
    print(f"Payment sent: {txid}")

# Get wallet status
status = wallet.get_wallet_status()
print(f"Wallet status: {status}")
"""
