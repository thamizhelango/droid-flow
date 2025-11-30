#!/usr/bin/env python3
"""
LangChain Agent Integration Example

Demonstrates using GELab-Zero with LangChain agents:
- Creating GELab tools
- Building an automation agent
- Multi-step task execution
- Error handling

Usage:
    # Install LangChain first:
    pip install langchain langchain-openai
    
    # Set your OpenAI API key:
    export OPENAI_API_KEY=your-key
    
    # Run:
    python -m src.examples.langchain_agent
"""

import asyncio
import os
import sys
sys.path.insert(0, '.')

from src.gelab_client import GELabClient


# Check for LangChain
try:
    from langchain_openai import ChatOpenAI
    from langchain.agents import AgentExecutor, create_openai_functions_agent
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from src.gelab_client.langchain import create_gelab_tools, LANGCHAIN_AVAILABLE
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("⚠️  LangChain not installed. Install with:")
    print("   pip install langchain langchain-openai langchain-core")


async def create_android_agent():
    """Create a LangChain agent with Android automation capabilities."""
    if not LANGCHAIN_AVAILABLE:
        print("❌ LangChain is required for this example")
        return None
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY environment variable not set")
        print("   Set it with: export OPENAI_API_KEY=your-key")
        return None
    
    # Create GELab client and tools
    client = GELabClient(local_mode=True)
    
    # Discover devices
    devices = await client.list_devices()
    if not devices:
        print("❌ No Android devices available")
        return None
    
    device_id = devices[0].id
    print(f"📱 Using device: {device_id}")
    
    # Create tools
    tools = create_gelab_tools(client, device_id=device_id)
    print(f"🔧 Created {len(tools)} tools")
    
    # Create LLM
    llm = ChatOpenAI(
        model="gpt-4",
        temperature=0
    )
    
    # Create prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an AI assistant that can control Android devices.
You have tools to:
1. Execute automation tasks on Android (android_automation)
2. Capture screenshots (android_screenshot)
3. List available devices (list_android_devices)

When asked to perform tasks on Android:
- Use clear, step-by-step descriptions
- Be specific about what apps to open and what actions to take
- Always verify the result by checking screenshots when needed

Current device: {device_id}
"""),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])
    
    # Create agent
    agent = create_openai_functions_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )
    
    return agent_executor, device_id


async def run_agent_examples():
    """Run example interactions with the agent."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🤖 LangChain Agent with Android Automation              ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    result = await create_android_agent()
    if not result:
        return
    
    agent, device_id = result
    
    # Example tasks
    example_tasks = [
        "What Android devices are currently available?",
        "Take a screenshot of the current screen",
        "Open the Settings app on the Android device",
        "Navigate to Wi-Fi settings and take a screenshot"
    ]
    
    print("\n🎯 Running example tasks...\n")
    
    for i, task in enumerate(example_tasks, 1):
        print(f"\n{'='*60}")
        print(f"Task {i}: {task}")
        print('='*60)
        
        try:
            response = await agent.ainvoke({
                "input": task,
                "device_id": device_id
            })
            
            print(f"\n✅ Response: {response['output']}")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        # Wait between tasks
        if i < len(example_tasks):
            await asyncio.sleep(2)


def create_simple_tool_usage():
    """Example of using GELab tools directly without full agent."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║   Simple Tool Usage (No Full Agent)                       ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    code_example = '''
# Simple tool usage without full LangChain agent
from src.gelab_client import GELabClient
from src.gelab_client.langchain import GELabTool

# Create client and tool
client = GELabClient(local_mode=True)
tool = GELabTool(client=client, device_id="emulator-5554")

# Use tool directly
result = tool.run(
    task_description="Open Chrome and search for weather",
    timeout=60
)
print(result)
'''
    
    print(code_example)


def create_custom_agent_example():
    """Example code for creating a custom agent."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║   Custom Agent Example Code                               ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    code_example = '''
from langchain.agents import AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain import hub
from src.gelab_client import GELabClient
from src.gelab_client.langchain import create_gelab_tools

async def create_custom_agent():
    # Initialize GELab
    client = GELabClient(local_mode=True)
    tools = create_gelab_tools(client)
    
    # Get a ReAct prompt
    prompt = hub.pull("hwchase17/react")
    
    # Create custom LLM (can use any LangChain-compatible LLM)
    llm = ChatOpenAI(model="gpt-4", temperature=0)
    
    # Create ReAct agent
    agent = create_react_agent(llm, tools, prompt)
    
    # Create executor with custom config
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        early_stopping_method="generate"
    )
    
    return executor

# Usage
agent = await create_custom_agent()
result = await agent.ainvoke({
    "input": "Check the battery level on the Android device"
})
'''
    
    print(code_example)


async def main():
    """Run LangChain integration examples."""
    
    if not LANGCHAIN_AVAILABLE:
        print("""
⚠️  LangChain Integration Example

This example requires LangChain to be installed.

Install with:
    pip install langchain langchain-openai langchain-core

Then set your OpenAI API key:
    export OPENAI_API_KEY=your-key
""")
        print("\n📝 Here's example code for reference:\n")
        create_simple_tool_usage()
        create_custom_agent_example()
        return
    
    try:
        # Show example code
        create_simple_tool_usage()
        create_custom_agent_example()
        
        # Run interactive agent
        await run_agent_examples()
        
        print("\n" + "=" * 60)
        print("🎉 LangChain integration examples completed!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

