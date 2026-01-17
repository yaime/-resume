import argparse
import os
import sys
import json
import requests
from src.server import get_design_node, export_asset

def main():
    parser = argparse.ArgumentParser(description="Headless Figma Design Delivery CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Inspect Command
    inspect_parser = subparsers.add_parser("inspect", help="Fetch and simplify a Figma node JSON")
    inspect_parser.add_argument("file_key", help="Figma File Key")
    inspect_parser.add_argument("node_id", help="Figma Node ID (e.g. 1:2)")

    # Download Command
    download_parser = subparsers.add_parser("download", help="Download a node as an asset (SVG/PNG)")
    download_parser.add_argument("file_key", help="Figma File Key")
    download_parser.add_argument("node_id", help="Figma Node ID (e.g. 1:2)")
    download_parser.add_argument("--format", default="svg", help="Format (svg, png, jpg, pdf)")
    download_parser.add_argument("--output", "-o", help="Output filename")

    args = parser.parse_args()

    token = os.getenv("FIGMA_TOKEN")
    if not token:
        print("Error: FIGMA_TOKEN environment variable not set.", file=sys.stderr)
        sys.exit(1)

    if args.command == "inspect":
        result = get_design_node(args.file_key, args.node_id, figma_token=token)
        print(json.dumps(result, indent=2))

    elif args.command == "download":
        print(f"Fetching asset URL for {args.node_id}...", file=sys.stderr)
        result = export_asset(args.file_key, args.node_id, format=args.format, figma_token=token)

        if "error" in result:
            print(f"Error: {result['error']}", file=sys.stderr)
            sys.exit(1)

        url = result.get("url")
        if not url:
             print("Error: No URL returned.", file=sys.stderr)
             sys.exit(1)

        print(f"Downloading from {url}...", file=sys.stderr)
        try:
            filename = args.output or f"{args.node_id.replace(':', '_')}.{args.format}"
            with requests.get(url, stream=True) as r:
                r.raise_for_status()
                with open(filename, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            print(f"Saved to {filename}")

        except Exception as e:
            print(f"Download failed: {e}", file=sys.stderr)
            sys.exit(1)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
