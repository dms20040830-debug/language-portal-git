"""Подготовка предоставленных изображений для сайта «Языковой портал».

Запуск:
    python tools/process_assets.py "C:\\путь\\к\\папке\\с\\исходниками"
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)


def fit_width(image: Image.Image, max_width: int) -> Image.Image:
    if image.width <= max_width:
        return image
    height = round(image.height * max_width / image.width)
    return image.resize((max_width, height), Image.Resampling.LANCZOS)


def save_jpeg(image: Image.Image, name: str, max_width: int = 1400) -> None:
    image = image.convert("RGB")
    image = fit_width(image, max_width)
    image.save(OUT / name, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"{name}: {image.size[0]}x{image.size[1]}")


def make_transparent_logo(src: Path) -> None:
    original = Image.open(src).convert("RGBA")
    # Буквы «LANGUAGE SCHOOL» находятся ниже, для знака берём только облачка.
    crop = original.crop((160, 160, 340, 269))
    px = crop.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, _ = px[x, y]
            if r > 238 and g > 238 and b > 238:
                px[x, y] = (r, g, b, 0)
    bbox = crop.getbbox()
    if bbox:
        crop = crop.crop(bbox)
    # Сохраняем пропорции знака: прямоугольник с прозрачным фоном.
    crop.thumbnail((360, 240), Image.Resampling.LANCZOS)
    crop.save(OUT / "logo-mark.png", "PNG", optimize=True)
    print(f"logo-mark.png: {crop.size[0]}x{crop.size[1]}")


def make_transparent_abc(src: Path) -> None:
    image = Image.open(src).convert("RGBA")
    px = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, _ = px[x, y]
            # В исходнике шахматная подложка «вшита» в PNG. Убираем только
            # нейтральные светлые клетки, сохраняя цветной рисунок и чёрный контур.
            if min(r, g, b) > 205 and max(r, g, b) - min(r, g, b) < 12:
                px[x, y] = (r, g, b, 0)
    bbox = image.getbbox()
    if bbox:
        image = image.crop(bbox)
    image.save(OUT / "abc.png", "PNG", optimize=True)
    print(f"abc.png: {image.size[0]}x{image.size[1]}")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Укажите папку с исходными изображениями")
    src = Path(sys.argv[1])

    # Логотип и клипарт
    Image.open(src / "preview_image20210302-28802-ynigrm.png").save(
        OUT / "logo-original.png", "PNG", optimize=True
    )
    make_transparent_logo(src / "preview_image20210302-28802-ynigrm.png")
    make_transparent_abc(
        src / "png-clipart-world-language-foreign-language-language-arts-abcd-logo-foreign-language.png"
    )

    # Фотографии и иллюстрации для карточек курсов и галереи
    save_jpeg(Image.open(src / "hitrosti-kotorye-pomogut-vyuchit-anglijskij-yazyk.jpg"), "hero-english.jpg", 1200)
    save_jpeg(Image.open(src / "istockphoto-1047570732-612x612.jpg"), "english-illustration.jpg", 900)
    save_jpeg(Image.open(src / "glory05-300x200.jpg"), "english-flags.jpg", 600)
    save_jpeg(Image.open(src / "20-luchshih-kursov-kitajskogo-yazyka-v-moskve-1232.jpg"), "chinese-chalkboard.jpg", 1100)
    save_jpeg(Image.open(src / "istockphoto-157481419-612x612.jpg"), "chinese-classroom.jpg", 900)
    save_jpeg(Image.open(src / "Group_256.jpg"), "italian-tablet.jpg", 1100)
    save_jpeg(Image.open(src / "kursy-italianskogo-dlya-borodatyh.jpg"), "italian-man.jpg", 1000)
    save_jpeg(Image.open(src / "istockphoto-1055903384-612x612.jpg"), "spanish-illustration.jpg", 900)
    save_jpeg(Image.open(src / "isp.jpg"), "spanish-woman.jpg", 1000)
    save_jpeg(Image.open(src / "0TBzo8PI3tXRcgS8.jpg"), "spanish-chalkboard.jpg", 1100)

    # Убираем с изображения итальянки логотип и заголовок другого ресурса,
    # оставляя крупный портрет с флагом.
    italian_woman = Image.open(src / "Montazhnaya-oblast-3.png").convert("RGB")
    save_jpeg(italian_woman.crop((0, 96, 550, 650)), "italian-woman.jpg", 800)

    # Для галереи используем фрагмент с книгами, без водяного знака.
    books = Image.open(src / "istockphoto-1089685650-1024x1024.jpg").convert("RGB")
    save_jpeg(books.crop((54, 88, 592, 628)), "language-books.jpg", 700)


if __name__ == "__main__":
    main()
