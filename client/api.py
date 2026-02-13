import asyncio
import msgpack
from schema.data import DataSchema, HEADER_SIZE


class ClientApi:
    def __init__(self):
        self.reader = None
        self.writer = None
        self.request_id_counter = 0

    async def connect(self, host: str, port: int):
        try:
            self.reader, self.writer = await asyncio.open_connection(host, port)
            print(f"Connected to {host}:{port}")
        except Exception as e:
            print(f"Connection error: {e}")
            raise

    async def call(self, function_name: str, *args, **kwargs):
        if self.writer is None:
            raise ValueError("Not connected. Call connect() first.")

        # 1. Prepare request
        self.request_id_counter += 1
        request_id = self.request_id_counter

        schema = DataSchema(function_name, args, kwargs)
        payload = schema.pack_payload()

        # 2. Write header + payload
        header = DataSchema.pack_header(request_id, len(payload))
        self.writer.write(header + payload)
        await self.writer.drain()

        # 3. Read response header
        header_data = await self.reader.readexactly(HEADER_SIZE)
        res_header = DataSchema.unpack_header(header_data)

        if res_header["request_id"] != request_id:
            raise ValueError(
                f"Request ID mismatch: expected {request_id}, got {res_header['request_id']}"
            )

        # 4. Read response payload
        body_data = await self.reader.readexactly(res_header["body_length"])
        return msgpack.unpackb(body_data)

    async def close(self):
        if self.writer:
            self.writer.close()
            try:
                await self.writer.wait_closed()
            except Exception as e:
                raise e
            self.writer = None
            self.reader = None
