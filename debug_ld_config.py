"""Debug script to investigate LaunchDarkly AI config issues."""
import os
from dotenv import load_dotenv

load_dotenv()

import ldclient
from ldclient import Context
from ldclient.config import Config as LDConfig
from ldai.client import LDAIClient
from ldai.models import AICompletionConfigDefault, ModelConfig, LDMessage

print("=== LaunchDarkly AI Config Debug ===\n")

ld_sdk_key = os.getenv("LD_SDK_KEY")
if not ld_sdk_key:
    print("ERROR: LD_SDK_KEY not set")
    exit(1)

# Initialize
ldclient.set_config(LDConfig(ld_sdk_key))
ld_client = ldclient.get()
ai_client = LDAIClient(ld_client)

config_key = "general-agent-config"
default_prompt = "You are a helpful assistant."
default_model = "gpt-4o"
default_temp = 0

context = Context.builder("default-user").kind("user").build()

default_config = AICompletionConfigDefault(
    enabled=False,
    model=ModelConfig(default_model, parameters={"temperature": default_temp}),
    messages=[LDMessage(role="system", content=default_prompt)]
)

config = ai_client.config(
    config_key,
    context,
    default_config,
    {}
)

print(f"Config: {config_key}")
print('='*60)
print(f"config.enabled: {config.enabled}")
print(f"config.model.name: {config.model.name if config.model else None}")
print(f"config.messages: {config.messages}")

# Check provider
if config.provider:
    print(f"\n--- config.provider ---")
    print(f"  provider object: {config.provider}")
    for attr in dir(config.provider):
        if not attr.startswith('_'):
            try:
                val = getattr(config.provider, attr)
                if not callable(val):
                    print(f"  {attr}: {val}")
            except Exception as e:
                print(f"  {attr}: ERROR - {e}")

# Check what the default_config looks like (what we pass in)
print(f"\n--- Default config we're passing ---")
print(f"  default_config.model: {default_config.model}")
print(f"  default_config.model.name: {default_config.model.name}")
# Check if default model config has parameters
for attr in dir(default_config.model):
    if not attr.startswith('_'):
        try:
            val = getattr(default_config.model, attr)
            if not callable(val):
                print(f"  default_config.model.{attr}: {val}")
        except:
            pass
