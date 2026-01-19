import asyncio
import enum
import traceback
from collections.abc import MutableMapping, Callable, Awaitable
from contextlib import asynccontextmanager, AbstractAsyncContextManager
from dataclasses import dataclass
from typing import Any
from rich import print
from fastapi import FastAPI
from starlette.applications import Starlette


Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]

total_connections = 0


async def handle_lifespan( scope: Scope, receive: Receive, send: Send):
    assert scope["type"] == "lifespan"
    while True:
        message = await receive()
        print(f"Got message: {message}")

        if message["type"] == "lifespan.startup":
            await send({"type": "lifespan.startup.complete"})
        elif message["type"] == "lifespan.shutdown":
            await send({"type": "lifespan.shutdown.complete"})
            break


async def handle_http(scope: Scope, receive: Receive, send:Send):
    assert scope["type"] == "http" #request coming in
    while True:
        print("Waiting for message")
        message = await receive() # receive entire message
        print(f"Got message: {message}")

        if message["type"] == "http.disconnect": # we stop when they disconnect
            return

        if not message["more_body"]: #once they have no messages we send our response
            break
    response_message = { #respond
        "type": "http.response.start",
        "status": 200,
        "headers": [(b"content-type", b"text/plain")],
    }
    print("Sending response message:", response_message)
    await send(response_message)
    response_message = { # hit them with "k"
        "type": "http.response.body",
        "body": b"k",
        "more_body": True,
    }
    print("Sending response message:", response_message)
    await send(response_message)


async def app(scope: Scope, receive: Receive, send: Send) -> None:
    global total_connections
    total_connections +=1
    current_connection = total_connections
    print(f"Beginning connection{current_connection}. Scope: ", scope)
    if scope["type"] == "lifespan":
        await handle_lifespan(scope, receive, send)
    elif scope["type"] == "http":
        await handle_http(scope, receive, send)
    print(f"Ending connection {current_connection}")


def main():
    import uvicorn

    uvicorn.run(
        app,
        port=8000,
        log_level="info",
        use_colors=False
    )

if __name__ =="__main__":
    main()