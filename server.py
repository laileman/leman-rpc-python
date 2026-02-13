from server.api import Server


async def hello():
    return "Hello from leman-rpc-python!"


async def add(a: int, b: int):
    return a + b


if __name__ == "__main__":
    server = Server()
    server.bind("127.0.0.1", 8089)
    server.add_service(hello, "hello")
    server.add_service(add, "add")
    server.run()
