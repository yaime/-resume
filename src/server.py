from fastmcp import FastMCP
import httpx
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
FIGMA_TOKEN = os.getenv("FIGMA_TOKEN")

@mcp.tool()
async def get_design_node(file_key: str, node_id: str, figma_token: str = None) -> Dict[str, Any]:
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
    url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id}"
    headers = {"X-Figma-Token": token}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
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

    except httpx.HTTPStatusError as e:
        return {"error": f"API Request failed: {e.response.status_code} {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"API Request failed: {str(e)}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {str(e)}"}

@mcp.tool()
async def list_project_styles(file_key: str, figma_token: str = None) -> Dict[str, Any]:
    """
    Extracts color and font styles from a Figma file for Design Tokens generation.
    """
    token = figma_token or FIGMA_TOKEN
    if not token:
        return {"error": "No Figma Token provided."}

    url = f"https://api.figma.com/v1/files/{file_key}"
    headers = {"X-Figma-Token": token}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()

        styles = data.get('styles', {})
        return {
            "styles": styles,
            "note": "To get actual color values, you would need to traverse the document or use a dedicated node that contains all styles."
        }

    except httpx.HTTPStatusError as e:
        return {"error": f"API Request failed: {e.response.status_code} {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"API Request failed: {str(e)}"}

@mcp.tool()
async def export_asset(file_key: str, node_id: str, format: str = "svg", figma_token: str = None) -> Dict[str, Any]:
    """
    Generates a download URL for a node (e.g., icon, illustration) as an image asset.

    Args:
        file_key: The ID of the Figma file.
        node_id: The ID of the node to export.
        format: The export format ('svg', 'png', 'jpg', 'pdf'). Default is 'svg'.
        figma_token: Optional Personal Access Token.
    """
    token = figma_token or FIGMA_TOKEN
    if not token:
        return {"error": "No Figma Token provided."}

    url = f"https://api.figma.com/v1/images/{file_key}"
    params = {
        "ids": node_id,
        "format": format
    }
    headers = {"X-Figma-Token": token}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()

        images = data.get('images', {})
        image_url = images.get(node_id)

        if not image_url:
            return {"error": "Could not generate image URL. Ensure the node exists."}

        return {
            "node_id": node_id,
            "format": format,
            "url": image_url,
            "instruction": "You can now download the asset from this URL."
        }

    except httpx.HTTPStatusError as e:
        return {"error": f"API Request failed: {e.response.status_code} {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"API Request failed: {str(e)}"}

if __name__ == "__main__":
    mcp.run()
