# tiny-agent 🤖

The smallest AI agent we could build, explained like you're in 6th grade.

## What is an agent?

A normal chatbot is like a friend who can only **talk**. You ask, it answers, done.

An **agent** is a friend who can also **use tools** and **keep going until the job is finished**. If you ask "what is 23 × 47?", an agent can grab a calculator, press the buttons, look at the answer, and then tell you.

## The agent loop: Look → Think → Act → Check

Every agent, big or small, runs the same loop:

| Step | What it means | In our code |
|------|---------------|-------------|
| 👀 **Look** | Read the question and everything that happened so far | the `messages` list (the agent's memory) |
| 🧠 **Think** | Decide what to do next | `client.messages.create(...)` sends it all to Claude |
| ✋ **Act** | Use a tool if one is needed | we run `calculator` or `read_file` |
| ✅ **Check** | Look at the result. Done? If not, go around again | `stop_reason` tells us if Claude is finished |

Think of making a sandwich: look in the fridge, think "I need bread", act (grab bread), check ("do I have everything?"). Repeat until the sandwich is done.

## The parts of `agent.py`

1. **The tools** (`calculator`, `read_file`): plain Python functions. They are the agent's hands.
2. **The tool menu** (`TOOLS`): a description of each tool. Claude can't see our code, so it reads these labels to pick the right tool, like reading labels on a toolbox.
3. **The loop** (`run_agent`): the Look → Think → Act → Check cycle.
4. **The safety limit** (`MAX_STEPS = 10`): so the agent can never run forever. Real agents always have guardrails like this.

One important idea: **Claude never runs the tools itself.** Claude says "please use the calculator with 23*47", *our* code runs it, and we hand the answer back. Claude is the brain; our code is the hands.

## Try it yourself

1. Get an API key at [console.anthropic.com](https://console.anthropic.com).
2. In a terminal:

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"     # Windows: set ANTHROPIC_API_KEY=your-key-here
python agent.py
```

Or ask your own question:

```bash
python agent.py "What is 1234 * 5678, and what does fun_facts.txt say about flamingos?"
```

You'll see each step print out, so you can watch the agent look, think, act and check.

## Challenges (homework! 📝)

1. Ask a question that needs **no** tools. How many steps does it take?
2. Add a new fact to `fun_facts.txt` and ask about it.
3. Add a third tool, like `get_time` that returns the current time. (Hint: write the function, add it to `TOOLS`, add it to `TOOL_FUNCTIONS`.)
4. Change `MAX_STEPS` to 1 and ask a two-part question. What happens, and why?
