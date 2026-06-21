# customer-support-agent

A graph-based ADK 2.0 workflow agent for a shipping company's customer
support chat. Built with ADK's `Workflow` class rather than a single
prompt-based agent, so the routing logic is explicit and deterministic.

## How it works

```
START -> classifier_agent -> classification_router -+-> shipping_faq_agent  (SHIPPING)
                                                      +-> decline_node       (UNRELATED)
```

1. **classifier_agent** (LLM node) reads the incoming message and classifies
   it as `SHIPPING` (rates, tracking, delivery, returns) or `UNRELATED`.
2. **classification_router** (function node) reads that classification and
   routes execution to the matching node, forwarding the customer's
   original question along with it.
3. **shipping_faq_agent** (LLM node) answers shipping-related questions.
4. **decline_node** (function node) politely declines anything unrelated to
   shipping.

## Project structure

```
customer-support-agent/
    __init__.py       # exposes the agent module
    agent.py           # the graph workflow (root_agent)
    .env                # API key configuration
    requirements.txt   # google-adk dependency
```

This project intentionally has no deployment files (no Dockerfile, Cloud
Run/GKE manifests, etc.) since it's meant to be run and tested locally.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r customer-support-agent/requirements.txt
   ```

3. Add your Gemini API key to `customer-support-agent/.env`. You can get one
   from [Google AI Studio](https://aistudio.google.com/apikey):

   ```
   GOOGLE_GENAI_USE_VERTEXAI=FALSE
   GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
   ```

## Run it locally

Run these commands from the **parent directory** of `customer-support-agent/`.

Web UI (chat interface in the browser):

```bash
adk web
```

Then open the URL it prints (usually `http://localhost:8000`), select
`customer-support-agent` from the dropdown, and start chatting.

Terminal:

```bash
adk run customer-support-agent
```

## Try it out

- "How much does it cost to ship a 5lb package to Canada?" → routed to the
  shipping FAQ agent.
- "Where is my order, tracking number 1Z999AA1?" → routed to the shipping
  FAQ agent.
- "What's the capital of France?" → routed to the decline node.

- # customer-support-agent

A graph-based ADK 2.0 workflow agent for a shipping company's customer
support chat. Built with ADK's `Workflow` class rather than a single
prompt-based agent, so the routing logic is explicit and deterministic.

<img width="1893" height="926" alt="image" src="https://github.com/user-attachments/assets/58f7c349-fbaf-46f9-a649-68a1759c018a" />


## How it works
## How it works

START -> START -> classifier_agent -> ...
