"""Temperature controls how adventurous the next word can be."""
from chatbot import make_model

prompt = "Invent a name for a robot cat. Reply with the name only."
for temperature in (0.0, 1.5):
    names = [make_model("ollama", temperature=temperature, seed=seed)
             .invoke(prompt).content.strip() for seed in range(1, 6)]
    print(f"temperature {temperature}: {names}")
