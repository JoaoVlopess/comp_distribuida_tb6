"""Prova mínima de interoperabilidade SOAP 1.1 com WSDL e Zeep."""
from threading import Thread
from wsgiref.simple_server import make_server

from spyne import Application, ServiceBase, Unicode, rpc
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from zeep import Client
from zeep.transports import Transport


class Prototype(ServiceBase):
    @rpc(Unicode, _returns=Unicode)
    def ping(ctx, value):
        return value


def main():
    app = Application([Prototype], "urn:music:prototype", in_protocol=Soap11(validator="lxml"),
                      out_protocol=Soap11())
    with make_server("127.0.0.1", 0, WsgiApplication(app)) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            wsdl = f"http://127.0.0.1:{server.server_port}/?wsdl"
            client = Client(wsdl, transport=Transport(timeout=3, operation_timeout=3))
            assert client.service.ping("Music Service") == "Music Service"
            print("WSDL carregado e ping SOAP 1.1 validado via Zeep.")
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    main()
