"""
tiny-agent: the smallest agent we could build.

An agent is a loop:
    1. LOOK  - read the question and everything that happened so far
    2. THINK - Claude decides what to do next
    3. ACT   - if Claude wants a tool, we run the tool
    4. CHECK - we give Claude the tool's answer, and it checks if it is done
Then we go back to step 1 until Claude says "I'm done!"
"""

import os
import sys

import anthropic

MODEL = "claude-opus-5-5"
MAX_STEPS = 10  # safety limit, so the agent can never loop forever


# ---------------------------------------------------------------------------
# THE TOOLS: the agent's "hands". Plain Python functions.
# ---------------------------------------------------------------------------

def calculator(expression: str) -> str:
    """Do math, like '12 * (3 + 4)'. Only numbers and + - * / ( ) . are allowed."""
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "Error: I can only do math with numbers and + - * / ( )"
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Error: {e}"


def read_file(filename: str) -> str:
    """Read a text file from this folder (and only this folder, to stay safe)."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.abspath(os.path.join(here, filename))
    if os.path.dirname(path) != here:
        return "Error: I'm only allowed to read files in my own folder."
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: there is no file called {filename}"


# The "menu" of tools we show Claude. Claude reads the descriptions to decide
# which tool fits the job, just like you read labels on a toolbox.
TOOLS = [
    {
        "name": "calculator",
        "description": "Calculates a math expression and returns the exact answer. Use it for any arithmetic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math to do, e.g. '23 * 47'"}
            },
            "required": ["expression"],
        },
    },
    {
        "name": "read_file",
        "description": "Reads a text file from the agent's folder and returns what it says.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "File name, e.g. 'fun_facts.txt'"}
            },
            "required": ["filename"],
        },
    },
]

# Connects each tool name to the real Python function.
TOOL_FUNCTIONS = {"calculator": calculator, "read_file": read_file}


# ---------------------------------------------------------------------------
# THE LOOP: look -> think -> act -> check, again and again.
# ---------------------------------------------------------------------------

def run_agent(question: str) -> str:
    client = anthropic.Anthropic()  # reads your ANTHROPIC_API_KEY
    # The "memory" of the conversation. Everything goes in here.
    messages = [{"role": "user", "content": question}]

    for step in range(1, MAX_STEPS + 1):
        print(f"\n--- Step {step} ---")

        # LOOK + THINK: send everything so far to Claude and let it decide.
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system="You are a helpful agent. Use your tools when they help. Keep answers short and friendly.",
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        # CHECK: did Claude say it's finished?
        if response.stop_reason != "tool_use":
            answer = "".join(b.text for b in response.content if b.type == "text")
            print("Claude is done!")
            return answer

        # ACT: Claude asked for one or more tools. Run each one.
        tool_results = []
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"Claude thinks: {block.text}")
            if block.type == "tool_use":
                print(f"Claude uses tool: {block.name}({block.input})")
                result = TOOL_FUNCTIONS[block.name](**block.input)
                print(f"Tool says: {result}")
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result}
                )

        # Hand the results back so Claude can LOOK at them next time around.
        messages.append({"role": "user", "content": tool_results})

    return "I ran out of steps before finishing. (Safety limit reached.)"


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or (
        "Read fun_facts.txt, tell me one fact, then tell me what 23 * 47 is."
    )
    print(f"Question: {question}")
    print(f"\nFinal answer: {run_agent(question)}")
