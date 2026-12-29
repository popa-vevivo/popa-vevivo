"""Bake the dashboard's motion into GIF frames for GitHub image viewers."""

from io import BytesIO
from math import cos, tau
from xml.etree import ElementTree as ET

from cairosvg import svg2png
from PIL import Image

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
FRAME_COUNT = 20
FRAME_MS = 160


def element(tag, **attributes):
    return ET.Element(
        f"{{{SVG}}}{tag}",
        {key.replace("_", "-"): str(value) for key, value in attributes.items()},
    )


def by_class(svg, name):
    return [node for node in svg.iter() if name in node.get("class", "").split()]


def outline(box, color, opacity=1, width=2.5):
    attributes = {key: box.attrib[key] for key in ("x", "y", "width", "height", "rx")}
    return element("rect", **attributes, fill="none", stroke=color,
                   stroke_width=width, stroke_opacity=opacity)


def add_motion(svg, card, frame, accent):
    progress = frame / FRAME_COUNT
    if card == "focus":
        dot = by_class(svg, "focus")[0]
        cx, cy = dot.get("cx"), dot.get("cy")
        svg.append(element("circle", cx=cx, cy=cy, r=7 + progress * 13, fill="none",
                           stroke=accent, stroke_width=2, stroke_opacity=1 - progress))
        dot.set("r", str(6 + (1 - cos(progress * tau))))
        return

    if card in ("stack", "stats"):
        groups = by_class(svg, "chip" if card == "stack" else "metric")
        active = groups[int(len(groups) * progress)]
        box = active.find(f"{{{SVG}}}rect")
        active.append(outline(box, accent))
        return

    if card == "languages" and svg.find(f".//{{{SVG}}}clipPath[@id='track']") is not None:
        reflection = element("g", clip_path="url(#track)")
        x = 26 - 120 + 888 * progress
        for offset, opacity in ((0, ".12"), (22, ".2"), (40, ".34")):
            reflection.append(element("rect", x=x + offset, y=90, width=23, height=24,
                                      fill="#FFFFFF", opacity=opacity))
        svg.append(reflection)
        return

    if card == "activity":
        cells = by_class(svg, "ping")
        if cells:
            active = cells[min(len(cells) - 1, int(progress * len(cells)))]
            opacity = .55 + .45 * (1 - cos(progress * tau)) / 2
            svg.append(outline(active, accent, opacity, width=2))
            return

    # The header can still animate before a new profile has any language or activity data.
    svg.append(element("circle", cx=776 + 17 * progress, cy=35, r=4,
                       fill=accent, opacity=1 - progress))


def animated_gif(svg_text, card, accent):
    frames = []
    for index in range(FRAME_COUNT):
        svg = ET.fromstring(svg_text)
        # Motion is applied explicitly for each frame to keep the export deterministic.
        for style in svg.findall(f"{{{SVG}}}style"):
            svg.remove(style)
        add_motion(svg, card, index, accent)
        image = svg2png(bytestring=ET.tostring(svg, encoding="utf-8"))
        with Image.open(BytesIO(image)) as frame:
            frames.append(frame.convert("RGBA"))

    output = BytesIO()
    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:],
                   loop=0, duration=FRAME_MS, disposal=1, optimize=True)
    return output.getvalue()
