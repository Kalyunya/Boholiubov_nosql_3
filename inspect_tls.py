
import socket
import ssl

host = "e45959c4.databases.neo4j.io"
port = 7687

context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

try:
    with socket.create_connection((host, port), timeout=10) as sock:
        with context.wrap_socket(sock, server_hostname=host) as tls:
            cert = tls.getpeercert(binary_form=True)

            print("TLS VERSION:", tls.version())
            print("CERTIFICATE RECEIVED:", bool(cert))

            try:
                from cryptography import x509

                certificate = x509.load_der_x509_certificate(cert)

                print("SUBJECT:", certificate.subject)
                print("ISSUER:", certificate.issuer)

            except ImportError:
                print("Install cryptography to inspect certificate issuer.")

except Exception as error:
    print("ERROR:", repr(error))
