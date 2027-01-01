"""Build review sheets of the mouths, eyes and expressions on the character."""
from PIL import Image, ImageDraw, ImageFont

from art import EXPRESSIONS, EYES, MOUTHS, ROOT, compose, load_config

SOUNDS = {"A": "P B M", "B": "K S T, EE", "C": "EH, AE", "D": "AA", "E": "AO, ER",
          "F": "OO, OH, W", "G": "F V", "H": "L", "X": "rest"}
FACE = (620, 150, 1300, 690)    # crop around the face
HAND = (1060, 730, 1460, 961)   # crop around the grip
CELL_W, CELL_H = 400, 318
MARGIN, LABEL, GAP = 40, 56, 20
INK = "#26213a"


def expression_sheet(background, out):
    """The expressions side by side: face close up above, whole frame below."""
    face, full = (640, 508), (640, 360)
    width = MARGIN * 2 + len(EXPRESSIONS) * face[0] + (len(EXPRESSIONS) - 1) * GAP
    sheet = Image.new("RGB", (width, MARGIN * 2 + LABEL + face[1] + GAP + full[1]), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arialbd.ttf", 34)
    for i, name in enumerate(EXPRESSIONS):
        x = MARGIN + i * (face[0] + GAP)
        frame = compose(background, expression=name).convert("RGB")
        draw.text((x, MARGIN + LABEL // 2), name, font=font, fill=INK, anchor="lm")
        sheet.paste(frame.crop(FACE).resize(face, Image.Resampling.LANCZOS), (x, MARGIN + LABEL))
        sheet.paste(frame.resize(full, Image.Resampling.LANCZOS), (x, MARGIN + LABEL + face[1] + GAP))
    sheet.save(out)
    return out


def main():
    config = load_config()
    background = config["video"]["background"]
    columns = 5
    width = MARGIN * 2 + columns * CELL_W + (columns - 1) * GAP
    top_h = 540
    height = MARGIN * 2 + (LABEL + top_h) + 3 * (LABEL + CELL_H)
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arialbd.ttf", 30)

    def place(image, x, y, size, label):
        draw.text((x, y + LABEL // 2), label, font=font, fill=INK, anchor="lm")
        tile = image.convert("RGB").resize(size, Image.Resampling.LANCZOS)
        sheet.paste(tile, (x, y + LABEL))

    # Top row: the whole frame, the grip close up, and a thumbnail.
    full = compose(background)
    y = MARGIN
    place(full, MARGIN, y, (960, top_h), "Full frame")
    place(full.crop(HAND), MARGIN + 960 + GAP, y, (760, 440), "Grip, close up")
    place(full, MARGIN + 960 + 760 + GAP * 2, y, (320, 180), "Thumbnail")

    def cell(index, row_y, label, **state):
        x = MARGIN + index * (CELL_W + GAP)
        place(compose(background, **state).crop(FACE), x, row_y, (CELL_W, CELL_H), label)

    y += LABEL + top_h
    for i, mouth in enumerate(MOUTHS):
        row, col = divmod(i, columns)
        cell(col, y + row * (LABEL + CELL_H), f"{mouth}   {SOUNDS[mouth]}", mouth=mouth)

    y += 2 * (LABEL + CELL_H)
    states = [(f"eyes {e}", {"eyes": e}) for e in EYES] + [(e, {"expression": e}) for e in EXPRESSIONS]
    for i, (label, state) in enumerate(states):
        cell(i, y, label, **state)

    out = ROOT / config["paths"]["build"] / "character_sheet.png"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out)
    print(out)
    print(expression_sheet(background, out.parent / "expressions.png"))


if __name__ == "__main__":
    main()
