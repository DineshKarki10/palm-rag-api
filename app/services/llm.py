
"""
Groq LLM service.

This module handles communication with the Groq API.
Other parts of the application can call generate_response()
without needing to know how the Groq client works.
"""

from groq import AsyncGroq

from app.core.config import settings


# Create one reusable asynchronous Groq client.
# The API key is loaded from the .env file through Pydantic Settings.
groq_client = AsyncGroq(
    api_key=settings.groq_api_key
)


async def generate_response(
    messages: list[dict[str, str]],
    model: str | None = None
) -> str:
    """
    Send a conversation to Groq and return the assistant's response.

    Args:
        messages: A list of message dictionaries.
                  Each message has a role and content.
        model: Optional model override. If omitted, use GROQ_MODEL.

    Returns:
        The generated assistant response as a string.

    Raises:
        ValueError: If no Groq model is configured.
        Exception: If the Groq API request fails.
    """

    # Use the supplied model, or fall back to the configured model.
    selected_model = model or settings.groq_model

    if not selected_model:
        raise ValueError(
            "GROQ_MODEL is not configured. "
            "Add an available model ID to your .env file."
        )

    # Request a chat completion from Groq.
    completion = await groq_client.chat.completions.create(
        model=selected_model,
        messages=messages,
        temperature=0.3,
        max_tokens=1024
    )

    # Extract the generated text from the first response choice.
    response = completion.choices[0].message.content

    # Protect the application if the provider returns empty content.
    if not response:
        raise ValueError("Groq returned an empty response.")

    return response.strip()
