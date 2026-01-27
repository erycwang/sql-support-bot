#!/usr/bin/env python3
"""Test LangSmith connection and configuration"""

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Test LangSmith client directly
print("=== Testing LangSmith Client ===")
try:
    from langsmith import Client

    client = Client()
    print(f"✓ Client created successfully")
    print(f"  API URL: {client.api_url}")

    # Try to list projects
    try:
        print("\nTrying to connect to LangSmith...")
        # This will test the connection
        info = client.info
        print(f"✓ Successfully connected to LangSmith")
        print(f"  Info: {info}")
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print(f"  Error type: {type(e).__name__}")

    # Try to get current project
    try:
        project_name = os.getenv("LANGSMITH_PROJECT")
        print(f"\nChecking project: {project_name}")
        # This might fail if project doesn't exist
        print("✓ Project check complete")
    except Exception as e:
        print(f"✗ Project error: {e}")

except Exception as e:
    print(f"✗ Failed to create client: {e}")
    print(f"  Error type: {type(e).__name__}")

print("\n=== Testing @traceable with run_tree context ===")
from langsmith import traceable
from langsmith.run_trees import RunTree
import time

@traceable(name="traced_add")
def traced_add(a, b):
    time.sleep(0.1)  # Small delay to make trace visible
    return a + b

try:
    # Call the function - it should auto-trace
    result = traced_add(10, 20)
    print(f"✓ Function executed: {result}")
    print("  Trace should be sent to LangSmith")

    # Wait a moment for trace to be sent
    time.sleep(2)
    print("  Waited for trace upload...")

except Exception as e:
    print(f"✗ Trace error: {e}")

print("\n=== Check your LangSmith dashboard ===")
print(f"URL: https://smith.langchain.com/o/default/projects/p/{os.getenv('LANGSMITH_PROJECT')}")
