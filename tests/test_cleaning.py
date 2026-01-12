import json
from src.cleaning import simplify_node

def test_simplify_node_basic():
    """Test basic node simplification."""
    raw = {
        "id": "1:2",
        "name": "Test Frame",
        "type": "FRAME",
        "layoutMode": "VERTICAL",
        "itemSpacing": 10,
        "primaryAxisAlignItems": "CENTER",
        "counterAxisAlignItems": "MIN",
        "paddingTop": 20,
        "paddingRight": 20,
        "paddingBottom": 20,
        "paddingLeft": 20,
        "fills": [
            {
                "type": "SOLID",
                "visible": True,
                "color": {"r": 0.5, "g": 0.5, "b": 0.5, "a": 1.0}
            }
        ],
        "children": [],
        "vectorPaths": ["some enormous string"],
        "absoluteBoundingBox": {"x": 100, "y": 100, "width": 500, "height": 500}
    }

    simplified = simplify_node(raw)

    assert simplified['id'] == "1:2"
    assert simplified['name'] == "Test Frame"
    assert simplified['type'] == "FRAME"

    # Check layout
    assert simplified['layout']['mode'] == "VERTICAL"
    assert simplified['layout']['gap'] == 10
    assert simplified['layout']['padding']['t'] == 20

    # Check fills
    assert len(simplified['fills']) == 1
    assert simplified['fills'][0]['hex'] == "#7f7f7f"

    # Check tree shaking (removed fields)
    assert 'vectorPaths' not in simplified
    assert 'absoluteBoundingBox' not in simplified

def test_simplify_node_recursion():
    """Test recursive simplification."""
    raw = {
        "id": "1:1",
        "name": "Root",
        "type": "FRAME",
        "children": [
            {
                "id": "1:2",
                "name": "Child",
                "type": "TEXT",
                "characters": "Hello",
                "style": {
                    "fontFamily": "Inter",
                    "fontWeight": 400,
                    "fontSize": 16,
                    "textAlignHorizontal": "LEFT"
                }
            }
        ]
    }

    simplified = simplify_node(raw)

    assert len(simplified['children']) == 1
    child = simplified['children'][0]
    assert child['type'] == "TEXT"
    assert child['typography']['text'] == "Hello"
    assert child['typography']['fontSize'] == 16
