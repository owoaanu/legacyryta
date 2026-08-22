import typst
import tempfile
import os

markup = """
#import "@preview/droplet:0.3.0"
#let dropcap(letter, body) = {
  droplet.dropcap(
    height: 2,
    gap: 6pt,
    transform: letter => text(fill: rgb("#1c2833"), weight: "bold", letter),
    letter,
    body
  )
}

#dropcap("H", [ere is some text that should wrap around the drop cap letter. Let's see if this works correctly with the droplet package in typst! We need enough text so that it wraps around the letter and flows fluidly back to the left margin under the letter.])
"""

with tempfile.NamedTemporaryFile(suffix=".typ", mode="w", delete=False) as f:
    f.write(markup)
    temp_path = f.name

try:
    typst.compile(temp_path, output="test_droplet.pdf")
    print("SUCCESS")
except Exception as e:
    print("ERROR:", e)
finally:
    if os.path.exists(temp_path):
        os.unlink(temp_path)
