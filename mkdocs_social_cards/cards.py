"""
Drawing a social card. No MkDocs in here, only Pillow.
"""
from pathlib import Path
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

WIDTH = 1200
"""
Card width in pixels. 1200 by 630 is what the common sites expect.
"""

HEIGHT = 630
"""
Card height in pixels.
"""

MARGIN = 80
"""
Space between the card's edge and its text, in pixels.
"""


def lab_to_hex(lightness:float, a:float, b:float) -> str:
    """
    Convert a CIELAB color (D50, as CSS `lab()` uses) to a hex string.

    Args:
        lightness: L, 0 to 100
        a: the green to red axis
        b: the blue to yellow axis

    Returns:
        The color as `#rrggbb`, clipped to sRGB.
    """
    fy = (lightness + 16) / 116
    fx = fy + (a / 500)
    fz = fy - (b / 200)
    epsilon = 216 / 24389
    kappa = 24389 / 27

    def inverse(value:float) -> float:
        """
        Undo the Lab nonlinearity for one axis.
        """
        ret = (116 * value - 16) / kappa

        if (value ** 3) > epsilon:
            ret = value ** 3

        return ret

    # D50 white point, which CSS uses for lab().
    x = inverse(fx) * 0.3457 / 0.3585
    y = inverse(fy)
    z = inverse(fz) * (1 - 0.3457 - 0.3585) / 0.3585

    # XYZ (D50) to linear sRGB, with Bradford adaptation folded in.
    red = 3.1338561 * x - 1.6168667 * y - 0.4906146 * z
    green = -0.9787684 * x + 1.9161415 * y + 0.0334540 * z
    blue = 0.0719453 * x - 0.2289914 * y + 1.4052427 * z
    parts = []

    for channel in (red, green, blue):
        clipped = min(1.0, max(0.0, channel))
        encoded = 12.92 * clipped

        if clipped > 0.0031308:
            encoded = 1.055 * (clipped ** (1 / 2.4)) - 0.055

        parts.append(round(encoded * 255))

    return "#{:02x}{:02x}{:02x}".format(*parts)


def load_font(path:Path, size:int) -> ImageFont.FreeTypeFont:
    """
    Open a font. A variable font is set to its regular weight, because
    Pillow would otherwise use the lowest value of the weight axis (thin).

    Args:
        path: the font file
        size: the size in pixels

    Returns:
        The font.
    """
    ret = ImageFont.truetype(str(path), size)

    try:
        axes = ret.get_variation_axes()

        if len(axes) == 1:
            ret.set_variation_by_axes([400])
    except (OSError, AttributeError):
        pass

    return ret


def wrap(draw:ImageDraw.ImageDraw, text:str, font:ImageFont.FreeTypeFont, width:int) -> list[str]:
    """
    Break text into lines no wider than a width.

    Args:
        draw: a drawing context, used for measuring
        text: the text to break
        font: the font it will be drawn in
        width: the widest a line may be, in pixels

    Returns:
        The lines. A single word wider than the width gets its own line.
    """
    ret = []
    line = ""

    for word in text.split():
        trial = (line + " " + word).strip()

        if (draw.textlength(trial, font=font) <= width) or (line == ""):
            line = trial
        else:
            ret.append(line)
            line = word

    if line != "":
        ret.append(line)

    return ret


def fit(draw:ImageDraw.ImageDraw, text:str, font_path:Path, width:int, sizes:list[int], max_lines:int) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """
    Pick the largest size at which the text fits in a number of lines.

    Args:
        draw: a drawing context, used for measuring
        text: the text to fit
        font_path: the font file
        width: the widest a line may be, in pixels
        sizes: sizes to try, largest first
        max_lines: the most lines allowed

    Returns:
        The font and the lines. If nothing fits, the smallest size is used
        and the last line is cut with an ellipsis.
    """
    font = load_font(font_path, sizes[0])
    lines = wrap(draw, text, font, width)

    for size in sizes:
        font = load_font(font_path, size)
        lines = wrap(draw, text, font, width)

        if len(lines) <= max_lines:
            break

    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]

        while (last != "") and (draw.textlength(last + "...", font=font) > width):
            last = last[:-1]

        lines[-1] = last.rstrip() + "..."

    return (font, lines)


def draw_card(
    path:Path,
    title:str,
    description:str,
    site_name:str,
    display_font:Path,
    body_font:Path,
    colors:dict[str, str],
) -> None:
    """
    Draw one card and save it as a PNG.

    Args:
        path: where to save it; its folder is created if needed
        title: the page title
        description: a sentence about the page, or an empty string
        site_name: shown at the bottom
        display_font: font file for the title and site name
        body_font: font file for the description
        colors: `background`, `foreground`, `muted` and `accent`, as hex
    """
    image = Image.new("RGB", (WIDTH, HEIGHT), colors["background"])
    draw = ImageDraw.Draw(image)
    text_width = WIDTH - (2 * MARGIN)
    y = MARGIN + 20

    draw.rectangle((0, 0, 16, HEIGHT), fill=colors["accent"])

    title_font, title_lines = fit(draw, title, display_font, text_width, [88, 76, 64, 52], 3)

    for line in title_lines:
        draw.text((MARGIN, y), line, font=title_font, fill=colors["foreground"])
        y = y + round(title_font.size * 1.2)

    if description != "":
        y = y + 16
        body, body_lines = fit(draw, description, body_font, text_width, [34, 30, 26], 3)

        for line in body_lines:
            draw.text((MARGIN, y), line, font=body, fill=colors["muted"])
            y = y + round(body.size * 1.4)

    footer = load_font(display_font, 36)

    draw.text((MARGIN, HEIGHT - MARGIN - 36), site_name, font=footer, fill=colors["accent"])
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)
