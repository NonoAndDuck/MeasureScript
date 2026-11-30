import socket


class Instrument:

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.settimeout(None)
        self.s.connect((self.host, self.port))

    def write(self, cmd: str) -> None:
        self.s.sendall(str.encode(cmd + '\n'))

    def read(self) -> str:
        received = []
        while received == []:
            rec = self.s.recv(1024)
            if rec != b'\n':
                received.append(rec)
        return b''.join(received).decode('utf-8')

    def read_raw(self, chunk_size) -> bytes:
        return self.s.recv(1024)

    def close(self) -> None:
        self.s.close()

    def query(self, cmd: str) -> str:
        self.write(cmd)
        return self.read()

    #Addition to handle reading a lots of data
    def readLarge(self) -> str:
        received = []
        toreceive = 200008
        while toreceive > 0:
            rec = self.s.recv(min(toreceive, 1024))
            received.append(rec)
            toreceive -= len(rec)
        return b''.join(received)
    def queryLarge(self, cmd: str) -> str:
        self.write(cmd)
        return self.readLarge()
