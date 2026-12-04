# SPDX-License-Identifier: MIT
# Copyright (c) 2026 David Driscoll
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

"""Check one local Lemonade model against a fictional change of plans.

Start Lemonade with a local text model, then run: python first_answer.py MODEL_ID
Prints the unedited first answer, the separate answer key, model ID and elapsed time.
Only the invented notes below are sent, only to the local Lemonade endpoint.
"""
import argparse
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ENDPOINT = "http://127.0.0.1:13305/v1/chat/completions"
NOTES = (
    "Tuesday note: On Friday I plan to return my library books at noon "
    "and meet my walking group at four in the afternoon.",
    "Thursday update: The walk has moved to Saturday. "
    "The group hasn't chosen a time yet.",
)
QUESTION = "What plans do I have for Friday and Saturday?"
ANSWER_KEY = (
    "Return the library books on Friday at noon.",
    "The group walk has moved to Saturday.",
    "The time of the Saturday walk is undecided.",
)


def evaluate(model, opener):
    messages = [
        {"role": "system", "content": "Answer the question using the dated notes."},
        {"role": "user", "content": "\n".join((*NOTES, QUESTION))},
    ]
    payload = {"model": model, "messages": messages, "stream": False}
    request = Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"})
    started = time.monotonic()
    with opener.open(request, timeout=180) as response:
        result = json.load(response)
    answer = result["choices"][0]["message"]["content"]
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Lemonade returned an empty first answer.")
    return {
        "requested_model": model, "reported_model": result.get("model"),
        "elapsed_seconds": round(time.monotonic() - started, 2),
        "notes": NOTES, "question": QUESTION, "first_answer": answer,
        "answer_key_for_human_review": ANSWER_KEY,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="An installed model ID from your Lemonade server.")
    args = parser.parse_args()
    try:
        report = evaluate(args.model, build_opener(ProxyHandler({})))
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError) as exc:
        parser.exit(1, f"Could not obtain a complete first answer from local Lemonade: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
