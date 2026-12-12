# Garden Park Publishing

One page site for gardenparkpublishing.com. Static HTML on GitHub Pages.

The page is generated. Edit `build/template.html` (copy, layout, styles, script) or
`build/build.py` (the illustrations and imprint data), then run:

    python3 build/build.py

That writes `index.html`. Commit and push to main. Live within a few minutes.

Every illustration is inline SVG drawn by the build script. The only image files are
the imprint logos in `logos/` and the featured book covers in `books/` (front cover only,
cropped from each full wrap, at 480 and 960 wide, JPG and WebP).

Featured books (The Gospel Series) live in the `FEATURED` list in `build/build.py`:
name, volume, Amazon ASIN, cover colors and one line of copy.

Site by Contrarian (contrarian.apostrophie.org).
