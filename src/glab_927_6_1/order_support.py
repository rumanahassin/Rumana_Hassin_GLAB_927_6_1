import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
# Load the Groq API key from the .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

# Check that the API key is available
if not api_key:
    raise ValueError("GROQ_API_KEY was not found in the .env file.")

# Initialize the Groq language model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=api_key,
    temperature=0
)
# Stage 1: Extract important details from the customer query
extract_prompt = PromptTemplate(
    input_variables=["customer_query"],
    template="""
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
)
# Connect the extraction prompt to the language model
extract_chain = extract_prompt | llm

# Stage 2: Retrieve order details using sample data
order_prompt = PromptTemplate(
    input_variables=["extracted_info", "order_details"],
    template="""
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
)

# Connect the order retrieval prompt to the language model
order_chain = order_prompt | llm

# Stage 3: Draft a professional customer support response
response_prompt = PromptTemplate(
    input_variables=["customer_query", "order_details"],
    template="""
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
)
# Connect the response generation prompt to the language model
response_chain = response_prompt | llm
# Sample order database for testing
# These are fictional orders created for this assignment.
sample_orders = {
    "12345": {
        "status": "Shipped",
        "estimated_delivery": "November 16, 2026"
    },
    "67890": {
        "status": "Processing",
        "estimated_delivery": "November 20, 2026"
    },
    "54321": {
        "status": "Delivered",
        "estimated_delivery": "November 10, 2026"
    }
}

# Customer query for testing the multi-stage workflow
customer_query = (
    "Hello, can you check the status of my order #99999?"
)

# Stage 1: Extract information from the customer query
extraction_result = extract_chain.invoke({
    "customer_query": customer_query
})

# Display the extracted information
print("\n=== STAGE 1: CUSTOMER INFORMATION EXTRACTION ===")
print(extraction_result.content)

# Stage 2: Find matching order information
order_result = order_chain.invoke({
    "extracted_info": extraction_result.content,
    "order_details": str(sample_orders)
})

# Display the retrieved order information
print("\n=== STAGE 2: ORDER DETAILS ===")
print(order_result.content)

# Stage 3: Generate a professional customer support response
response_result = response_chain.invoke({
    "customer_query": customer_query,
    "order_details": order_result.content
})

# Display the final customer support response
print("\n=== STAGE 3: CUSTOMER SUPPORT RESPONSE ===")
print(response_result.content)
