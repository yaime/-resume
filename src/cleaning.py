from typing import Dict, Any, List

def _simplify_color(color: Dict[str, float], opacity: float = 1.0) -> Dict[str, Any]:
    """
    Converts Figma color (0-1) to integer (0-255).
    """
    r = int(color.get('r', 0) * 255)
    g = int(color.get('g', 0) * 255)
    b = int(color.get('b', 0) * 255)
    a = color.get('a', 1.0) * opacity
    return {'r': r, 'g': g, 'b': b, 'a': round(a, 2), 'hex': f"#{r:02x}{g:02x}{b:02x}"}

def simplify_node(node: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively simplifies a Figma node JSON structure.
    """
    # 1. Base Structure
    simple = {
        'id': node.get('id'),
        'name': node.get('name'),
        'type': node.get('type'),
    }

    # 2. Layout Properties (Only for Frame/Instance/Component)
    # Check if layoutMode exists to identify auto-layout frames
    if 'layoutMode' in node:
        simple['layout'] = {
            'mode': node.get('layoutMode'),
            'gap': node.get('itemSpacing', 0),
            'justify': node.get('primaryAxisAlignItems', 'MIN'),
            'align': node.get('counterAxisAlignItems', 'MIN'),
            'padding': {
                't': node.get('paddingTop', 0),
                'r': node.get('paddingRight', 0),
                'b': node.get('paddingBottom', 0),
                'l': node.get('paddingLeft', 0)
            },
            'grow': node.get('layoutGrow', 0),
            'align_self': node.get('layoutAlign', 'INHERIT')
        }

    # 3. Style Extraction (Fills - Solid Color only)
    fills = node.get('fills', [])
    if fills:
        valid_fills = []
        for fill in fills:
             if fill.get('visible', True) is not False and fill.get('type') == 'SOLID':
                 color = fill.get('color')
                 opacity = fill.get('opacity', 1.0)
                 if color:
                     valid_fills.append(_simplify_color(color, opacity))
        if valid_fills:
            simple['fills'] = valid_fills

    # 4. Typography
    if node.get('type') == 'TEXT':
        style = node.get('style', {})
        simple['typography'] = {
            'fontFamily': style.get('fontFamily'),
            'fontWeight': style.get('fontWeight'),
            'fontSize': style.get('fontSize'),
            'textAlign': style.get('textAlignHorizontal'),
            'text': node.get('characters', '')
        }

    # 5. Component Info
    if 'componentId' in node:
        simple['componentId'] = node['componentId']

    # 6. Recursive Children
    children = node.get('children', [])
    if children:
        simple['children'] = [simplify_node(child) for child in children]

    return simple
