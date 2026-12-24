from .ai import get_client, AIServiceError
from openai import RateLimitError, AuthenticationError
from .models import FlashCardResponse

async def generate_flashcard(topic,number_flashcards):
    client = get_client()
    try:
        SYSTEM_PROMPT = f"""
                You are a flashcard generator.
                Generate educational flashcards with a front (question/prompt) and a back (answer/explanation).
                Generate exactly {number_flashcards} flashcards about the requested topic.
                Make them clear, concise, and factually accurate."""
        user_message = f"Generate {number_flashcards} FlashCards about {topic}"
        response = await client.beta.chat.completions.parse(
            model="nvidia/nemotron-3.5-super-vl-120b-a12b",
            messages=[
                {
                    "role":"system",
                    "content":SYSTEM_PROMPT
                },
                {
                    "role":"user",
                    "content":user_message
                }
            ],
            response_format=FlashCardResponse
        )
        return response.choices[0].message.parsed
    except AuthenticationError:
        raise AIServiceError(kind="auth",message="couldn t authentificate")
    except RateLimitError:
        raise AIServiceError(kind="rate",message="Rate has hit try again")