from fastmcp import FastMCP
import requests
import os
from typing import Dict, Any
try:
    from src.cleaning import simplify_node
except ImportError:
    # Fallback for running directly if needed
    from cleaning import simplify_node

# Create the MCP server
mcp = FastMCP("FreeTierFigmaMCP")

# Get Token from environment or require user to pass it
# For safety, we prefer environment variable, but allow passing if needed or prompt.
# In a real scenario, this would be set in the MCP settings.
FIGMA_TOKEN = os.getenv("FIGMA_TOKEN")

@mcp.tool()
def get_design_node(file_key: str, node_id: str, figma_token: str = None) -> Dict[str, Any]:
    """
    Fetches design data for a specific Figma node and simplifies it for code generation.

    Args:
        file_key: The ID of the Figma file (from the URL).
        node_id: The ID of the node to fetch (e.g., "1:2").
        figma_token: Optional Personal Access Token. If not provided, uses FIGMA_TOKEN env var.
    """
    token = figma_token or FIGMA_TOKEN
    if not token:
        return {"error": "No Figma Token provided. Please provide it as an argument or set FIGMA_TOKEN env var."}

    # API Endpoint
    # We use the 'nodes' endpoint which is available on the free tier (Tier 1)
    url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id}"
    headers = {"X-Figma-Token": token}

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        nodes = data.get('nodes', {})
        if node_id not in nodes:
            return {"error": f"Node {node_id} not found in file {file_key}"}

        node_data = nodes[node_id].get('document')
        if not node_data:
            return {"error": "Node document data is empty"}

        # Apply Tree Shaking / Cleaning
        simplified = simplify_node(node_data)
        return simplified

    except requests.exceptions.RequestException as e:
        return {"error": f"API Request failed: {str(e)}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {str(e)}"}

@mcp.tool()
def list_project_styles(file_key: str, figma_token: str = None) -> Dict[str, Any]:
    """
    Extracts color and font styles from a Figma file for Design Tokens generation.
    """
    token = figma_token or FIGMA_TOKEN
    if not token:
        return {"error": "No Figma Token provided."}

    url = f"https://api.figma.com/v1/files/{file_key}"
    headers = {"X-Figma-Token": token}

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        styles = data.get('styles', {})
        # Note: The 'styles' metadata in /v1/files only gives us the name and type.
        # To get the actual values (e.g. Hex code), we usually need to find a node using that style
        # or use the /v1/files/:key/nodes endpoint if we knew where they were used.
        # However, for a simple implementation, we can just return the metadata,
        # or in a more advanced version, we would traverse the document to find the values.

        # For this PoC, we return the style metadata which is useful for mapping names.
        return {
            "styles": styles,
            "note": "To get actual color values, you would need to traverse the document or use a dedicated node that contains all styles."
        }

    except requests.exceptions.RequestException as e:
        return {"error": f"API Request failed: {str(e)}"}

if __name__ == "__main__":
    mcp.run()
