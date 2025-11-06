from typing import Optional

class RpcObject:
    def __init__(
        self,
        url: str,
        port: int,
        username: str,
        password: str,
        path: Optional[str] = None,
        timeout: Optional[int] = 30
    ) -> None:
        self.path = path
        self.url = url
        self.port = port
        self.username = username
        self.password = password
        self.timeout = timeout

    def get_url(self) -> str:
        return self.url

    def get_port(self) -> int:
        return self.port

    def get_username(self) -> str:
        return self.username

    def get_password(self) -> str:
        return self.password

    def get_timeout(self) -> Optional[int]:
        return self.timeout

    def get_path(self) -> str:
        return self.path

    def set_url(self, url: str):
        self.url = url

    def set_port(self, port: int):
        self.port = port

    def set_username(self, username: str):
        self.username = username

    def set_password(self, password: str):
        self.password = password

    def set_timeout(self, timeout: Optional[int] = 30):
        self.timeout = timeout

    def set_path(self, path: str):
        self.path = path

    def __repr__(self) -> str:
        return f"RpcObject(url={self.url!r}, port={self.port}, username={self.username!r})"
