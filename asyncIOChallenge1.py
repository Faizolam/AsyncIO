# Phase 3 AsyncIO Challenges
# Test your understanding of Asynchronous I/O concepts

import asyncio
import aiohttp
import aiofiles
import json
import time
import random
import tempfile
import sys
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd

# print("🎯 PHASE 3 ASYNCIO CHALLENGES")
# print("=" * 50)
# print("Complete these challenges to master Async I/O!")

# # Challenge 1: Multi-Source Data Aggregator
# print("\n🔥 CHALLENGE 1: Multi-Source Data Aggregator")
# print("Build a system that fetches data from multiple sources concurrently")

# async def challenge_1():
#     """
#     CHALLENGE: Create a data aggregation system that:
#     1. Simulates fetching data from 5 different APIs concurrently
#     2. Each API has different response times (0.5s to 3s)
#     3. Some APIs might fail randomly (20% failure rate)
#     4. Implement retry logic for failed requests (max 3 retries)
#     5. Combine all successful responses into a single result
#     6. Handle timeouts (max 5 seconds per API call)
    
#     YOUR TASK: Complete the implementation below
#     """
    
#     async def fetch_api_data(api_name: str, delay: float, fail_rate: float = 0.2):
#         """Simulate fetching data from an API"""
#         # TODO: Implement this function with:
#         # - Simulated network delay using asyncio.sleep
#         await asyncio.sleep(delay)
#         # - Random failures based on fail_rate
#         try:
#             async with session.get(api_name) as response:
#                 return await response.json()
#         except Exception as e:
#             print(f"Exception: {e}")
#         # - Return mock data on success
#         # - Raise exception on failure
#     async def main():
#         async with aiohttp.ClientSession() as session:
#             data = await fetch_api_data(session, 'https://restcountries.com/v3.1/name/canada?fields=capital')
#             print(data)
        
    
#     async def fetch_with_retry(api_name: str, delay: float, max_retries: int = 3):
#         """Fetch data with retry logic"""
#         # TODO: Implement retry logic that:
#         # - Tries up to max_retries times
#         # - Waits 1 second between retries
#         # - Returns data on success or None on final failure
#         pass
    
#     async def aggregate_data():
#         """Main aggregation function"""
#         # TODO: Implement the main logic that:
#         # - Defines 5 different APIs with different delays
#         # - Fetches from all APIs concurrently with timeout
#         # - Combines successful results
#         # - Reports statistics (success rate, total time, etc.)
#         pass
    
#     print("🚧 Challenge 1: Implement the multi-source data aggregator")
#     print("💡 Hint: Use asyncio.gather, asyncio.wait_for, and proper error handling")
    
#     # Uncomment to test your implementation
#     # await aggregate_data()

# -----------------------------------------------------------------------------------------------------------
# Solution 1: Multi-Source Data Aggregator
print("\n🔥 CHALLENGE 1: Multi-Source Data Aggregator")
print("A system that fetches data from multiple sources concurrently")

async def fetch_api_data(session, api_name: str, url:str, delay: float, fail_rate: float = 0.2):
        """Fetch data from a real API with simulated delay"""
        await asyncio.sleep(delay) # simulate API response delay
        async with session.get(url) as response:
            if response.status != 200:
                raise Exception(f"{api_name} failed with status {response.status}")
            return await response.json()


async def fetch_with_retry(session, api_name: str, url:str, delay: float=0.5, max_retries: int = 3,timeout=5, backoff_factor:int=2):
    for attempt in range(1, max_retries+1):
        try:
            return await asyncio.wait_for( 
                fetch_api_data(session,api_name, url, delay),
                timeout=timeout
            )
            
        except (asyncio.TimeoutError, Exception) as e:
            print(f"{api_name} attempt {attempt} failed: {e}")
            if attempt == max_retries:
                raise
            # exponential backoff
            backoff_time = delay * (backoff_factor ** (attempt-1))
            await asyncio.sleep(backoff_time )
    raise Exception(f"Max retries exceeded {max_retries}")

async def aggregate_data():
    # async with aiohttp.ClientSession() as session:
        # data = await fetch_with_retry(session, 'https://restcountries.com/v3.1/name/canada?fields=capital', 0.5)
        # print(data)
        apis = {
            "Canada": "https://restcountries.com/v3.1/name/canada?fields=capital",
            "Saudi Arabia": "https://restcountries.com/v3.1/name/saudi%20arabia?fields=capital",
            "Nepal": "https://restcountries.com/v3.1/name/nepal?fields=capital",
            "Palestine": "https://restcountries.com/v3.1/name/palestine?fields=capital",
            "Bangladesh": "https://restcountries.com/v3.1/name/bangladesh?fields=capital",
        }

        start = time.perf_counter()

        async with aiohttp.ClientSession() as session:
            tasks = [
                fetch_with_retry(session, name, url, delay=0.5) for name, url in apis.items()
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        success = {}
        failures = []

        # The built-in zip() function: This function is used to combine elements from multiple iterables (like lists, tuples, or strings) into a single iterable of tuples.
        for name, result in zip(apis.keys(), results):
            # The line `if isinstance(result, Exception) or result is None:` is checking whether the
            # `result` is an instance of the `Exception` class or if it is `None`.
            if isinstance(result, Exception) or result is None:
                failures.append(name)
            else:
                 success[name] = result
                 countries = list(success.keys())
        elapsed = time.perf_counter()-start

        # Print stats
        print("\n📊 Aggregation Results:")
        print(f"Total APIs: {len(apis)}")
        print(f"Success: {len(success)} | Failures: {len(failures)}")
        print(f"Time taken: {elapsed:.2f} seconds\n")
        # print("✅ Successful Data:", success)

        # convert to a flat list of dicts
        rows = []
        for country, info in success.items():
             capitals = info[0]['capital'] # list of capitals
             rows.append({
                "Country":country,
                "Capitals":", ".join(capitals) # join if multiple capitals
             })
        # build dataframe
        df = pd.DataFrame(rows)
        BOLD = '\033[1m'
        END = '\033[0m'

        print(BOLD + "Country Table With Capitals." + END)
        # print(df)
        # pretty-print it as a table in console
        print(df.to_string(index=False))

        if failures:
            print("❌ Failed APIs:", failures)


if __name__ == "__main__":
    asyncio.run(aggregate_data())