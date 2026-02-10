import argparse
import os
import boto3
from dotenv import load_dotenv

from confluence_harvester.orchestrator import Harvester

def main():
    # Load environment variables
    load_dotenv()

    # Check for AWS Credentials
    # Boto3 will look in env vars, ~/.aws/credentials, etc.
    # We can do a quick check to see if we can create a session.
    try:
        boto3.Session().get_credentials()
        # Note: get_credentials() might return None if no credentials found, depending on config.
        # But for now, we just rely on standard boto3 behavior.
        # If explicit check is needed:
        if not os.getenv("AWS_ACCESS_KEY_ID") and not os.getenv("AWS_PROFILE"):
             print("Note: AWS_ACCESS_KEY_ID/AWS_PROFILE not found in env. Ensure AWS credentials are configured.")
    except Exception:
        print("Warning: Could not initialize AWS Session. Ensure AWS credentials are configured.")

    # Parse arguments
    parser = argparse.ArgumentParser(description="Confluence Knowledge Harvester (Claude 3 Haiku / Bedrock)")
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
