# GLAB 927.6.1 — Mastering LangChain for Advanced Language Model Applications

## Project Overview

This project demonstrates how LangChain and the Groq API can be used to develop an AI-powered customer support application.

The application processes customer questions, extracts relevant information, retrieves order details from fictional sample records, and generates professional customer support responses.

## Technologies Used

- Python 3.13
- LangChain
- LangChain-Groq
- Groq API
- Python-dotenv
- uv (Python package and environment manager)

**Language model:** `openai/gpt-oss-20b`

## Task 1: Groq API Setup

Configured the Groq API using an environment variable stored in a local `.env` file.

The `.env` file is excluded from Git tracking to protect the API key.

## Task 2: Customer Support FAQ

Created `customer_support.py` to demonstrate AI-generated responses to customer questions.

Improved the system prompt to prevent the model from inventing business hours or unsupported company information.

## Task 3: Multi-Stage LangChain Workflow

Created `order_support.py` with three stages:

1. **Information Extraction:** Identify the order number, customer request, and relevant dates.
2. **Order Lookup:** Find matching information in fictional sample order records.
3. **Response Generation:** Generate a clear, professional response using the retrieved information.

The workflow uses LangChain prompt templates and chains.

## Task 4: Prompt Optimization and Testing

Tested the application using four order scenarios:

| Order Number | Scenario | Expected Behavior |
|---|---|---|
| 12345 | Shipped | Report shipped status and estimated delivery date |
| 67890 | Processing | Report processing status without claiming shipment |
| 54321 | Delivered | Confirm delivered status without treating the estimated date as the actual delivery date |
| 99999 | Not found | Ask the customer to verify the order number without inventing details |

### Prompt Improvements

- Prevented the model from inventing unsupported business information.
- Improved handling of nonexistent order numbers.
- Standardized Stage 2 output using labeled fields.
- Distinguished estimated delivery dates from confirmed delivery dates.
- Improved response clarity and professionalism.

The four scenarios produced appropriate responses during manual testing. Automated regression tests have not been implemented.

## How to Run the Project

Install the required dependencies using:

```bash
uv sync
```

Create a `.env` file in the project root containing:

```text
GROQ_API_KEY=your_api_key_here
```

Run the customer support FAQ:

```bash
uv run python -m glab_927_6_1.customer_support
```

Run the multi-stage order support workflow:

```bash
uv run python -m glab_927_6_1.order_support
```

To test another scenario, modify the `customer_query` variable in `order_support.py`.

## Limitations

- The order records are fictional and stored in a Python dictionary.
- The language model interprets the records; the application does not connect to a real order management database.
- Responses depend on model behavior and should be validated before use in a production environment.
- The application requires a valid Groq API key and internet connectivity.

## Conclusion

This assignment demonstrates practical experience with LangChain, prompt engineering, multi-stage AI workflows, and iterative prompt optimization.

The project also highlights the importance of preventing hallucinations, preserving information accuracy, and evaluating AI-generated responses.