import msgpack
import struct

# Protocol Constants (Industrial Standard Style)
MAGIC = b"BRPC"
VERSION = 1
SERIALIZATION_MSGPACK = 1

# Header Format: 4s (Magic) + B (Version) + B (Serialization) + 2x (Reserved) + I (RequestID) + I (BodyLength)
HEADER_FORMAT = "!4sBB2xII"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)


# data schema
class DataSchema:
    def __init__(self, function_name: str, args: list = None, kwargs: dict = None):
        self.function_name = function_name
        self.args = args or []
        self.kwargs = kwargs or {}

    def pack_payload(self) -> bytes:
        return msgpack.packb(
            {
                "function_name": self.function_name,
                "args": self.args,
                "kwargs": self.kwargs,
            }
        )

    @staticmethod
    def pack_header(request_id: int, body_length: int) -> bytes:
        return struct.pack(
            HEADER_FORMAT,
            MAGIC,
            VERSION,
            SERIALIZATION_MSGPACK,
            request_id,
            body_length,
        )

    @staticmethod
    def unpack_header(data: bytes):
        magic, version, serial, request_id, body_length = struct.unpack(
            HEADER_FORMAT, data
        )
        if magic != MAGIC:
            raise ValueError("Invalid Magic Number")
        return {
            "version": version,
            "serialization": serial,
            "request_id": request_id,
            "body_length": body_length,
        }

    @staticmethod
    def unpack_payload(data: bytes) -> dict:
        return msgpack.unpackb(data)
