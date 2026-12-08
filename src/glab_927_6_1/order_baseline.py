
"""Basic and original optimized order support workflows."""

import os
from time import perf_counter

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

from glab_927_6_1.order_data import SAMPLE_ORDERS


# ============================================================
# V1: RECONSTRUCTED BASIC PROMPTS
# ============================================================

BASIC_EXTRACT_PROMPT = """
Extract the key information from the following customer query:
{customer_query}
"""

BASIC_ORDER_PROMPT = """
Using the extracted information:
{extracted_info}

Retrieve the relevant order details from these order records:
{order_details}
"""

BASIC_RESPONSE_PROMPT = """
Based on the following order details:
{order_details}

Generate a detailed response to address the customer's query:
{customer_query}
"""


# ============================================================
# V2: ORIGINAL SUBMITTED OPTIMIZED PROMPTS
# ============================================================

OPTIMIZED_EXTRACT_PROMPT = """
You are a customer support assistant.

Analyze the following customer query:
{customer_query}

Extract the following information:
1. Order number
2. Customer's main request
3. Any relevant dates mentioned

If information is missing, write "Not provided".

Do not invent any information.
"""

OPTIMIZED_ORDER_PROMPT = """
You are a customer support assistant.

Customer information:
{extracted_info}

Available order records:
{order_details}

Find the order matching the customer's order number.

Provide:
1. Order number
2. Order status
3. Estimated delivery date

If the order cannot be found, return the same three
labeled fields using:
Order number: <requested order number>
Order status: Not found
Estimated delivery date: N/A

Do not guess the order status or delivery date.

Use only the provided order records.
Do not invent order information.
Return exactly three labeled fields:
Order number: <order number>
Order status: <order status>
Estimated delivery date: <estimated date or N/A>

Preserve these field labels exactly.
Do not include greetings, explanations, or customer support messages.
"""

OPTIMIZED_RESPONSE_PROMPT = """
You are a professional customer support representative.

Original customer question:
{customer_query}

Verified order information:
{order_details}

Write a clear, polite, and helpful response to the customer.

Follow these rules:
1. Address the customer's original question.
2. Include the order status if available.
3. Include the estimated delivery date if available.
4. If information is missing, acknowledge it politely.
5. Do not invent order details or delivery dates.
6. Keep the response concise and professional.
7. If an order is not found, do not speculate about why it is
   missing. Ask the customer to verify the order number.
8. Distinguish between estimated delivery dates and confirmed
   delivery dates. Never present an estimated date as the
   actual delivery date unless the records explicitly confirm it.

Customer support response:
"""


# ============================================================
# SHARED MODEL CONFIGURATION
# ============================================================

def create_llm():
    """Create the shared language model configuration."""

    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from the environment.")

    return ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=api_key,
        temperature=0,
    )


# ============================================================
# REUSABLE BASELINE CHAINS
# ============================================================

def create_baseline_chains(llm, version: str):
    """Create the three-stage chains for V1 or V2."""

    if version == "V1":
        extract_template = BASIC_EXTRACT_PROMPT
        order_template = BASIC_ORDER_PROMPT
        response_template = BASIC_RESPONSE_PROMPT

    elif version == "V2":
        extract_template = OPTIMIZED_EXTRACT_PROMPT
        order_template = OPTIMIZED_ORDER_PROMPT
        response_template = OPTIMIZED_RESPONSE_PROMPT

    else:
        raise ValueError("Baseline version must be V1 or V2.")

    extract_prompt = PromptTemplate(
        input_variables=["customer_query"],
        template=extract_template,
    )

    order_prompt = PromptTemplate(
        input_variables=["extracted_info", "order_details"],
        template=order_template,
    )

    response_prompt = PromptTemplate(
        input_variables=["customer_query", "order_details"],
        template=response_template,
    )

    return {
        "extract": extract_prompt | llm,
        "retrieve": order_prompt | llm,
        "respond": response_prompt | llm,
    }


# ============================================================
# BASELINE WORKFLOW EXECUTION
# ============================================================

def run_baseline(chains, customer_query: str, version: str) -> dict:
    """Execute a baseline workflow and capture experimental data."""

    if not customer_query.strip():
        raise ValueError("Customer query cannot be empty.")

    if version not in ("V1", "V2"):
        raise ValueError("Baseline version must be V1 or V2.")

    start_time = perf_counter()

    # Stage 1: Customer information extraction
    stage_start = perf_counter()

    extraction_result = chains["extract"].invoke(
        {"customer_query": customer_query}
    )

    extraction_time = perf_counter() - stage_start

    # Stage 2: LLM-based order retrieval
    stage_start = perf_counter()

    order_result = chains["retrieve"].invoke(
        {
            "extracted_info": extraction_result.content,
            "order_details": str(SAMPLE_ORDERS),
        }
    )

    retrieval_time = perf_counter() - stage_start

    # Stage 3: Customer support response generation
    stage_start = perf_counter()

    response_result = chains["respond"].invoke(
        {
            "customer_query": customer_query,
            "order_details": order_result.content,
        }
    )

    response_time = perf_counter() - stage_start

    total_time = perf_counter() - start_time

    return {
        "version": version,
        "customer_query": customer_query,
        "extracted_information": extraction_result.content,
        "retrieved_order_details": order_result.content,
        "customer_response": response_result.content,
        "llm_invocations": 3,
        "timing_seconds": {
            "extraction": round(extraction_time, 4),
            "retrieval": round(retrieval_time, 4),
            "response_generation": round(response_time, 4),
            "total": round(total_time, 4),
        },
    }
