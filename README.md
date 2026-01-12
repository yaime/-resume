# Headless Design Delivery Toolkit

This project implements a "Headless" Design-to-Code automation workflow for Figma, bypassing the need for the paid "Dev Mode". It uses a custom Model Context Protocol (MCP) server to fetch and simplify Figma design data, allowing AI coding assistants (like Cursor, Windsurf, or Claude Code) to generate high-quality code directly from the design source.

## Features

- **Cost-Free**: Uses the standard (free/Tier 1) Figma REST API.
- **AI-Native**: Data is "Tree Shaken" (cleaned) to minimize token usage and optimized for LLM comprehension.
- **Customizable**: Full control over how design properties map to code via `.cursorrules`.
- **Private**: Run your own MCP server; no third-party SaaS middleware.

## Prerequisites

- Python 3.10+
- A Figma Account (Free tier is fine)
- An AI IDE that supports MCP (e.g., Cursor, Windsurf) or an MCP client.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Get a Figma Personal Access Token**:
    - Go to Figma -> Settings -> Account -> Personal access tokens.
    - Create a new token.

3.  **Configure Environment**:
    - Copy `.env.example` to `.env` (optional, or pass token directly).
    ```bash
    cp .env.example .env
    # Edit .env and add your FIGMA_TOKEN
    ```

## Usage

### Running the MCP Server locally

You can run the server directly:

```bash
python src/server.py
```

However, to use it with Cursor, you typically configure it in the Cursor settings or use a stdio transport command.

**Cursor Configuration (example):**

1.  Open Cursor Settings -> Features -> MCP.
2.  Add a new MCP Server:
    - **Type**: `stdio`
    - **Command**: `uv run src/server.py` (or `python src/server.py` if using venv)

### Using in AI Chat

Once the server is connected, you can ask the AI to fetch design data:

> "@Figma Fetch the design for node `123:456` from file `ByKeyHere` and generate a React component."

The AI will:
1.  Call `get_design_node`.
2.  Receive a simplified JSON structure (cleaned of vector paths and noise).
3.  Read `.cursorrules` to understand your project's component mapping.
4.  Generate the code.

## Project Structure

- `src/server.py`: The MCP Server implementation using `fastmcp`.
- `src/cleaning.py`: The "Tree Shaking" logic to simplify Figma JSON.
- `.cursorrules`: Instructions for the AI on how to interpret the data.
- `docs/RESEARCH_REPORT.md`: The architectural deep dive explaining the theory behind this tool.

## Testing

Run the included tests to verify the cleaning logic:

```bash
pytest
```
