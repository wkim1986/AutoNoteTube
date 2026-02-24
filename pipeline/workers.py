from concurrent.futures import ThreadPoolExecutor
from pipeline import run_single
from config import THREAD_WORKERS


def run_multiple(urls, **kwargs):
    results = []
    with ThreadPoolExecutor(max_workers=THREAD_WORKERS) as exe:
        futures = [exe.submit(run_single, u, **kwargs) for u in urls]
        for f in futures:
            results.append(f.result())
    return results
