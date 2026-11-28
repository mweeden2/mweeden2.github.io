# Matt Weeden
# 11/30/2020

# This script generates matches for a secret santa drawing.
#
# people file format, one person per line:
#   <name> [names this person must not draw ...]
# A person never draws themselves, so there's no need to list them.
#
# Each link carries its recipient's name, base64url-encoded, after the "#".
# The page decodes it, so index.html never needs editing.

import argparse
import base64
import random
import sys

DEFAULT_BASE_URL = "https://mweeden2.github.io/q/"
MAX_ATTEMPTS = 10000


def read_people(path):
    people = {}
    with open(path, "r") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            name = parts[0].lower()
            people[name] = {p.lower() for p in parts[1:]} | {name}
    return people


def draw(people):
    givers = list(people)
    for _ in range(MAX_ATTEMPTS):
        recipients = givers[:]
        random.shuffle(recipients)
        if all(r not in people[g] for g, r in zip(givers, recipients)):
            return list(zip(givers, recipients))
    sys.exit("No valid draw found after %d tries. Are the exclusions too strict?" % MAX_ATTEMPTS)


def encode(name):
    return base64.urlsafe_b64encode(name.capitalize().encode("utf-8")).decode("ascii").rstrip("=")


def main():
    parser = argparse.ArgumentParser(description="This script generates matches for a secret santa drawing.")
    parser.add_argument("person_file", help="person file")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL,
                        help="page URL to build links from (e.g. http://localhost:8000/ for local testing)")
    args = parser.parse_args()

    for giver, recipient in draw(read_people(args.person_file)):
        print(giver.capitalize(), "%s#%s" % (args.base_url, encode(recipient)))


if __name__ == "__main__":
    main()
