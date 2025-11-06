import uuid

import requests
import json
from typing import Any, Optional, Tuple, Dict, Union
from dataclasses import dataclass


@dataclass
class RpcResponse:
    """Data class to standardize RPC response format"""
    data: Optional[Dict[str, Any]] = None
    error: Optional[Exception] = None
    status_code: Optional[int] = None


def rpc_call(
        rpc_object: Any,
        method: str,
        params: Optional[Union[list, dict]] = None,
) -> RpcResponse:
    """
    Make an RPC call to a JSON-RPC 1.0 endpoint.

    Args:
        rpc_object: Object containing RPC connection details
        method: RPC method name to call
        params: Optional parameters for the RPC method (list or dict)

    Returns:
        RpcResponse: Object containing response data, error, and status code
    """
    if params is None:
        params = []

    # Build URL with proper formatting
    base_url = f"http://{rpc_object.url}:{rpc_object.port}"

    if hasattr(rpc_object, 'path') and rpc_object.path:
        url = f"{base_url}/{rpc_object.path.lstrip('/')}"
    else:
        url = base_url

    payload = {
        "jsonrpc": "1.0",
        "id": str(uuid.uuid4()),
        "method": method,
        "params": params
    }

    headers = {
        'content-type': 'application/json',  # Fixed content type
    }

    try:
        response = requests.post(
            url,
            auth=(rpc_object.username, rpc_object.password),
            json=payload,  # Use json parameter instead of data=json.dumps()
            headers=headers,
            timeout=rpc_object.timeout
        )
        response.raise_for_status()

        return RpcResponse(
            data=response.json(),
            status_code=response.status_code
        )

    except requests.exceptions.Timeout:
        error_msg = f"RPC call timed out after {rpc_object.timeout} seconds"
        return RpcResponse(error=Exception(error_msg), status_code=408)

    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP error occurred: {e}"
        status_code = e.response.status_code if e.response else 500
        return RpcResponse(error=Exception(error_msg), status_code=status_code)

    except requests.exceptions.ConnectionError as e:
        error_msg = f"Connection error: {e}"
        return RpcResponse(error=Exception(error_msg), status_code=503)

    except requests.exceptions.RequestException as e:
        error_msg = f"Request error: {e}"
        return RpcResponse(error=Exception(error_msg), status_code=500)

    except json.JSONDecodeError as e:
        error_msg = f"Invalid JSON response: {e}"
        return RpcResponse(error=Exception(error_msg), status_code=422)

    except Exception as e:
        error_msg = f"Unexpected error: {e}"
        return RpcResponse(error=Exception(error_msg), status_code=500)
