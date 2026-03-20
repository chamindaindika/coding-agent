from pathlib import Path

class PromptLoader:

    @staticmethod
    def load(name: str) -> str:
        path = Path(f"app/prompts/{name}.txt")
        return path.read_text()