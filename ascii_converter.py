from PIL import Image, ImageFilter, ImageFont, ImageDraw
import numpy as np
import msvcrt
import argparse
import sys
import os
import curses
class ConsoleExplorer:
    def __init__(self, stdscr, start_path=".", extensions=None):
        self.stdscr = stdscr
        self.path = os.path.abspath(start_path or ".")
        self.extensions = [ext.lower() for ext in extensions] if extensions else None
        self.cursor = 0
        self.offset = 0
        self.items = []
        self.selected_file = None
        curses.curs_set(0)

        if curses.has_colors():
            curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)   # папки
            curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLACK)  # файлы
            curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_WHITE)  # выделение

    def _safe_addstr(self, y, x, text, attr=0, max_width=None):
        """Безопасная отрисовка с обрезкой до границ экрана."""
        h, w = self.stdscr.getmaxyx()
        if y < 0 or y >= h or x >= w:
            return
        if x < 0:
            text = text[-x:]
            x = 0
        if max_width is None:
            max_width = w - x
        text = text[:max_width]
        if not text:
            return
        try:
            self.stdscr.addnstr(y, x, text, len(text), attr)
        except curses.error:
            pass

    def get_items(self):
        items = []
        parent = os.path.dirname(self.path)
        if self.path != parent:
            items.append(("..", "dir", parent))

        try:
            entries = os.listdir(self.path)
        except PermissionError:
            return items

        dirs, files = [], []
        for entry in entries:
            full = os.path.join(self.path, entry)
            if os.path.isdir(full):
                dirs.append((entry, "dir", full))
            else:
                if self.extensions:
                    ext = os.path.splitext(entry)[1].lower()
                    if ext in self.extensions:
                        files.append((entry, "file", full))
                else:
                    files.append((entry, "file", full))

        dirs.sort(key=lambda x: x[0].lower())
        files.sort(key=lambda x: x[0].lower())
        items.extend(dirs)
        items.extend(files)
        return items

    def draw(self):
        self.stdscr.clear()
        h, w = self.stdscr.getmaxyx()

        # Защита от слишком маленького окна
        if h < 5 or w < 20:
            self._safe_addstr(0, 0, "Увеличь окно терминала", curses.A_BOLD)
            self.stdscr.refresh()
            return

        # Заголовок (обрезаем путь, если не влезает)
        header = f" {os.path.basename(self.path) or self.path} "
        self._safe_addstr(0, 0, header[:w].ljust(w), curses.A_BOLD)

        # Подсказка внизу (оставляем 1 символ запаса справа, чтобы не упираться в край)
        hint = " Arrows/WASD-move  Enter-open/select  Backspace-up  Q-cancel "
        hint = hint[:w-1]
        self._safe_addstr(h - 1, 0, hint.ljust(w-1), curses.A_DIM)

        self.items = self.get_items()
        visible = h - 2  # заголовок + подсказка

        if not self.items:
            self._safe_addstr(2, 2, "(empty folder)")
            self.stdscr.refresh()
            return

        if self.cursor >= len(self.items):
            self.cursor = len(self.items) - 1
        if self.cursor < 0:
            self.cursor = 0

        if self.cursor >= self.offset + visible:
            self.offset = self.cursor - visible + 1
        if self.cursor < self.offset:
            self.offset = self.cursor

        for i in range(visible):
            idx = self.offset + i
            if idx >= len(self.items):
                break

            name, item_type, _ = self.items[idx]
            y = 1 + i

            prefix = "> " if idx == self.cursor else "  "
            icon = "[DIR] " if item_type == "dir" else "      "
            line = f"{prefix}{icon}{name}"

            # Обрезаем до ширины окна минус 1 (запас от ошибки curses)
            line = line[:w-1]

            if curses.has_colors():
                attr = curses.color_pair(3) if idx == self.cursor else (
                    curses.color_pair(1) if item_type == "dir" else curses.color_pair(2)
                )
            else:
                attr = curses.A_REVERSE if idx == self.cursor else curses.A_NORMAL

            self._safe_addstr(y, 0, line, attr)

        self.stdscr.refresh()

    def handle_input(self, key):
        if key in (curses.KEY_UP, ord('w'), ord('W')):
            if self.cursor > 0:
                self.cursor -= 1
        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            if self.cursor < len(self.items) - 1:
                self.cursor += 1
        elif key in (curses.KEY_ENTER, 10, 13):
            if not self.items:
                return False
            name, item_type, full_path = self.items[self.cursor]
            if item_type == "dir":
                self.path = full_path
                self.cursor = 0
                self.offset = 0
            else:
                self.selected_file = full_path
                return True
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            parent = os.path.dirname(self.path)
            if parent != self.path:
                self.path = parent
                self.cursor = 0
                self.offset = 0
        elif key in (27, ord('q'), ord('Q')):
            return True
        return False

    def run(self):
        while True:
            self.draw()
            key = self.stdscr.getch()
            if self.handle_input(key):
                break
        return self.selected_file


