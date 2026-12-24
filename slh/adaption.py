"""Ask a hosted model on Adaption for an answer in a fixed JSON format."""

import json
import os
import time

import httpx

URL = "https://api.prod.adaptionlabs.ai/api/v1/chat/completions"
KEY_NAME = "ADAPTION_API_KEY"
RETRY = {429, 500, 502, 503, 504}


class AIUnavailable(Exception):
    """The model could not be used. The reason is one word and never contains what was sent."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class Adaption:
    def __init__(self, key: str | None = None, transport: httpx.BaseTransport | None = None, tries: int = 3):
        self._key = key if key is not None else os.environ.get(KEY_NAME, "")
        self._transport, self._tries = transport, tries

    @property
    def ready(self) -> bool:
        return bool(self._key)

    def ask(self, model: str, system: str, user: str, schema: dict, *, effort: str | None = None,
            max_tokens: int = 4000, timeout: float = 60.0) -> dict:
        """Return the model's answer as a dict that follows `schema`, or raise AIUnavailable.

        `timeout` is the time for all tries together, in seconds.
        """
        if not self._key:
            raise AIUnavailable("no-key")
        body = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "answer", "strict": True, "schema": schema}},
            "temperature": 0,
            "max_completion_tokens": max_tokens,
            "store": False,
        }
        if effort:
            body["reasoning_effort"] = effort
        reply = self._send(body, timeout)
        try:
            choice = reply.json()["choices"][0]
            if choice.get("finish_reason") == "length":
                raise AIUnavailable("too-long")
            answer = json.loads(choice["message"]["content"])
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            raise AIUnavailable("bad-answer") from None
        if not isinstance(answer, dict) or not set(schema.get("required", [])) <= set(answer):
            raise AIUnavailable("bad-answer")
        return answer

    def _send(self, body: dict, timeout: float) -> httpx.Response:
        reason, end = "network", time.monotonic() + timeout
        with httpx.Client(transport=self._transport) as client:
            for attempt in range(self._tries):
                wait = 2.0**attempt
                try:
                    reply = client.post(URL, json=body, headers={"Authorization": f"Bearer {self._key}"},
                                        timeout=end - time.monotonic())
                except httpx.HTTPError:
                    reason = "network"
                else:
                    if reply.status_code == 200:
                        return reply
                    reason = f"http-{reply.status_code}"
                    if reply.status_code not in RETRY:
                        break
                    asked = reply.headers.get("retry-after", "")
                    wait = min(float(asked), 20.0) if asked.isdigit() else wait
                if attempt + 1 == self._tries or time.monotonic() + wait + 1 > end:
                    break
                time.sleep(wait)
        raise AIUnavailable(reason) from None
