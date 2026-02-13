# leman-rpc-python

A high-performance, asynchronous binary RPC framework for Python, inspired by industrial-grade RPC systems

Designed for developers who need extreme performance, low latency, and a lightweight footprint without the complexity and overhead of gRPC.import pydantic


## Why leman-rpc-python?

While gRPC is widely adopted, it comes with significant trade-offs that `leman-rpc-python` addresses:

### The Shortcomings of gRPC
- **HTTP/2 Overhead**: gRPC relies on HTTP/2, which introduces complex framing, HPACK header compression, and flow control mechanisms that often result in higher latency and CPU usage for internal microservices.
- **Rigid IDL**: The mandatory use of Protocol Buffers (`.proto`) adds a heavy build-step and makes dynamic service discovery or rapid prototyping cumbersome.
- **Heavy Dependencies**: gRPC's library stack is massive, leading to longer cold-start times and a larger memory footprint.

### The leman-rpc-python Advantage
- **Ultra-Lightweight Binary Protocol**: Uses a custom 12-byte binary header directly over raw TCP, minimizing serialization and transmission overhead.
- **Zero JSON Parsing**: Powered by [MessagePack](https://msgpack.org/), providing the efficiency of binary serialization with the flexibility of Python types—no `.proto` files required.
- **Async-Native Performance**: Built on top of `asyncio` and optimized with `uvloop` (the fastest event loop for Python), achieving performance levels that rival C++ or Go implementations.
- **Multiplexing Ready**: Includes a built-in `RequestID` in the header, allowing multiple concurrent requests over a single persistent connection.

## Protocol Specification

`leman-rpc-python` uses a standard industrial-grade header format (12 bytes):

| Offset | Field | Type | Description |
| :--- | :--- | :--- | :--- |
| 0-3 | **Magic** | `char[4]` | Protocol identifier: `leman-rpc` |
| 4 | **Version** | `uint8` | Protocol version (current: 1) |
| 5 | **Serial** | `uint8` | Serialization type (1: MessagePack) |
| 6-7 | **Reserved** | - | Reserved for future use (alignment) |
| 8-11 | **ReqID** | `uint32` | Unique ID for request-response matching |
| 12-15 | **Length** | `uint32` | Length of the binary payload |

## Quick Start

### Installation
```bash
uv add msgpack uvloop
```

### Server Example
Define and run a high-performance RPC server in seconds:

```python
from server.api import Server
import asyncio

async def add(a: int, b: int):
    return a + b

if __name__ == "__main__":
    server = Server()
    server.bind("127.0.0.1", 8089)
    server.add_service(add, "add")
    server.run()
```

### Client Example
Communicate efficiently using persistent connections:

```python
from client.api import ClientApi
import asyncio

async def main():
    client = ClientApi()
    await client.connect("127.0.0.1", 8089)
    
    # Send multiple requests over the same connection
    result = await client.call("add", a=10, b=20)
    print(f"Result: {result}")
    
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## Performance Performance
By leveraging `uvloop` and a zero-copy-oriented binary protocol, `leman-rpc-python` is designed to be the fastest RPC implementation available for Python microservices. It is ideal for low-latency internal communication where gRPC's HTTP/2 stack becomes a bottleneck.
