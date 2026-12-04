
import os

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config import GROQ_API_KEY, GROQ_MODEL


def get_llm():
    """Create the primary Groq LLM."""

    return ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=GROQ_API_KEY,
        temperature=0.3
    )


def get_gemini(max_tokens=1200):
    """Create the fallback Gemini LLM."""

    gemini_api_key = os.getenv("GEMINI_API_KEY")

    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=gemini_api_key,
        temperature=0.3,
        max_output_tokens=max_tokens,
        max_retries=1
    )


def invoke_with_fallback(prompt, max_tokens=1200):
    """
    Try Groq first.
    If Groq fails, automatically use Gemini.
    """

    try:
        print("\nPRIMARY LLM: Groq")

        llm = get_llm()

        response = llm.invoke(
            prompt,
            max_tokens=max_tokens
        )

        print("Groq response generated successfully!")

        return response

    except Exception as groq_error:

        print("\nGroq failed!")
        print(f"Reason: {groq_error}")
        print("Switching to Gemini fallback...")

        try:
            gemini = get_gemini(max_tokens=max_tokens)

            response = gemini.invoke(prompt)

            print("Gemini fallback successful!")

            return response

        except Exception as gemini_error:

            print("\nBoth LLM providers failed!")

            raise RuntimeError(
                f"Groq error: {groq_error} | "
                f"Gemini error: {gemini_error}"
            ) from gemini_error
