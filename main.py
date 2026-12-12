
import argparse
import json

from dotenv import load_dotenv

from src.wandermate_ai.agent import answer_question
from src.wandermate_ai.repository import make_repository
from src.wandermate_ai.tools import analyze_schedule, get_trip


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description='WanderMate AI: first tool-calling vertical slice')
    parser.add_argument('--demo', action='store_true', help='Offline demo, no API key required')
    parser.add_argument('--trip', default='demo-tokyo', help='Trip identifier')
    parser.add_argument('--question', help='Ask the LLM about a trip (requires OPENAI_API_KEY)')
    args = parser.parse_args()
    repository = make_repository()
    if args.demo:
        print('TRIP DATA (from repository tool)')
        print(json.dumps(get_trip(repository, args.trip), indent=2))
        print('\nSCHEDULE ANALYSIS (deterministic Python)')
        print(json.dumps(analyze_schedule(repository, args.trip), indent=2))
    elif args.question:
        print(answer_question(repository, args.question))
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
