from client.api import ClientApi
import asyncio


async def main():
    client = ClientApi()
    await client.connect("127.0.0.1", 8089)

    # Multiple calls over the same connection
    print("Sending multiple requests...")

    response1 = await client.call("add", 1, 2)
    print(f"1 + 2 = {response1}")

    response2 = await client.call("add", 2, 3)
    print(f"2 + 3 = {response2}")

    response3 = await client.call("hello")
    print(f"hello() = {response3}")

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
