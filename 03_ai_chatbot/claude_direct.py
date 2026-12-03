"""The same chat with Anthropic's own library, without LangChain.

    export ANTHROPIC_API_KEY=...
    python claude_direct.py
"""
import anthropic

from chatbot.personas import PERSONAS


def reply(client, history, show=print):
    """Send the whole history, stream the answer, return its text."""
    with client.beta.messages.stream(
            model="claude-opus-5-5",
            max_tokens=16000,
            system=PERSONAS["helpful"],
            messages=history,
            output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default") as stream:
        for text in stream.text_stream:
            show(text, end="", flush=True)
        message = stream.get_final_message()
    if message.stop_reason == "refusal":
        return None
    return "".join(b.text for b in message.content if b.type == "text")


def main():
    client = anthropic.Anthropic()            # reads ANTHROPIC_API_KEY
    history = []
    while question := input("\nYou: ").strip():
        history.append({"role": "user", "content": question})
        try:
            answer = reply(client, history)
        except anthropic.AuthenticationError:
            print("The API key is missing or wrong.")
        except anthropic.RateLimitError:
            print("Too many requests. Wait a little.")
        except anthropic.APIStatusError as e:
            print(f"The API returned an error ({e.status_code}).")
        except anthropic.APIConnectionError:
            print("Could not reach the API.")
        else:
            if answer is not None:
                history.append({"role": "assistant", "content": answer})
                continue
            print("The request was declined.")
        history.pop()                          # drop the question that failed


if __name__ == "__main__":
    main()
