import asyncio
import time

import httpx
from fastapi import FastAPI, HTTPException, status

app = FastAPI(
    title="Async External API Demo",
    description="Experiment 9: Async endpoints and concurrent HTTP calls",
    version="1.0.0",
)
BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = httpx.Timeout(10.0, connect=5.0)

async def fetch_json(client: httpx.AsyncClient, path: str) -> dict:
    try:
        response = await client.get(f"{BASE_URL}{path}")
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Upstream request timed out for {path}",
        )
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Upstream returned {exc.response.status_code} for {path}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Could not reach upstream service for {path}",
        )


@app.get("/")
def root():
    return {"message": "Async External API Demo is running"}


@app.get("/demo/blocking")
async def blocking_demo():
    time.sleep(2)
    return {"mode": "blocking", "message": "This blocked the worker for 2 seconds"}


@app.get("/demo/non-blocking")
async def non_blocking_demo():
    await asyncio.sleep(2)
    return {"mode": "non-blocking", "message": "This did not block other requests"}


@app.get("/combined/sequential")
async def combined_sequential():
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        user = await fetch_json(client, "/users/1")
        post = await fetch_json(client, "/posts/1")

    return {
        "mode": "sequential",
        "user": user,
        "post": post,
    }


@app.get("/combined/concurrent")
async def combined_concurrent():
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        user, post = await asyncio.gather(
            fetch_json(client, "/users/1"),
            fetch_json(client, "/posts/1"),
        )

    return {
        "mode": "concurrent",
        "user": user,
        "post": post,
    }


@app.get("/benchmark")
async def benchmark():
    paths = ["/users/1", "/posts/1", "/todos/1"]

    start = time.perf_counter()
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        for path in paths:
            await fetch_json(client, path)
    sequential_seconds = time.perf_counter() - start

    start = time.perf_counter()
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        await asyncio.gather(*(fetch_json(client, path) for path in paths))
    concurrent_seconds = time.perf_counter() - start

    speedup = (
        sequential_seconds / concurrent_seconds
        if concurrent_seconds > 0
        else 0
    )

    return {
        "requests": len(paths),
        "sequential_seconds": round(sequential_seconds, 3),
        "concurrent_seconds": round(concurrent_seconds, 3),
        "speedup": round(speedup, 2),
    }