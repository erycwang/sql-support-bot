#!/usr/bin/env python3
"""Check if any traces exist in LangSmith"""

from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

load_dotenv()

from langsmith import Client

client = Client()
project_name = os.getenv("LANGSMITH_PROJECT")

print(f"=== Checking traces in project: {project_name} ===\n")

try:
    # Get runs from the last hour
    runs = list(client.list_runs(
        project_name=project_name,
        start_time=datetime.now() - timedelta(hours=1),
        limit=10
    ))

    if runs:
        print(f"✓ Found {len(runs)} trace(s) in the last hour:\n")
        for i, run in enumerate(runs, 1):
            print(f"{i}. {run.name}")
            print(f"   ID: {run.id}")
            print(f"   Start time: {run.start_time}")
            print(f"   Run type: {run.run_type}")
            print(f"   Status: {run.status}")
            if run.error:
                print(f"   Error: {run.error}")
            print()
    else:
        print("✗ No traces found in the last hour")
        print("\nPossible issues:")
        print("1. Traces are not being sent (check environment variables)")
        print("2. Traces are going to a different project")
        print("3. There's a delay in trace ingestion")
        print("\nTry running: .venv/bin/python test_agent.py")
        print("Then check this script again after 1-2 minutes")

except Exception as e:
    print(f"✗ Error listing runs: {e}")
    print(f"   Error type: {type(e).__name__}")

# List all projects to see what's available
print("\n=== Available projects ===")
try:
    projects = list(client.list_projects(limit=20))
    for proj in projects:
        print(f"- {proj.name}")
        if proj.name == project_name:
            print(f"  ← This is your configured project")
except Exception as e:
    print(f"Error listing projects: {e}")
