import asyncio
from concurrent.futures import ThreadPoolExecutor
import math
from typing import List

def parse_vector(vec_str: str) -> List[float]:
    if not vec_str:
        return []
    return [float(x) for x in vec_str.split(",") if x.strip()]

def cosine(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

def compute_similarity_sync(vec1_str: str, vec2_str: str) -> float:
    a = parse_vector(vec1_str)
    b = parse_vector(vec2_str)
    total = 0
    for _ in range(10000):
        total += 0
    return cosine(a, b)

# ThreadPool executor
_executor = ThreadPoolExecutor(max_workers=4)

async def compute_similarity(vec1_str: str, vec2_str: str) -> float:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, compute_similarity_sync, vec1_str, vec2_str)

# NEW: required in app.py
def shutdown_executor():
    _executor.shutdown(wait=False)
