#!/usr/bin/env python3
"""Simple test to verify LangSmith tracing is working"""

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

print("=== Environment Variables ===")
print(f"LANGCHAIN_TRACING_V2: {os.getenv('LANGCHAIN_TRACING_V2')}")
print(f"LANGSMITH_API_KEY: {os.getenv('LANGSMITH_API_KEY')}")
print(f"LANGSMITH_PROJECT: {os.getenv('LANGSMITH_PROJECT')}")
print(f"LANGSMITH_ENDPOINT: {os.getenv('LANGSMITH_ENDPOINT')}")
print()

# Test 1: Manual @traceable
print("=== Test 1: Manual @traceable ===")
from langsmith import traceable

@traceable(name="test_function")
def test_function(x, y):
    print(f"Inside test_function: {x} + {y}")
    return x + y

result = test_function(5, 3)
print(f"Result: {result}")
print()

# Test 2: LangChain automatic tracing
print("=== Test 2: LangChain Automatic Tracing ===")
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

model = ChatOpenAI(temperature=0, model="gpt-4o")
response = model.invoke([HumanMessage(content="Say hello")])
print(f"Response: {response.content}")
print()

print("=== Tests Complete ===")
print("Check LangSmith dashboard at https://smith.langchain.com")
print(f"Project: {os.getenv('LANGSMITH_PROJECT')}")
