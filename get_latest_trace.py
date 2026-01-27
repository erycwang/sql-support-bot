#!/usr/bin/env python3
"""Get the most recent trace details"""

from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

load_dotenv()

from langsmith import Client

client = Client()
project_name = os.getenv("LANGSMITH_PROJECT")

# Get the most recent run
runs = list(client.list_runs(
    project_name=project_name,
    start_time=datetime.now() - timedelta(minutes=5),
    limit=1
))

if runs:
    latest_run = runs[0]
    print(f"=== Latest Trace ===")
    print(f"Name: {latest_run.name}")
    print(f"Type: {latest_run.run_type}")
    print(f"Time: {latest_run.start_time}")
    print(f"\nDirect URL:")
    print(f"https://smith.langchain.com/public/{latest_run.id}/r")
    print(f"\nOr navigate to:")
    print(f"https://smith.langchain.com → Projects → sql-support-bot")
    print(f"\nLook for traces with these names:")

    # Get all runs from the last minute to show the trace tree
    all_runs = list(client.list_runs(
        project_name=project_name,
        start_time=datetime.now() - timedelta(minutes=1),
        limit=50
    ))

    unique_names = set(run.name for run in all_runs)
    for name in sorted(unique_names):
        print(f"  - {name}")
else:
    print("No recent traces found")
