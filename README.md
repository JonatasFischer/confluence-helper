# Confluence Knowledge Harvester (AWS Bedrock Edition)

This tool extracts, analyzes, and structures knowledge from Confluence using Selenium (via Remote Debugging) and AWS Bedrock (Claude 3 Haiku).

## Prerequisites

1.  **Python 3.10+**
2.  **Microsoft Edge**
3.  **msedgedriver** (compatible with your Edge version) in your system PATH.
4.  **AWS Credentials** with access to Bedrock and the `anthropic.claude-3-haiku-20240307-v1:0` model.

## Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Configure AWS Credentials:
    *   **Option A:** Set environment variables in a `.env` file or export them:
        ```env
        AWS_ACCESS_KEY_ID=AKIA...
        AWS_SECRET_ACCESS_KEY=wJal...
        AWS_DEFAULT_REGION=us-east-1
        ```
    *   **Option B:** Use `aws configure` to set up your `~/.aws/credentials` file.

## Execution Instructions

### 1. Start Microsoft Edge in Debug Mode

Close all existing Edge windows. Open a terminal and run the following command depending on your OS:

**Windows:**
```cmd
start msedge --remote-debugging-port=9222 --user-data-dir="C:\edge_debug"
```

**macOS:**
```bash
/Applications/Microsoft\ Edge.app/Contents/MacOS/Microsoft\ Edge --remote-debugging-port=9222 --user-data-dir="/tmp/edge_debug"
```

**Linux:**
```bash
microsoft-edge --remote-debugging-port=9222 --user-data-dir="/tmp/edge_debug"
```

### 2. Navigate to Confluence

In the opened Edge window, navigate to the Confluence page you want to start harvesting from. Log in if necessary.

### 3. Run the Harvester

Run the script providing the start URL:

```bash
python main.py "https://your-confluence-domain.com/wiki/spaces/SPACE/pages/12345/Page+Title"
```

**Optional Arguments:**
*   `--depth`: Maximum recursion depth (default: 3).
*   `--port`: Edge remote debugging port (default: 9222).

## Output

The script will generate `confluence_report.json` containing the knowledge graph and save data to `confluence_knowledge.db` (SQLite).
