# modules/ai_mentor.py
import ollama
from typing import Generator, Union

def answer_question(question: str, language: str = "en", stream: bool = False) -> str:
    """
    Ask local ollama model and return assistant content as string.
    - stream=False : wait for full result (recommended)
    - stream=True  : iterate chunks and concatenate (if you want streaming)
    """
    if language == "ta":
        system_prompt = "நீங்கள் ஒரு சைபர் பாதுகாப்பு வழிகாட்டி. எப்போதும் தமிழில் பதில் அளிக்கவும்."
    else:
        system_prompt = "You are a helpful cybersecurity mentor. Answer in English."

    try:
        # Request chat from ollama. Use stream=False for simple blocking return.
        resp = ollama.chat(
            model="mistral",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            stream=True
        )

        # If streaming, resp is an iterator/generator of chunks
        if stream:
            answer_parts = []
            for chunk in resp:
                # chunk often is a dict with "message": {"content": "..."}
                if not chunk:
                    continue
                if isinstance(chunk, dict):
                    msg = chunk.get("message", {})
                    if isinstance(msg, dict):
                        content = msg.get("content")
                        if content:
                            answer_parts.append(content)
                    else:
                        # sometimes chunk might directly contain text
                        # fallback: str(chunk)
                        answer_parts.append(str(chunk))
                else:
                    answer_parts.append(str(chunk))
            return "".join(answer_parts).strip()

        # Non-streaming: expect a dict result
        if isinstance(resp, dict):
            message = resp.get("message", {})
            if isinstance(message, dict):
                return message.get("content", "").strip()
            # fallback
            return str(resp)
        # fallback if response type unexpected
        return str(resp)

    except Exception as e:
        # Return readable error so UI shows message instead of hanging
        return f"⚠️ AI Mentor error: {e}"
