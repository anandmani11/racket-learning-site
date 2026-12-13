import base64
from urllib.parse import quote

class RacketImage:
    def __init__(self, width, height, inner_svg):
        self.width = width
        self.height = height
        self.inner_svg = inner_svg

    def to_svg(self):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">'
            f'{self.inner_svg}</svg>'
        )

    def to_data_url(self):
        encoded = base64.b64encode(self.to_svg().encode("utf-8")).decode("ascii")
        return f"data:image/svg+xml;base64,{encoded}"

def _style_attrs(mode, color):
    m = str(mode).lower()
    if m == "solid":
        return f'fill="{color}" stroke="none"'
    elif m == "outline":
        return f'fill="none" stroke="{color}" stroke-width="2"'
    raise ValueError(f"Expected 'solid' or 'outline', given {mode}")

def circle(radius, mode, color):
    diameter = radius * 2
    style = _style_attrs(mode, color)
    r = radius - 1 if str(mode).lower() == "outline" else radius
    svg_value = f'<circle cx="{radius}" cy="{radius}" r="{r}" {style} />'
    return RacketImage(diameter, diameter, svg_value)
