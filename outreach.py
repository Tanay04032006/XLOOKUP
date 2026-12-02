"""Prepare an account prompt and audit the saved outreach drafts."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
MODEL_RULES = """Draft three sample B2B outreach messages: an initial email and two follow-ups.
Write to the target function without inventing a recipient. Use a subject and body for each.
Use the supplied public signal verbatim as the first sentence of the initial body, then
offer a practical next step as a question, example, or hypothesis. The follow-ups can
add a concrete example or close the loop. Preserve the period, scope, and qualifiers.
Use the project scenario as context, never as evidence that the account has a specific problem.
Introduce no additional company facts, numbers, names of people, claimed customers, or promises.
Return JSON with an id and a messages array. Each message has subject and body fields."""


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def priority_ids(accounts):
    def score(account):
        revenue = account[5]
        scale = 1 + sum(revenue >= floor for floor in (5, 10, 20, 50))
        return 10 * account[9] + 6 * account[10] + 4 * scale

    ranked = sorted(accounts, key=lambda account: (-score(account), account[0]))
    return {account[0] for account in ranked[:8]}


def build_prompt(account, role):
    return MODEL_RULES + "\n\n" + json.dumps({
        "id": account[0],
        "company": account[1],
        "industry": account[2],
        "target_function": role,
        "public_signal": account[6],
        "signal_source_url": account[8] or account[7],
        "project_scenario": "A hypothetical workflow for tracking retail or field-sales exceptions.",
    }, indent=2, ensure_ascii=False)


def audit(accounts, sequences):
    by_id = {account[0]: account for account in accounts}
    if len(accounts) != 20 or len(by_id) != 20:
        raise ValueError("Expected 20 unique researched accounts")
    for account in accounts:
        for source in (account[7], account[8] or account[7]):
            url = urlsplit(source)
            if url.scheme != "https" or not url.netloc:
                raise ValueError(f"Missing public source URL for {account[0]}")

    expected = priority_ids(accounts)
    actual = {sequence["id"] for sequence in sequences}
    if actual != expected or len(actual) != len(sequences):
        raise ValueError("Expected exactly one sequence per default priority account")

    for sequence in sequences:
        account = by_id[sequence["id"]]
        signal = account[6]
        messages = sequence["messages"]
        if len(messages) != 3 or not sequence.get("review", "").strip():
            raise ValueError(f"Incomplete sequence or review for {account[0]}")
        for index, message in enumerate(messages):
            subject = message["subject"].strip()
            body = message["body"].strip()
            if index == 0:
                if not body.startswith(signal + " "):
                    raise ValueError(f"Missing approved signal for {account[0]}")
                body = body.removeprefix(signal).strip()
            if not subject or not body or len(message["body"].split()) > 75:
                raise ValueError(f"Empty or overlong message for {account[0]}")
            if re.search(r"\d", subject + body):
                raise ValueError(f"Number outside the approved signal for {account[0]}")
            if re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", subject + body):
                raise ValueError(f"Unexpected email address for {account[0]}")
    return sum(len(sequence["messages"]) for sequence in sequences)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prompt = commands.add_parser("prompt", help="print a prompt to paste into GPT or Claude")
    prompt.add_argument("account_id")
    prompt.add_argument("--role", help="target function for an account without sample drafts")
    commands.add_parser("audit", help="check sample sequences against the research snapshot")
    args = parser.parse_args()
    accounts = read_json(ROOT / "accounts.json")
    outreach = read_json(ROOT / "outreach.json")

    if args.command == "audit":
        try:
            count = audit(accounts, outreach)
        except ValueError as error:
            parser.error(str(error))
        print(f"Checked {len(accounts)} research rows and {count} messages across {len(outreach)} priority accounts.")
        return

    by_id = {account[0]: account for account in accounts}
    account_id = args.account_id.upper()
    if account_id not in by_id:
        parser.error(f"Unknown account ID {account_id}")
    role = args.role or next(
        (sequence["role"] for sequence in outreach if sequence["id"] == account_id), None
    )
    if not role:
        parser.error("Pass --role with a target function for this account")
    print(build_prompt(by_id[account_id], role))


if __name__ == "__main__":
    main()
