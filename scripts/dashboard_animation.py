"""Bake the dashboard's motion into GIF frames for GitHub image viewers."""

from io import BytesIO
from math import cos, tau
from xml.etree import ElementTree as ET

from cairosvg import svg2png
from PIL import Image

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
FRAME_COUNT = 32
FRAME_MS = 130
TRANSPARENT_INDEX = 255


def element(tag, **attributes):
    return ET.Element(
        f"{{{SVG}}}{tag}",
        {key.replace("_", "-"): str(value) for key, value in attributes.items()},
    )


def by_class(svg, name):
    return [node for node in svg.iter() if name in node.get("class", "").split()]


def outline(box, color, opacity, width=2):
    attributes = {key: box.attrib[key] for key in ("x", "y", "width", "height", "rx")}
    return element("rect", **attributes, fill="none", stroke=color,
                   stroke_width=width, stroke_opacity=opacity)


def focus_motion(svg, progress):
    for index, dot in enumerate(by_class(svg, "focus")):
        phase = (progress + index * .48) % 1
        color = dot.get("fill")
        for delay in (0, .17):
            wave = (phase + delay) % 1
            alpha = .80 * (1 - cos(wave * tau)) / 2 * (1 - wave)
            svg.append(element("circle", cx=dot.get("cx"), cy=dot.get("cy"), r=6 + 15 * wave,
                               fill="none", stroke=color, stroke_width=2, stroke_opacity=alpha))
        dot.set("r", str(5.5 + 1.7 * (1 - cos(phase * tau)) / 2))

    for index, signal in enumerate(by_class(svg, "focus-signal")):
        phase = (progress + index * .48) % 1
        points = [tuple(map(float, point.split(","))) for point in signal.get("points").split()]
        start_x, end_x = points[0][0], points[-1][0]
        x = start_x + (end_x - start_x) * phase
        for (left_x, left_y), (right_x, right_y) in zip(points, points[1:]):
            if x <= right_x:
                y = left_y + (right_y - left_y) * (x - left_x) / (right_x - left_x)
                svg.append(element("circle", cx=x, cy=y, r=3.5,
                                   fill=signal.get("stroke"), opacity=(1 - cos(phase * tau)) / 2))
                break


def stack_motion(svg, progress, accent):
    chips = by_class(svg, "chip")
    position = progress * len(chips) - .5
    for index, chip in enumerate(chips):
        glow = max(0, 1 - abs(index - position))
        if glow <= 0:
            continue
        box = chip.find(f"{{{SVG}}}rect")
        chip.append(outline(box, accent, .62 * glow))
        x, y = (float(box.get(attribute)) for attribute in ("x", "y"))
        chip.append(element("rect", x=x+13, y=y+6, width=2, height=39, rx=1,
                            fill=accent, opacity=.75 * glow))


def stats_motion(svg, progress):
    tiles = by_class(svg, "metric")
    position = progress * len(tiles) - .5
    for index, tile in enumerate(tiles):
        glow = max(0, 1 - abs(index - position))
        if glow <= 0:
            continue
        value = by_class(tile, "metric-value")[0]
        color = value.find(f"{{{SVG}}}text").get("fill")
        value.set("transform", f"translate(0 {-3 * glow:.2f})")
        box = tile.find(f"{{{SVG}}}rect")
        tile.append(outline(box, color, .52 * glow))
        x, y = (float(box.get(attribute)) for attribute in ("x", "y"))
        tile.append(element("rect", x=x+27, y=y+58, width=120 * glow, height=2, rx=1,
                            fill=color, opacity=.75 * glow))


def languages_motion(svg, progress, accent):
    for index, bar in enumerate(by_class(svg, "language-fill")):
        elapsed = min(1, max(0, (progress - index * .032) / .27))
        ease_out = 1 - (1 - elapsed) ** 3
        width = float(bar.get("width")) * (.16 + .84 * ease_out)
        bar.set("width", f"{width:.2f}")
        bar.set("rx", f"{min(4.5, width / 2):.2f}")
        shine = max(0, 1 - abs(progress - .56 - index * .04) / .16)
        if shine:
            svg.append(outline(bar, accent, .42 * shine, 1.5))


def activity_motion(svg, progress, accent):
    position = progress * 33 - 4
    for cell in by_class(svg, "activity-cell"):
        distance = abs(int(cell.get("data-column")) - position)
        glow = max(0, 1 - distance / 2.5)
        if glow:
            svg.append(outline(cell, accent, .76 * glow, 2))


def add_motion(svg, card, frame, accent):
    progress = frame / FRAME_COUNT
    if card == "focus":
        focus_motion(svg, progress)
    elif card == "stack":
        stack_motion(svg, progress, accent)
    elif card == "stats":
        stats_motion(svg, progress)
    elif card == "languages" and by_class(svg, "language-fill"):
        languages_motion(svg, progress, accent)
    elif card == "activity" and by_class(svg, "activity-cell"):
        activity_motion(svg, progress, accent)
    else:
        # A new profile can have no measured source or contribution activity.
        opacity = .25 + .35 * (1 - cos(progress * tau)) / 2
        svg.append(element("circle", cx=45, cy=43, r=17, fill="none",
                           stroke=accent, stroke_opacity=opacity))


def animated_gif(svg_text, card, accent):
    frames = []
    for index in range(FRAME_COUNT):
        svg = ET.fromstring(svg_text)
        add_motion(svg, card, index, accent)
        image = svg2png(bytestring=ET.tostring(svg, encoding="utf-8"))
        with Image.open(BytesIO(image)) as frame:
            frames.append(frame.convert("RGBA"))

    # Keep the palette stable between frames so stationary backgrounds do not flicker.
    width, height = frames[0].size
    samples = frames[::8]
    palette_source = Image.new("RGB", (width, height * len(samples)))
    for index, frame in enumerate(samples):
        palette_source.paste(frame.convert("RGB"), (0, index * height))
    palette = palette_source.quantize(colors=TRANSPARENT_INDEX, method=Image.Quantize.MEDIANCUT)
    values = palette.getpalette()[:3 * TRANSPARENT_INDEX]
    values.extend(values[:3] * ((768 - len(values)) // 3))
    palette.putpalette(values)

    indexed_frames = []
    transparency = [255] * 128 + [0] * 128
    for frame in frames:
        indexed = frame.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
        indexed.paste(TRANSPARENT_INDEX, mask=frame.getchannel("A").point(transparency))
        indexed_frames.append(indexed)

    output = BytesIO()
    indexed_frames[0].save(output, format="GIF", save_all=True, append_images=indexed_frames[1:],
                           loop=0, duration=FRAME_MS, disposal=1, transparency=TRANSPARENT_INDEX)
    return output.getvalue()
