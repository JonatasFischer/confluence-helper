import argparse
import os
from dotenv import load_dotenv

from confluence_harvester.orchestrator import Harvester

def main():
    # Load environment variables (API keys)
    load_dotenv()

    # Check for OpenAI API Key
    if not os.getenv("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY not found in environment variables.")
        print("Please set it in a .env file or export it.")

    # Parse arguments
    parser = argparse.ArgumentParser(description="Confluence Knowledge Harvester")
    parser.add_argument("url", help="The starting URL of the Confluence space/page.")
    parser.add_argument("--depth", type=int, default=3, help="Maximum recursion depth (default: 3).")
    parser.add_argument("--port", type=int, default=9222, help="Edge remote debugging port (default: 9222).")

    args = parser.parse_args()

    # Initialize and run
    try:
        harvester = Harvester(start_url=args.url, max_depth=args.depth, debug_port=args.port)
        harvester.run()
    except Exception as e:
        print(f"Fatal error: {e}")

if __name__ == "__main__":
    main()
