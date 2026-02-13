import asyncio
import msgpack
from schema.data import DataSchema, HEADER_SIZE


# server api
class Server:
    def __init__(self):
        self.services = {}

    def bind(self, host: str, port: int):
        self.host = host
        self.port = port

    def add_service(self, function: callable, name: str):
        self.services[name] = function
        print(f"Service {name} added")

    async def handle_client(self, reader, writer):
        addr = writer.get_extra_info("peername")
        print(f"Connected by {addr}")
        try:
            while True:
                # 1. Read standard header
                header_data = await reader.readexactly(HEADER_SIZE)
                if not header_data:
                    break

                header = DataSchema.unpack_header(header_data)
                request_id = header["request_id"]
                body_length = header["body_length"]

                # 2. Read body payload
                body_data = await reader.readexactly(body_length)
                if not body_data:
                    break

                request = DataSchema.unpack_payload(body_data)
                func_name = request.get("function_name")
                function = self.services.get(func_name)

                if function:
                    args = request.get("args", [])
                    kwargs = request.get("kwargs", {})
                    if asyncio.iscoroutinefunction(function):
                        result = await function(*args, **kwargs)
                    else:
                        result = function(*args, **kwargs)
                    response_payload = msgpack.packb(result)
                else:
                    response_payload = msgpack.packb("Function not found")

                # 3. Write response (Header + Payload)
                response_header = DataSchema.pack_header(
                    request_id, len(response_payload)
                )
                writer.write(response_header + response_payload)
                await writer.drain()
        except asyncio.IncompleteReadError:
            pass
        except Exception as e:
            print(f"Error handling client {addr}: {e}")
        finally:
            print(f"Closing connection from {addr}")
            writer.close()
            try:
                await writer.wait_closed()
            except Exception as e:
                raise e

    def run(self):
        try:
            import uvloop

            asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
        except ImportError:
            pass

        async def main():
            server = await asyncio.start_server(
                self.handle_client, self.host, self.port
            )
            addr = server.sockets[0].getsockname()
            print(f"Server is running on {addr}")
            async with server:
                await server.serve_forever()

        asyncio.run(main())
