# Guide: Interacting with an LLM API using Text from Google Drive

This guide explains how to take text content retrieved from a Google Drive file (as demonstrated in `drive_interaction.py`) and use it to interact with a Large Language Model (LLM) API. We will use OpenAI's API as an example.

## 1. Preparing Text for the LLM

Before sending text to an LLM, some preparation might be necessary:

*   **Clean Text:**
    *   The text retrieved from files, especially after conversions (e.g., Google Docs to plain text), might contain artifacts like extra line breaks, page numbers, or formatting remnants. While many LLMs are robust, cleaning this up can improve performance and reduce token usage.
    *   For example, you might want to remove excessive blank lines or specific known artifacts from the conversion process.

*   **Handling Long Texts:**
    LLMs have a "context window" – a limit on the amount of text (input prompt + generated output) they can process at once. If your text file is very long, you'll need a strategy:
    *   **Summarization:**
        *   **Concept:** If you don't need to query every detail, you can first use an LLM to summarize the long text. Then, you can use this summary as the context for further questions.
        *   **How:** You can pass chunks of the text to an LLM with a prompt like "Summarize the following text: [chunk of text]".
    *   **Chunking:**
        *   **Concept:** Break the text into smaller, overlapping pieces (chunks) that each fit within the LLM's context window. You can then process each chunk individually.
        *   **How:** If looking for specific information, you might process each chunk with your query. If trying to understand the whole document, you might summarize each chunk and then summarize the summaries.
        *   Overlapping chunks (e.g., the last few sentences of chunk 1 are the first few of chunk 2) can help maintain context across breaks.
    *   **(Optional) Embedding-based Retrieval (for very large documents/collections):**
        *   **Concept:** For very large single documents or collections of documents, a more advanced technique involves creating "embeddings" (numerical representations) of text segments. When a user asks a question, their query is also converted to an embedding, and the system finds text segments with the most similar embeddings. These relevant segments are then fed to the LLM as context.
        *   **How:** This typically involves using a vector database and specialized libraries. It's powerful for question-answering over vast amounts of data but is more complex to implement.

## 2. Formulating the Prompt

A well-structured prompt is key to getting good results from an LLM. You need to provide both the context (the text from the file) and your specific question or instruction.

*   **Structure:**
    A common way to structure this is:

    ```
    Context:
    [Paste the (potentially cleaned or chunked) text content from the Google Drive file here]

    User's Question:
    [State your specific question or instruction about the provided context]

    Based on the context provided, please answer the user's question.
    ```
    Or, more directly for chat models:

    ```
    [System Instruction - see Python example]
    User: Here is some text:
    [Text content from the Google Drive file]

    Based on the text I just provided, [your specific question or instruction].
    ```

*   **Example:**

    ```
    Context:
    The quick brown fox jumps over the lazy dog. This sentence is famous
    because it contains all letters of the English alphabet. It is often
    used for testing typewriters or keyboards.

    User's Question:
    What is the significance of the sentence about the fox?

    Based on the context provided, please answer the user's question.
    ```

## 3. Python Code Snippet for LLM API Call (OpenAI Example)

Here's how you can make an API call to an OpenAI model (like GPT-3.5 Turbo or GPT-4) using Python.

**1. Install the OpenAI library:**
```bash
pip install openai
```

**2. Python Function:**

```python
from openai import OpenAI # Requires openai v1.0.0 or higher

# IMPORTANT: The API key should NOT be hardcoded like this in production.
# Use environment variables or a secure secrets management system.
# Example: api_key = os.getenv("OPENAI_API_KEY")

def ask_llm(api_key, context_text, user_query):
    """
    Sends a query to an OpenAI LLM with provided context text.

    Args:
        api_key (str): Your OpenAI API key.
        context_text (str): The text content to use as context.
        user_query (str): The user's specific question or instruction.

    Returns:
        str: The LLM's response content, or None if an error occurs.
    """
    if not api_key:
        print("Error: OpenAI API key is missing.")
        return None

    try:
        client = OpenAI(api_key=api_key)

        # Constructing the prompt for the user message
        # This clearly separates the context from the user's direct question.
        prompt_string = f"""Context:
{context_text}

User's Question:
{user_query}

Based on the context provided, please answer the user's question.
"""

        print("\nSending request to LLM...")
        # print(f"Prompt being sent to LLM:\n---\n{prompt_string}\n---") # Uncomment for debugging

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Or use "gpt-4", "gpt-4-turbo-preview", etc.
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that answers questions based on the provided text. If the answer cannot be found in the text, say so."
                },
                {
                    "role": "user",
                    "content": prompt_string
                }
            ],
            temperature=0.7, # Controls randomness. Lower is more deterministic.
            max_tokens=500   # Adjust as needed for expected response length
        )

        # Accessing the response content correctly
        if response.choices and response.choices[0].message:
            llm_response = response.choices[0].message.content.strip()
            print("LLM Response received.")
            return llm_response
        else:
            print("Error: No response content received from LLM.")
            return None

    except Exception as e:
        print(f"An API error occurred: {e}")
        return None

# Example Usage (Illustrative - requires an API key and text):
# if __name__ == '__main__':
#     my_api_key = "sk-YOUR_OPENAI_API_KEY" # Replace with your actual key (or load from env)
#     
#     # Assume 'document_text' is retrieved from Google Drive via drive_interaction.py
#     document_text = "The capital of France is Paris. Paris is known for the Eiffel Tower."
#     query = "What is Paris known for according to the text?"
#
#     if my_api_key == "sk-YOUR_OPENAI_API_KEY":
#         print("Please replace 'sk-YOUR_OPENAI_API_KEY' with your actual OpenAI API key to run the example.")
#     else:
#         answer = ask_llm(my_api_key, document_text, query)
#         if answer:
#             print("\nLLM's Answer:")
#             print(answer)
```

**3. Obtaining and Securing Your API Key:**
*   You must obtain an API key from your chosen LLM provider (e.g., from your OpenAI account dashboard at [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)).
*   **Treat your API key like a password.** Do not share it, and do not embed it directly in code that might be committed to version control or shared publicly.

## 4. Important Considerations

*   **API Keys Security:**
    *   As mentioned, **never hardcode API keys directly in your scripts, especially if they might be shared or version-controlled.**
    *   **Best Practice:** Use environment variables (e.g., `os.getenv("OPENAI_API_KEY")`) or secure configuration files/services to manage API keys.

*   **Context Window Limits:**
    *   LLMs have a maximum token limit (context window) for the input prompt and the generated output combined. For example, `gpt-3.5-turbo` might have a context window of 4,096 tokens, while newer models might have much larger ones (e.g., 128k tokens for `gpt-4-turbo-preview`).
    *   Tokens are roughly words or parts of words. If your `context_text` plus your `user_query` plus the expected answer exceeds this limit, the API call will fail or the text will be truncated.
    *   This is why the text preparation strategies (chunking, summarization) are crucial for long documents.

*   **API Costs:**
    *   Using commercial LLM APIs (like OpenAI's) is generally **not free**. Costs are typically based on the number of tokens processed (both input and output).
    *   Be mindful of your usage, especially when processing large amounts of text or making many API calls. Check the provider's pricing page.

*   **Rate Limits:**
    *   Most APIs have rate limits to prevent abuse and ensure fair usage. This means there's a limit on how many requests you can make in a certain period (e.g., requests per minute).
    *   If you exceed these limits, your requests will be temporarily blocked. Check the LLM provider's documentation for details on their rate limits.

By following this guide, you can effectively use text retrieved from Google Drive as input for powerful LLM interactions. Remember to always handle API keys securely and be mindful of context limits and costs.
