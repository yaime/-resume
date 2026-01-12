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

    # 4. Strokes (Borders)
    strokes = node.get('strokes', [])
    if strokes:
        valid_strokes = []
        for stroke in strokes:
            if stroke.get('visible', True) is not False and stroke.get('type') == 'SOLID':
                color = stroke.get('color')
                opacity = stroke.get('opacity', 1.0)
                if color:
                    valid_strokes.append(_simplify_color(color, opacity))
        if valid_strokes:
            simple['borders'] = {
                'weight': node.get('strokeWeight', 0),
                'colors': valid_strokes,
                'align': node.get('strokeAlign', 'INSIDE'),
                'radius': node.get('cornerRadius', 0)
            }
            # Handle individual corner radii
            if 'rectangleCornerRadii' in node:
                simple['borders']['radii'] = node['rectangleCornerRadii']

    # 5. Effects (Shadows)
    effects = node.get('effects', [])
    if effects:
        valid_effects = []
        for effect in effects:
            if effect.get('visible', True) is not False and effect.get('type') in ['DROP_SHADOW', 'INNER_SHADOW']:
                color = effect.get('color')
                if color:
                    simple_color = _simplify_color(color, 1.0)
                    valid_effects.append({
                        'type': effect.get('type'),
                        'color': simple_color,
                        'offset': effect.get('offset', {'x': 0, 'y': 0}),
                        'radius': effect.get('radius', 0),
                        'spread': effect.get('spread', 0)
                    })
        if valid_effects:
            simple['shadows'] = valid_effects

    # 6. Typography
    if node.get('type') == 'TEXT':
        style = node.get('style', {})
        simple['typography'] = {
            'fontFamily': style.get('fontFamily'),
            'fontWeight': style.get('fontWeight'),
            'fontSize': style.get('fontSize'),
            'textAlign': style.get('textAlignHorizontal'),
            'lineHeight': style.get('lineHeightPx'),
            'letterSpacing': style.get('letterSpacing'),
            'text': node.get('characters', '')
        }

    # 7. Component Info
    if 'componentId' in node:
        simple['componentId'] = node['componentId']

    # 8. Recursive Children
    children = node.get('children', [])
    if children:
        simple['children'] = [simplify_node(child) for child in children]

    return simple
