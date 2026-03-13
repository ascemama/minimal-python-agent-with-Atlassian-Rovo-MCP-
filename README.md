# Minimal Rovo MCP Python Agent

This project runs a Python agent that uses Atlassian Rovo MCP tools to answer:

`list confluence project`

## What Actually Starts

You do **not** start the Atlassian MCP server yourself.

What happens when you run `main.py`:

1. Python starts a local `mcp-remote` process with `npx.cmd`.
2. `mcp-remote` connects to Atlassian's remote MCP server at `https://mcp.atlassian.com/v1/mcp`.
3. If needed, `mcp-remote` opens a browser for Atlassian OAuth login.
4. The script lists the available Rovo tools.
5. The OpenAI agent uses those tools to answer the prompt.

So the only command you run is `python main.py`.

## Prerequisites

You need all of these installed on the machine:

- Python 3
- Node.js
- An OpenAI API key
- An Atlassian account that can authenticate to the Rovo MCP server

## Project Files

- `main.py`: starts the `mcp-remote` bridge, lists tools, then runs the agent
- `.env`: local configuration
- `.env.example`: example configuration
- `requirements.txt`: Python dependencies

## One-Time Setup

### 1. Create the virtual environment

```powershell
py -3 -m venv .venv
```

### 2. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Fill in `.env`

Create or edit `.env` with:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1
ROVO_MCP_URL=https://mcp.atlassian.com/v1/mcp
```

Notes:

- `OPENAI_API_KEY` is required.
- `OPENAI_MODEL` defaults to `gpt-4.1` in the code if omitted.
- `ROVO_MCP_URL` should normally stay `https://mcp.atlassian.com/v1/mcp`.

## How To Run

From the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

## First Run Behavior

On the first run, expect this:

1. `mcp-remote` may launch a browser window.
2. You log in to Atlassian and approve access if prompted.
3. After auth completes, the script continues automatically.
4. The local OAuth session is reused on later runs, so you usually do not need to log in again.

## Normal Output

The script should print:

1. `Available Rovo MCP tools:`
2. A filtered list of allowed Atlassian tools
3. `Agent response:`
4. The answer to the configured prompt

## Allowed Tools

The agent is restricted in code to this allowlist:

- `search`
- `fetch`
- `getConfluencePage`
- `getConfluenceSpaces`
- `getPagesInConfluenceSpace`
- `getConfluencePageFooterComments`
- `getConfluencePageInlineComments`

Important details:

- `listConfluenceSpaces` is not an actual tool exposed by the Atlassian MCP server in this environment.
- The correct available tool is `getConfluenceSpaces`.
- The correct page-listing tool name is `getPagesInConfluenceSpace`.

This restriction is enforced in `main.py` with an MCP tool allowlist, so the agent cannot use the other Jira or Confluence write tools exposed by the server.

## Important Clarification

You do **not** need to manually run `mcp-remote` first.

This line in `main.py` starts it for you:

```python
command="npx.cmd"
```

with arguments that launch:

```text
mcp-remote https://mcp.atlassian.com/v1/mcp --transport http-first --silent
```

## Troubleshooting

### Browser auth does not appear

Check:

- Node.js is installed and available in `PATH`
- your browser is allowed to open locally
- you are already signed into the correct Atlassian account

### `OPENAI_API_KEY must be set in .env`

Your `.env` file is missing the `OPENAI_API_KEY` value.

### The script hangs on first run

That is usually Atlassian OAuth waiting for browser login. Complete the login flow in the opened browser window.

### `npx.cmd` is not found

Node.js is not installed correctly or not available in `PATH`.

### I want to change the prompt

Edit this line in `main.py`:

```python
PROMPT = "your prompt here"
```

## Quick Start

If everything is already installed, the full run is:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```
