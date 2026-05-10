import asyncio
import time
import httpx
import statistics

API_URL = "http://127.0.0.1:8080/moderate"
NUM_REQUESTS = 10

payload = {
    "text": "Yeh game bahut bakwaas hai, sab chutiye hain",
    "language": "hi-en"
}

async def send_request(client, req_id):
    start_time = time.perf_counter()
    try:
        response = await client.post(API_URL, json=payload, timeout=60.0)
        end_time = time.perf_counter()
        latency = (end_time - start_time) * 1000
        return True, latency, response.json()
    except Exception as e:
        return False, 0, str(e)

async def main():
    print(f"🚀 Starting Stress Test: Firing {NUM_REQUESTS} concurrent requests...")
    start_total = time.perf_counter()

    # Create one connection pool and fire all requests at the exact same time
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=NUM_REQUESTS)) as client:
        tasks = [send_request(client, i) for i in range(NUM_REQUESTS)]
        results = await asyncio.gather(*tasks)

    end_total = time.perf_counter()
    
    # Calculate metrics
    successful = [r for r in results if r[0]]
    latencies = [r[1] for r in successful]
    
    print("\n" + "="*40)
    print("📊 BENCHMARK RESULTS")
    print("="*40)
    print(f"Total Requests Sent : {NUM_REQUESTS}")
    print(f"Successful Requests : {len(successful)} / {NUM_REQUESTS}")
    print(f"Total Wall Time     : {(end_total - start_total):.2f} seconds")
    
    if latencies:
        print(f"Average Latency     : {statistics.mean(latencies):.2f} ms")
        print(f"Min Latency         : {min(latencies):.2f} ms")
        print(f"Max Latency         : {max(latencies):.2f} ms")
        
        print("\n📝 Sample Output (First successful):")
        print(successful[0][2])

if __name__ == "__main__":
    asyncio.run(main())
