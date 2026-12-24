# Diagrams for Word and PowerPoint

Office programs don't reliably apply CSS classes, dark mode rules, SVG filters and arrow markers. So never insert the source file. Export a copy:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py export NAME.svg --out <folder>
```

It writes `NAME-light.svg` and `NAME-light.png`. The SVG has plain colors on each element, arrowheads as shapes, no shadows, and Arial instead of Inter, so it looks the same on computers without Inter. The PNG is the picture of that SVG at three times the size.

| Option | Use |
| --- | --- |
| `--mode dark` | a slide with a dark background |
| `--transparent` | leaves out the background card, so the diagram sits directly on the slide or page |
| `--font "Aptos"` | the font of the document. Use only fonts that the readers have. Look at the PNG again, because other fonts are wider or narrower |
| `--scale 4` | a sharper PNG for large prints |

## Which file

- **SVG** if the user inserts it by hand (Insert > Pictures, Microsoft 365 or Office 2019 and later). It stays sharp at every size, and PowerPoint can turn it into shapes.
- **PNG** if a script or a skill builds the file (`python-docx` and `python-pptx` can't insert SVG), for older Office versions, for email, and if you don't know.

Deliver both if the user didn't say which.

## Size

Plan the canvas for the place where the diagram will stand, because the text shrinks with it.

- **Word, portrait page**: the text area is about 16 cm wide. Use a canvas of 600 to 760 px. At 760 px, the text is about 7.5 pt on paper, which is the lower limit. For a wider diagram, stack the parts, split it or use a landscape page.
- **PowerPoint, 16:9**: the free area below the title is about 30 by 14 cm. Use a canvas of 640 to 760 px with a height of up to 350 px, which gives text of 14 pt and more. A slide carries less than a page: four to six boxes, short second lines. Split a flow that needs 920 px into two slides, or accept text of about 11 pt.
- Leave out a heading in the diagram if the slide title or the caption already says it.

Insert it with a fixed width and let the height follow. Set the alt text in the document, and add a caption in Word if the document has captions for its other figures.

If a skill for `.docx` or `.pptx` files is available, let it build the document and give it the PNG.
