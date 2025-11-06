from typing import Any, Dict, List, Optional, Union, Tuple
from dataclasses import dataclass
from base.RpcClient import rpc_call, RpcResponse


@dataclass
class GenerateResult:
    """Enhanced result container for generation methods"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    status_code: Optional[int] = None
    block_hashes: Optional[List[str]] = None
    block_count: int = 0


@dataclass
class BlockGenerationStats:
    """Statistics for block generation"""
    total_blocks: int
    average_time: float
    total_time: float
    hashes_per_second: float
    first_block_hash: Optional[str] = None
    last_block_hash: Optional[str] = None


class Generating:
    def __init__(self, rpc_object: Any) -> None:
        self.rpc_object = rpc_object

    def _handle_rpc_result(self, result: RpcResponse) -> GenerateResult:
        """Helper method to standardize RPC result handling"""
        if result.error:
            return GenerateResult(
                success=False,
                error=str(result.error),
                status_code=result.status_code
            )
        else:
            # Extract block hashes from different response formats
            block_hashes = None
            block_count = 0

            if isinstance(result.data, list):
                block_hashes = result.data
                block_count = len(result.data)
            elif isinstance(result.data, dict) and 'hash' in result.data:
                block_hashes = [result.data['hash']]
                block_count = 1

            return GenerateResult(
                success=True,
                data=result.data,
                block_hashes=block_hashes,
                block_count=block_count,
                status_code=result.status_code
            )

    def generate_block(
            self,
            output: str,
            transactions: List[str],
            max_tries: int = 1000000
    ) -> GenerateResult:
        """
        Mine a block with a set of ordered transactions immediately to a specified address or descriptor.

        Args:
            output: Address or descriptor to send the generated bitcoin to
            transactions: List of hex strings which are either txids or raw transactions
            max_tries: Maximum number of tries to mine the block

        Returns:
            GenerateResult with block generation details
        """
        if not transactions:
            return GenerateResult(
                success=False,
                error="transactions list cannot be empty"
            )

        if max_tries <= 0:
            return GenerateResult(
                success=False,
                error="max_tries must be greater than 0"
            )

        params = [output, transactions, max_tries]
        result = rpc_call(self.rpc_object, 'generateblock', params)
        return self._handle_rpc_result(result)

    def generate_to_address(
            self,
            nblocks: int,
            address: str,
            max_tries: int = 1000000
    ) -> GenerateResult:
        """
        Mine blocks immediately to a specified address.

        Args:
            nblocks: How many blocks are generated immediately
            address: The address to send the newly generated bitcoin to
            max_tries: How many iterations to try

        Returns:
            GenerateResult with generated block hashes
        """
        if nblocks <= 0:
            return GenerateResult(
                success=False,
                error="nblocks must be greater than 0"
            )

        params = [nblocks, address, max_tries]
        result = rpc_call(self.rpc_object, 'generatetoaddress', params)
        return self._handle_rpc_result(result)

    def generate_to_descriptor(
            self,
            num_blocks: int,
            descriptor: str,
            max_tries: int = 1000000
    ) -> GenerateResult:
        """
        Mine blocks immediately to a specified descriptor.

        Args:
            num_blocks: How many blocks are generated immediately
            descriptor: The descriptor to send the newly generated bitcoin to
            max_tries: How many iterations to try

        Returns:
            GenerateResult with generated block hashes
        """
        if num_blocks <= 0:
            return GenerateResult(
                success=False,
                error="num_blocks must be greater than 0"
            )

        params = [num_blocks, descriptor, max_tries]
        result = rpc_call(self.rpc_object, 'generatetodescriptor', params)
        return self._handle_rpc_result(result)

    def generate(
            self,
            nblocks: int,
            max_tries: int = 1000000
    ) -> GenerateResult:
        """
        Mine blocks immediately to an address in the wallet.

        Args:
            nblocks: How many blocks are generated immediately
            max_tries: How many iterations to try

        Returns:
            GenerateResult with generated block hashes
        """
        if nblocks <= 0:
            return GenerateResult(
                success=False,
                error="nblocks must be greater than 0"
            )

        params = [nblocks, max_tries]
        result = rpc_call(self.rpc_object, 'generate', params)
        return self._handle_rpc_result(result)

    def generate_blocks_with_stats(
            self,
            num_blocks: int,
            output: str,
            output_type: str = "address",
            max_tries: int = 1000000
    ) -> Tuple[GenerateResult, Optional[BlockGenerationStats]]:
        """
        Generate blocks and return detailed statistics about the generation process.

        Args:
            num_blocks: Number of blocks to generate
            output: Address or descriptor to receive coins
            output_type: Either "address" or "descriptor"
            max_tries: Maximum iterations per block

        Returns:
            Tuple of (GenerateResult, BlockGenerationStats)
        """
        import time

        start_time = time.time()
        block_times = []

        if output_type == "address":
            result = self.generate_to_address(num_blocks, output, max_tries)
        elif output_type == "descriptor":
            result = self.generate_to_descriptor(num_blocks, output, max_tries)
        else:
            return GenerateResult(
                success=False,
                error="output_type must be 'address' or 'descriptor'"
            ), None

        end_time = time.time()
        total_time = end_time - start_time

        if result.success and result.block_hashes:
            average_time = total_time / num_blocks if num_blocks > 0 else 0
            hashes_per_second = num_blocks / total_time if total_time > 0 else 0

            stats = BlockGenerationStats(
                total_blocks=num_blocks,
                average_time=average_time,
                total_time=total_time,
                hashes_per_second=hashes_per_second,
                first_block_hash=result.block_hashes[0] if result.block_hashes else None,
                last_block_hash=result.block_hashes[-1] if result.block_hashes else None
            )

            return result, stats
        else:
            return result, None

    def validate_output(self, output: str, output_type: str = "address") -> GenerateResult:
        """
        Validate an output (address or descriptor) before generating blocks.

        Args:
            output: The address or descriptor to validate
            output_type: Either "address" or "descriptor"

        Returns:
            GenerateResult with validation information
        """
        if output_type == "address":
            result = rpc_call(self.rpc_object, 'validateaddress', [output])
        elif output_type == "descriptor":
            result = rpc_call(self.rpc_object, 'getdescriptorinfo', [output])
        else:
            return GenerateResult(
                success=False,
                error="output_type must be 'address' or 'descriptor'"
            )

        return self._handle_rpc_result(result)

    def estimate_generation_time(
            self,
            num_blocks: int,
            network_hash_rate: Optional[float] = None
    ) -> GenerateResult:
        """
        Estimate the time required to generate a given number of blocks.

        Args:
            num_blocks: Number of blocks to generate
            network_hash_rate: Optional network hash rate (if None, fetches current)

        Returns:
            GenerateResult with time estimation
        """
        if num_blocks <= 0:
            return GenerateResult(
                success=False,
                error="num_blocks must be greater than 0"
            )

        # Get current network hashrate if not provided
        if network_hash_rate is None:
            hash_result = rpc_call(self.rpc_object, 'getnetworkhashps', [120])
            if hash_result.error:
                return GenerateResult(
                    success=False,
                    error=f"Failed to get network hashrate: {hash_result.error}"
                )
            network_hash_rate = float(hash_result.data)

        # Get current difficulty
        mining_info = rpc_call(self.rpc_object, 'getmininginfo')
        if mining_info.error:
            return GenerateResult(
                success=False,
                error=f"Failed to get mining info: {mining_info.error}"
            )

        difficulty = float(mining_info.data['difficulty'])

        # Simple estimation: time = (difficulty * 2^32) / hashrate * num_blocks
        single_block_time = (difficulty * 2 ** 32) / network_hash_rate
        total_time = single_block_time * num_blocks

        estimation_data = {
            'num_blocks': num_blocks,
            'network_hash_rate': network_hash_rate,
            'difficulty': difficulty,
            'estimated_time_per_block': single_block_time,
            'estimated_total_time': total_time,
            'estimated_time_per_block_human': f"{single_block_time:.2f} seconds",
            'estimated_total_time_human': f"{total_time:.2f} seconds"
        }

        return GenerateResult(
            success=True,
            data=estimation_data
        )
