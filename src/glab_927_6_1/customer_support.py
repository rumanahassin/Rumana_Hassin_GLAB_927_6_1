import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables from the .env file
load_dotenv()

# Retrieve the Groq API key
api_key = os.getenv("GROQ_API_KEY")

# Verify that the API key exists
if not api_key:
    raise ValueError("GROQ_API_KEY was not found in the .env file.")

# Initialize the Groq language model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=api_key,
    temperature=0
)
# Define the customer support conversation
messages = [
    (
        "system",
        "Answer customer questions clearly and politely. "
        "Do not invent business information, policies, or operating hours. "
        "If information has not been provided, explain that you cannot "
        "confirm it and suggest contacting the business directly."
    ),
    (
        "human", "What are your business hours?"
    )
]
# Send the customer question to the Groq language model
result = llm.invoke(messages)

# Display the AI-generated response
print("\nCustomer Question: What are your business hours?")
print("\nAI Customer Support Response:")
print(result.content)