"""Write the AI mishearings with more room for the model's answer than eval.ask_ai gives it.

uv run python -X utf8 -m eval.write_mishearings

The locked eval.ask_ai allows 4,000 tokens for each answer. The mishearing model can use them all up before it
starts to write, so the step never finishes. This script uses the same model, names, instructions, answer format
and number of tries. Only the answer limit and the time that goes with it are larger.

It needs ADAPTION_API_KEY. It sends no published case and leaves ai_new.json and every locked file as they are.
"""

from eval import ask_ai, guards
from slh.adaption import Adaption, AIUnavailable

ANSWER_LIMIT = 16_000  # tokens; eval.ask_ai already gives the guessing model this much
SECONDS = 240.0


class Roomier(Adaption):
    def ask(self, model: str, system: str, user: str, schema: dict, **options) -> dict:
        try:
            return super().ask(model, system, user, schema,
                               **{**options, "max_tokens": ANSWER_LIMIT, "timeout": SECONDS})
        except AIUnavailable as error:
            print("one batch failed:", error.reason, flush=True)  # one word, never what was sent
            raise


def main() -> None:
    guards.require_lock()
    if ask_ai.MISHEARD.exists():
        raise SystemExit("the mishearings are already written; nothing was sent")
    names = ask_ai.names_to_mishear(ask_ai.load())
    pairs = ask_ai.mishear_all(Roomier(), names)
    ask_ai.save(ask_ai.MISHEARD, {"written_by": ask_ai.MISHEARING_MODEL, "asked": len(names),
                                  "answer_limit": ANSWER_LIMIT, "pairs": pairs})
    print(f"the mishearings are written: {len(pairs)} of {len(names)} names")


if __name__ == "__main__":
    main()
