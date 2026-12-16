#!/usr/bin/env python3
"""Maakt de afbeeldingen voor een blogartikel uit één foto.

    python3 tools/afbeelding.py <foto> <slug>

Uit de foto (jpg, png of webp, liefst minstens 1536 px breed) komen in beeld/blog/:
  <slug>-1536.webp en <slug>-800.webp   voor het artikel en de kaart op het overzicht (16:9)
  <slug>-og.jpg                         1200 x 630, voor het delen op LinkedIn, WhatsApp e.d.
De foto wordt vanuit het midden bijgesneden. Zet daarna in het gegevensblok van het
artikel "afbeelding": "<omschrijving van wat erop staat>" en draai python3 tools/blog.py.
Nodig: Pillow (pip install Pillow).
"""
import os
import sys

from PIL import Image, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def bijgesneden(img, breed, hoog):
    return ImageOps.fit(img, (breed, hoog), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    bron, slug = sys.argv[1], sys.argv[2]
    img = ImageOps.exif_transpose(Image.open(bron)).convert('RGB')
    if img.width < 1536:
        print('Let op: de foto is %d px breed; 1536 px of meer geeft het scherpste resultaat.' % img.width)
    doel = os.path.join(ROOT, 'beeld', 'blog')
    os.makedirs(doel, exist_ok=True)
    for breed in (1536, 800):
        pad = os.path.join(doel, '%s-%d.webp' % (slug, breed))
        bijgesneden(img, breed, breed * 9 // 16).save(pad, 'WEBP', quality=70, method=6)
        print(pad, os.path.getsize(pad) // 1024, 'kB')
    pad = os.path.join(doel, '%s-og.jpg' % slug)
    bijgesneden(img, 1200, 630).save(pad, 'JPEG', quality=82, optimize=True, progressive=True)
    print(pad, os.path.getsize(pad) // 1024, 'kB')


if __name__ == '__main__':
    main()
