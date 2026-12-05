import asyncio
import aiofiles
import aiofiles.os
import time
import tempfile
from pathlib import Path 
import hashlib
import zipfile
import os 
import textwrap
import random
import json
from typing import List, Dict, Any

# Challenge 2: File Processing Pipeline
print("\n🔥 CHALLENGE 2: File Processing Pipeline")
print("Build a concurrent file processing pipeline")

async def challenge_2():
    """
    CHALLENGE: Create a file processing pipeline that:
    1. Creates 10 sample log files with different sizes
    2. Processes all files concurrently with different operations:
       - Count lines, words, and characters
       - Extract error messages (lines containing "ERROR")
       - Calculate file checksums
       - Compress files
    3. Generate a summary report in JSON format
    4. Monitor progress and show completion percentage
    5. Handle files that might be corrupted (simulate with random errors)
    
    YOUR TASK: Complete the implementation below
    """
    
    temp_dir = Path(tempfile.gettempdir()) / "challenge2"
    await aiofiles.os.makedirs(temp_dir, exist_ok=True)
    
    async def create_sample_log_file(file_id: int, size_kb: int):
        """Create a sample log file with realistic content"""
        # TODO: Create log files with:
        file_path = temp_dir/ f"sample_{file_id}.txt"
        print(f"[create] Creating {file_path.name} (~{size_kb} KB)...")
        
        start_time = time.time()

        # - Realistic log entries (timestamps, log levels, messages)
        async with aiofiles.open(file_path, 'w') as f:
            #-Generate log entries to reach desired size with Random ERROR entries (10% of lines)
            # base lines; use dedent to remove leading whitespace
            base_lines = textwrap.dedent(f"""\
            2025-10-22T12:00:01Z INFO Service started successfully.
            2025-10-22T12:01:12Z INFO User login succeeded for user123.
            2025-10-22T12:03:45Z ERROR Failed to connect to database.
            2025-10-22T12:05:09Z WARNING Disk space running low.
            2025-10-22T12:07:33Z INFO Scheduled job completed.
            2025-10-22T12:10:11Z ERROR Timeout occurred while calling external API.
            2025-10-22T12:12:52Z DEBUG Cache refreshed with 1024 entries."""
            )

             # We'll generate lines and randomly insert ERROR lines about 10% of the time.
            # Write lines until approximate size reached.
            target_bytes = size_kb*1024
            written = 0
            line_index = 0
            async with aiofiles.open(file_path, mode="w") as f:
                while written < target_bytes:
                    # randomly decide whether to produce an ERROR line (10% probability)
                    if random.random() < 0.10:
                        line = f"2025-10-22T12:{line_index:02d}:00Z ERROR Simulated error number {line_index}\n"
                    else:
                        line = base_lines.strip().splitlines()[line_index % len(base_lines.strip().splitlines())] + f" - Line {line_index}\n"
                    await f.write(line)
                    written += len(line.encode("utf-8"))
                    line_index += 1

        duration = time.time() - start_time
        actual_size = (await aiofiles.os.stat(file_path)).st_size
        print(f"{file_path.name}: {actual_size} bytes in {duration:.2f}s")
        return file_path
    
    async def _compress_file_sync(src:Path, dst_zip: Path):
        """Synchronous zip helper to run in a thread (to avoid blocking event loop)."""
        with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(src, arcname=os.path.basename(src))       


    
    async def process_file(file_path: Path, operation: str,  results_queue: asyncio.Queue):
        """
        Perform operation on file_path and put a result dict into results_queue.
        - 'count' => counts lines/words/chars
        - 'errors' => extracts lines with "ERROR"
        - 'checksum' => md5 checksum
        - 'compress' => creates a zip alongside the file
        All exceptions are caught and reported in the result.
        """

        # TODO: Implement different processing operations:
        start_time = time.time()
        result: Dict[str, Any] = {
            "file":str(file_path),
            "operation": operation,
            "status":None,
            "result":None,
            "duration":None,
            "error":None
        }

        try:
            # Simulate occasional corruption (5% chance)
            if random.random() < 0.05:
                raise IOError("Simulated file corruption")
            
            if operation == 'count':
                print(f"Analyzing {file_path.name}...")
                line_count=0
                word_count=0
                char_count=0

                async with aiofiles.open(file_path, 'r') as f:
                    async for line in f:
                        line_count +=1
                        word_count += len(line.split())
                        char_count += len(line)

                result["result"] = {"lines":line_count, "words":word_count, "chars":char_count}
                result["status"] = "done"
                
                # print(f"📊 {file_path.name} : {line_count} lines, {word_count} words, {char_count} characters, ({duration:.2f}s) ")

            # - "errors": Extract lines containing "ERROR"
            if operation == 'errors':
                # errors: List[str] = []
                print(f"Analyzing Errors in {file_path.name}...")

                async with aiofiles.open(file_path, 'r') as f:
                    errors: List[str] = [line.lower().rstrip("\n") async for line in f if "error" in line]
                    duration = time.time() - start_time
                    result["result"] = {"errors": errors, "count": len(errors)}
                    result["status"] = "done"


                # A checksum, in the context of Python, refers to a value calculated from a block of data or a file using a specific algorithm to detect errors or verify integrity. Python provides tools and libraries to generate and work with checksums.
                # Purpose of Checksums:
                # Data Integrity Verification: Checksums are used to determine if data has been altered during transmission or storage. If the calculated checksum of received data matches the original checksum, it suggests the data is intact.
                # Error Detection: They help identify if errors have occurred due to noise, corruption, or malicious tampering.
            # - "checksum": Calculate MD5 checksum
            elif  operation == 'checksum':
                print(f"Calculating Checksum in {file_path.name}...")

                md5_hash = hashlib.md5()

                async with aiofiles.open(file_path, 'rb') as f:
                    # Read the file in chunks to handle large files efficiently
                    while True:
                        chunk = await f.read(4096)
                        if not chunk:
                            break
                        md5_hash.update(chunk)
                    result["result"] = {"md5": md5_hash.hexdigest()}
                    result["status"] = "done"

            # - "compress": Compress the file
            elif operation == 'compress':
                zip_path = file_path.with_suffix(file_path.suffix + ".zip")
                 # run synchronous Zip creation in a thread to avoid blocking
                await asyncio.to_thread(_compress_file_sync, file_path, zip_path)
                result["result"] = {"zip": zip_path.name, "zip_path": str(zip_path)}
                result["status"] = "done"
            
            else:
                result["status"] = "unknown_operation"
                result["error"] = f"operation {operation} not supported"
        
        except Exception as exc:
            result["status"] = "error"
            result["error"] = str(exc)
        
        result["duration"] = round(time.time() - start_time, 4)

        # Put result into the queue for the monitor to consume
        await results_queue.put(result)

            
            

    
    async def monitor_progress(total_tasks: int, results_queue) -> List[Dict[str, Any]]:
        """
        Reads results from results_queue, prints progress, and collects results into a list.
        Stops when it has received total_tasks results.
        Returns the list of results (useful for summary).
        """
        # TODO: Monitor progress and show percentage completion
        # Use asyncio.Queue to receive progress updates
        collected: List[Dict[str, Any]] = []
        completed=0
        print(f"[monitor] Waiting for {total_tasks} task results...")

        while completed < total_tasks:
            message = await results_queue.get()
            collected.append(message)
            completed +=1
            pct = (completed / total_tasks) * 100
            status = message.get("status")
            print(f"[monitor] {completed}/{total_tasks} => {pct:.1f}% file={message.get('file')} op={message.get('operaion')} status={status} ")
        print(f"[Monitor] All task reported in.")
        return collected
    
    # # convet Path into str at any level obj, if summary is nested json obj
    # def convert_paths(obj):
    #     if isinstance(obj, dict):
    #         return {k: convert_paths(v) for k,v in obj.items()}
    #     elif isinstance(obj, list):
    #         return [convert_paths(i) for i in obj]
    #     elif isinstance(obj, Path):
    #         return str(obj)
    #     else:
    #         return obj
    
    async def run_pipeline():
        """Main pipeline orchestrator"""
        """
        Orchestrates:
        - Create sample files concurrently
        - Process all files with all operations concurrently
        - Monitor progress
        - Generate final report
        - (optionally) Clean up temporary files
        """
        # TODO: Implement the complete pipeline:
        # choose sizes for 10 files (KB)
        sizes = [20, 30, 40, 50, 60, 70, 80, 90, 25, 35]
        # create files concurrently
        create_tasks=[asyncio.create_task(create_sample_log_file(i+1, sizes[i])) for i in range(len(sizes))]
        created_files: List[Path] = await asyncio.gather(*create_tasks)

        # prepare operations
        operations = ["count", "errors", "checksum", "compress"]
        total_tasks = len(create_tasks) * len(operations)
        results_queue: asyncio.Queue = asyncio.Queue()

        # start monitor (it will return collected results when done)
        monitor_task = asyncio.create_task(monitor_progress(total_tasks, results_queue))

        # start processing tasks (each task will push one message to the queue)
        process_tasks = []
        for path in created_files:
            for oper in operations:
                process_tasks.append(asyncio.create_task(process_file(path, oper, results_queue)))

        # wait for processing to finish
        await asyncio.gather(*process_tasks)


        # wait for monitor to collect all results and return them
        collected_results = await monitor_task

        # generate summary JSON and write asynchronously
        summary = {
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "temp_dir": str(temp_dir),
            "files": [p.name for p in created_files],
            "total_tasks": total_tasks,
            "results": collected_results,
        }

        # print(summary)
        # summary = convert_paths(summary)

        # summary = {k: str(v) if isinstance(v, Path) else v for k,v in summary.items()}

        summary_path = temp_dir / "summary.json"
        async with aiofiles.open(summary_path, "w") as sf:
            await sf.write(json.dumps(summary, indent=2))
        
        print(f"[run] Summary written to {summary_path}")

        return summary_path

    
    print("🚧 Challenge 2: Implement the file processing pipeline")
    print("💡 Hint: Use aiofiles, asyncio.Queue for progress tracking")
    
    # Run the pipeline and print summary path
    summary_file = await run_pipeline()
    print(f"Done. Summary saved at: {summary_file}")
    # Uncomment to test your implementation
    # await run_pipeline()

if __name__ == "__main__":
    import sys
#     asyncio.run(create_sample_log_file(1,50))
    # set a deterministic random seed for reproducibility if desired
    random.seed(0)

    try:
        asyncio.run(challenge_2())
    except KeyboardInterrupt:
        print("Interrupted by user")
        sys.exit(1)