"""Chat in the terminal.   python chat.py --provider ollama --persona tutor"""
import argparse
import sys

from chatbot import PROVIDERS, ChatMemory, Chatbot, make_model
from chatbot.errors import friendly_error
from chatbot.personas import PERSONAS

HELP = "Commands: /persona NAME  /memory  /reset  /save FILE  /load FILE  /quit"


def command(bot, line):
    word, _, arg = line.partition(" ")
    if word == "/reset":
        bot.memory.clear()
        print("Memory cleared.")
    elif word == "/memory":
        print(f"{len(bot.memory.turns)} turns saved, {len(bot.memory.window())} will be sent.")
    elif word == "/persona" and arg in PERSONAS:
        bot.system = PERSONAS[arg]
        print(f"Persona is now {arg}.")
    elif word == "/save" and arg:
        bot.memory.save(arg)
        print(f"Saved to {arg}")
    elif word == "/load" and arg:
        bot.memory = ChatMemory.load(arg)
        print(f"Loaded {len(bot.memory.turns)} turns.")
    else:
        print(HELP)


def main():
    ap = argparse.ArgumentParser(description="Chat with an AI assistant.")
    ap.add_argument("--provider", choices=PROVIDERS, default="ollama")
    ap.add_argument("--model")
    ap.add_argument("--persona", choices=PERSONAS, default="helpful")
    args = ap.parse_args()
    try:
        bot = Chatbot(make_model(args.provider, args.model), args.persona)
    except Exception as e:
        sys.exit(friendly_error(e))
    name = args.model or PROVIDERS[args.provider].model
    print(f"Chatting with {name} as '{args.persona}'. {HELP}")
    while True:
        try:
            line = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not sys.stdin.isatty():
            print(line)                      # show piped input in the transcript
        if line == "/quit":
            break
        if line.startswith("/"):
            try:
                command(bot, line)
            except Exception as e:
                print(friendly_error(e))
            continue
        try:
            print("Bot: ", end="", flush=True)
            for piece in bot.stream(line):
                print(piece, end="", flush=True)
            r = bot.last
            print(f"\n     [{r.seconds:.1f}s, {r.input_tokens} tokens in, {r.output_tokens} out]")
            for w in r.warnings:
                print("     note:", w)
        except Exception as e:
            print(friendly_error(e))
    print("\nBye!")


if __name__ == "__main__":
    main()
