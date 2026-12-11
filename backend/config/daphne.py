"""Supply the WebSocket scheme omitted by Daphne 4.2.3."""

from daphne import cli, server  # type: ignore[import-untyped]
from twisted.internet.interfaces import ISSLTransport


class TLSAwareServer(server.Server):
    def create_application(self, protocol, scope):
        if scope["type"] == "websocket":
            # Use the same transport adapter Twisted uses for HTTP isSecure().
            scope["scheme"] = "wss" if ISSLTransport(protocol.transport, None) is not None else "ws"
        return super().create_application(protocol, scope)


class CommandLineInterface(cli.CommandLineInterface):
    server_class = TLSAwareServer


if __name__ == "__main__":
    CommandLineInterface.entrypoint()
