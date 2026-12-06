
import socket
import ssl
import certifi

host = "e45959c4.databases.neo4j.io"
port = 7687

print("CA bundle:", certifi.where())

context = ssl.create_default_context(
    cafile=certifi.where()
)

try:
    with socket.create_connection((host, port), timeout=10) as sock:
        with context.wrap_socket(sock, server_hostname=host) as tls:
            print("SSL VERIFICATION: SUCCESS")
            print("TLS VERSION:", tls.version())
            print("CERTIFICATE:", tls.getpeercert()["subject"])

except Exception as error:
    print("SSL VERIFICATION: FAILED")
    print(type(error).__name__, str(error))
