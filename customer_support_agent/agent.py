"""Customer support graph workflow agent for a shipping company.

This is an ADK 2.0 graph-based workflow (built with the `Workflow` class)
rather than a single prompt-based agent. It is intentionally split into
explicit nodes so the routing logic is deterministic and easy to follow:

    START -> classifier_agent -> classification_router -+-> shipping_faq_agent  (SHIPPING)
                                                          +-> decline_node       (UNRELATED)

1. classifier_agent (LLM node): reads the customer's message and classifies
   it as "SHIPPING" (rates, tracking, delivery, returns) or "UNRELATED".
2. classification_router (function node): inspects the classification and
   routes execution to the appropriate downstream node, forwarding the
   customer's original question along with it.
3. shipping_faq_agent (LLM node): answers shipping-related questions.
4. decline_node (function node): politely declines anything unrelated to
   shipping.
"""

from google.adk import Agent
from google.adk import Event
from google.adk import Workflow
from pydantic import BaseModel


class QueryClassification(BaseModel):
    """Structured output emitted by the classifier agent."""

    category: str  # "SHIPPING" or "UNRELATED"
    user_query: str  # the customer's original message, copied verbatim


# ---------------------------------------------------------------------------
# Node 1: Classifier agent
# ---------------------------------------------------------------------------
classifier_agent = Agent(
    name="classifier_agent",
    model="gemini-flash-latest",
    mode="single_turn",
    instruction="""You are the intake classifier for a shipping company's
    customer support system.

    Read the customer's message and classify it into exactly one of the
    following categories:

    - "SHIPPING": the message is about shipping rates, package tracking,
      delivery times or delivery issues, or returns/refunds.
    - "UNRELATED": the message is about anything else (general chit-chat,
      unrelated products or services, or requests outside the scope of
      shipping support).

    Return the category, and also copy the customer's original message
    verbatim into user_query so it can be forwarded to the next step.
    """,
    output_schema=QueryClassification,
)


# ---------------------------------------------------------------------------
# Node 2: Router
# ---------------------------------------------------------------------------
def classification_router(node_input: QueryClassification):
    """Route to the shipping FAQ agent or the decline node.

    Forwards the customer's original question along as the output so the
    next node has the context it needs to respond.
    """
    category = node_input.category.strip().upper()
    if category == "SHIPPING":
        return Event(output=node_input.user_query, route="SHIPPING")
    return Event(output=node_input.user_query, route="UNRELATED")


# ---------------------------------------------------------------------------
# Node 3a: Shipping FAQ agent (SHIPPING route)
# ---------------------------------------------------------------------------
shipping_faq_agent = Agent(
    name="shipping_faq_agent",
    model="gemini-flash-latest",
    mode="single_turn",
    instruction="""You are a friendly, knowledgeable customer support
    representative for a shipping company. Answer the customer's question
    about shipping rates, package tracking, delivery, or returns.

    Be concise, professional, and reassuring. If answering precisely would
    require account-specific or order-specific details you don't have
    (such as a tracking number or order ID), explain what information the
    customer needs to provide and where they can typically find it, rather
    than inventing specifics.
    """,
    output_schema=str,
)


# ---------------------------------------------------------------------------
# Node 3b: Decline node (UNRELATED route)
# ---------------------------------------------------------------------------
def decline_node(node_input: str):
    """Politely decline to help with requests unrelated to shipping."""
    return Event(
        message=(
            "Thanks for reaching out! I'm a customer support assistant "
            "for shipping-related questions only \u2014 things like rates, "
            "tracking, delivery, and returns. I'm not able to help with "
            "that particular request, but I'd be glad to help if you have "
            "a shipping question."
        ),
    )


# ---------------------------------------------------------------------------
# Workflow graph
# ---------------------------------------------------------------------------
root_agent = Workflow(
    name="customer_support_workflow",
    edges=[
        ("START", classifier_agent, classification_router),
        (
            classification_router,
            {
                "SHIPPING": shipping_faq_agent,
                "UNRELATED": decline_node,
            },
        ),
    ],
)