def pick_file(start_path=".", extensions=None):
    return curses.wrapper(
        lambda stdscr: ConsoleExplorer(stdscr, start_path, extensions).run()
    )







os.system("cls")
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)
font_path = resource_path("JetBrainsMono-Regular.ttf")
CONFIG = {
    "gradient": '@MW%$NB0Gw&Rgm#69DHQ8E5Obdpq4ACKPUh3SXZaeFVnsu2koy7LTY[]cz{}Jftvx|1?j()*+/\\l<=>I^ri!"~_;,-:.` ',
    "font_path": font_path,
    "font_size": 15,
    "font_fallback_size": 20,
    "output_file": "my_ascii_art.png",
    "padding": 5,
    "bg_color": "black",
    "text_color": "white",
    "char_aspect_ratio": 2.0
}
parser = argparse.ArgumentParser(description="Конвертер изображений в ASCII-арт")
parser.add_argument("image", nargs="?", help="Путь к изображению (если не указан — откроется проводник)")
parser.add_argument("--invert", "-i", action="store_true", help="Инвертировать градиент (для белого фона)")
parser.add_argument("--ratio", "-r", type=float, default=None, help="Масштаб: ширина_исходного / ширина_итогового")
args = parser.parse_args()
parser.add_argument("--output", "-o", default="my_ascii_art.png", help="Имя итогового файла (png для картинки, mp4 для видео)")
output_file = CONFIG["output_file"]

def get_target_size(ascii_text, myfont):
    dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bbox = dummy.textbbox((0, 0), ascii_text, font=myfont)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    padding = CONFIG["padding"]

    image_width = text_width + padding * 2
    image_height = text_height + padding * 2
    return (image_width, image_height)

def FONT_FOR_ART():
    try:
        font_size = CONFIG["font_size"]
        font_path = CONFIG["font_path"]
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        font_size = CONFIG["font_fallback_size"]
        print("NENASHEL SHRIFT")
        font = ImageFont.load_default()
    return font

def get_data():
    if args.image:
        file_path = os.path.abspath(args.image)
        if not os.path.exists(file_path):
            print(f"Файл не найден: {file_path}")
            sys.exit(1)
    else:
        file_path = pick_file(extensions=[".png", ".jpg", ".jpeg", ".bmp", ".gif"])
        if not file_path:
            print("Файл не выбран")
            sys.exit(1)
    if args.ratio is not None:
        if args.ratio <= 0:
            print("Масштаб должен быть положительным числом")
            sys.exit(1)
        width_ratio = args.ratio
    else:
        while True:
            try:
                width_ratio = float(input("Масштаб (ширина_исходного / ширина_итогового): "))
                if width_ratio > 0:
                    break
                print("Должно быть положительное число")
            except ValueError:
                print("Введи число")
    return file_path, width_ratio

def image_to_ascii(name, width_ratio, invert=False):        
    try:
        gradient = CONFIG["gradient"]
        gradient = gradient if invert else gradient[::-1]
        lenght = len(gradient)

        myimg = Image.open(name)
        b_wLmode = myimg.convert("L")
        form = myimg.size
        target_width = int(form[0] / width_ratio)

        aspect_ratio = form[0]/form[1]
        pixel_height = target_width / aspect_ratio
        target_height = int(pixel_height // 2)

        b_wLmode = b_wLmode.resize((target_width, target_height))

        arr = np.array(b_wLmode)
        indices = (arr / 255 * (lenght-1)).astype(int)
        lines = ["".join(gradient[i] for i in row) for row in indices.tolist()]
        return "\n".join(lines)
    except FileNotFoundError:
        print("Не удалось открыть файл")
        return None
    except Exception as e:
        print(f"Ошибка конвертации: {e}")
        return None

filepath, width_ratio = get_data()
my_ascii_text = image_to_ascii(filepath, width_ratio)

txt_path = output_file.replace(".png", ".txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write(my_ascii_text)
print(f"Текстовая версия: {txt_path}\n")
print("Сохранить в PNG? [y/n]: ", end="", flush=True)
key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
print(key)

if key == 'y':
    print("Генерация PNG...")
elif key == 'n':
    print("Отменено")
    sys.exit(0)

font = FONT_FOR_ART()

image_width, image_height = get_target_size(my_ascii_text, font)

image = Image.new("RGB", (image_width, image_height), CONFIG["bg_color"])
draw = ImageDraw.Draw(image)
draw.text((5, 5), my_ascii_text, fill=CONFIG["text_color"], font=font)

image.save(output_file)
image.show()
print("GOTOVO")