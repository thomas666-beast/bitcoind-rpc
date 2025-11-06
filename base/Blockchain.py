from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from base.RpcClient import rpc_call, RpcResponse


@dataclass
class BlockchainResult:
    """Enhanced result container for Blockchain methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None


class Blockchain:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> BlockchainResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return BlockchainResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            return BlockchainResult(
                success=True,
                data=result.data,
                status_code=result.status_code
            )

    def get_best_blockhash(self) -> BlockchainResult:
        """Returns the hash of the best (tip) block in the most-work fully-validated chain."""
        result = rpc_call(self.rpc_object, 'getbestblockhash')
        return self._handle_rpc_result(result)

    def get_block(
            self,
            block_hash: str,
            verbosity: int = 1
    ) -> BlockchainResult:
        """Returns block data for the specified block hash."""
        if verbosity not in [0, 1, 2]:
            return BlockchainResult(
                success=False,
                error="verbosity must be 0, 1, or 2"
            )

        result = rpc_call(self.rpc_object, 'getblock', [block_hash, verbosity])
        return self._handle_rpc_result(result)

    def get_blockchain_info(self) -> BlockchainResult:
        """Returns various state info regarding blockchain processing."""
        result = rpc_call(self.rpc_object, 'getblockchaininfo')
        return self._handle_rpc_result(result)

    def get_block_count(self) -> BlockchainResult:
        """Returns the number of blocks in the best valid block chain."""
        result = rpc_call(self.rpc_object, 'getblockcount')
        return self._handle_rpc_result(result)

    def get_block_hash(self, height: int) -> BlockchainResult:
        """Returns hash of block in best-block-chain at height provided."""
        result = rpc_call(self.rpc_object, 'getblockhash', [height])
        return self._handle_rpc_result(result)

    def get_block_header(
            self,
            block_hash: str,
            verbose: bool = True
    ) -> BlockchainResult:
        """Returns block header data for the specified block hash."""
        result = rpc_call(self.rpc_object, 'getblockheader', [block_hash, verbose])
        return self._handle_rpc_result(result)

    def get_block_stats(
            self,
            hash_or_height: Union[str, int],
            stats: Optional[List[str]] = None
    ) -> BlockchainResult:
        """Compute per block statistics for a given window."""
        params = [hash_or_height]
        if stats:
            params.append(stats)

        result = rpc_call(self.rpc_object, 'getblockstats', params)
        return self._handle_rpc_result(result)

    def get_chain_tips(self) -> BlockchainResult:
        """Return information about all known tips in the block tree."""
        result = rpc_call(self.rpc_object, 'getchaintips')
        return self._handle_rpc_result(result)

    def get_chain_tx_stats(
            self,
            nblocks: Optional[int] = None,
            block_hash: Optional[str] = None
    ) -> BlockchainResult:
        """Compute statistics about the total number and rate of transactions in the chain."""
        params = []
        if nblocks is not None:
            params.append(nblocks)
            if block_hash:
                params.append(block_hash)

        result = rpc_call(self.rpc_object, 'getchaintxstats', params)
        return self._handle_rpc_result(result)

    def get_difficulty(self) -> BlockchainResult:
        """Returns the proof-of-work difficulty as a multiple of the minimum difficulty."""
        result = rpc_call(self.rpc_object, 'getdifficulty')
        return self._handle_rpc_result(result)

    def get_mempool_info(self) -> BlockchainResult:
        """Returns details on the active state of the TX memory pool."""
        result = rpc_call(self.rpc_object, 'getmempoolinfo')
        return self._handle_rpc_result(result)

    def get_raw_mempool(self, verbose: bool = False) -> BlockchainResult:
        """Returns all transaction ids in memory pool."""
        result = rpc_call(self.rpc_object, 'getrawmempool', [verbose])
        return self._handle_rpc_result(result)

    def get_tx_out(
            self,
            txid: str,
            n: int,
            include_mempool: bool = True
    ) -> BlockchainResult:
        """Returns details about an unspent transaction output."""
        result = rpc_call(self.rpc_object, 'gettxout', [txid, n, include_mempool])
        return self._handle_rpc_result(result)

    def get_tx_out_set_info(self) -> BlockchainResult:
        """Returns statistics about the unspent transaction output set."""
        result = rpc_call(self.rpc_object, 'gettxoutsetinfo')
        return self._handle_rpc_result(result)

    def get_block_by_height(self, height: int, verbosity: int = 1) -> BlockchainResult:
        """
        Get block data by height (convenience method).

        Args:
            height: Block height
            verbosity: 0 for hex, 1 for JSON, 2 for JSON with transaction data

        Returns:
            Block data
        """
        # First get the block hash
        hash_result = self.get_block_hash(height)
        if not hash_result.success:
            return hash_result

        # Then get the block data
        return self.get_block(hash_result.data, verbosity)

    def get_latest_blocks(self, count: int = 10) -> BlockchainResult:
        """
        Get the latest N blocks from the chain tip.

        Args:
            count: Number of blocks to retrieve

        Returns:
            List of block data
        """
        # Get current block count
        count_result = self.get_block_count()
        if not count_result.success:
            return count_result

        current_height = count_result.data
        blocks = []

        # Retrieve the last N blocks
        for height in range(current_height, max(current_height - count, 0) - 1, -1):
            block_result = self.get_block_by_height(height)
            if block_result.success:
                blocks.append(block_result.data)
            else:
                return BlockchainResult(
                    success=False,
                    error=f"Failed to get block at height {height}: {block_result.error}"
                )

        return BlockchainResult(success=True, data=blocks)

    def get_transaction_in_block(self, block_hash: str, tx_index: int) -> BlockchainResult:
        """
        Get specific transaction from a block.

        Args:
            block_hash: The block hash
            tx_index: Transaction index in the block

        Returns:
            Transaction data
        """
        # Get block with full transaction data
        block_result = self.get_block(block_hash, 2)
        if not block_result.success:
            return block_result

        block_data = block_result.data
        if 'tx' not in block_data or tx_index >= len(block_data['tx']):
            return BlockchainResult(
                success=False,
                error=f"Transaction index {tx_index} out of range"
            )

        return BlockchainResult(success=True, data=block_data['tx'][tx_index])
