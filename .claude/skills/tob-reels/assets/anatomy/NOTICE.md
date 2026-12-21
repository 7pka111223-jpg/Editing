# Anatomy figure sources and licence

`front.svg` and `back.svg` are derived from the polygon data of **react-body-highlighter**
(https://github.com/giavinh79/react-body-highlighter, MIT). The unmodified data we started from is in
`upstream-body-data.json`; `scripts/gen_anatomy.py` regenerates the SVGs from it.

## What we changed

- Restyled to TripleOneBars: body graphite `#262626`, outline chalk `#F4F4F4` at 1.5 px (the component lights muscles at runtime).
- Each muscle is one `<path id="m-<id>">` (left and right sides merged), ids renamed to the TOB list in `../muscles.json`.
- Hand-drawn (not in the library): `m-lats` (back), `m-side-delts` (front and back), `m-rear-delts` (back), drawn on top of the library shapes.
- Dropped `left-soleus` / `right-soleus` (they fall outside the 1000 x 2000 viewBox).

## Licence (upstream)

MIT License

Copyright (c) 2020 GV79

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
