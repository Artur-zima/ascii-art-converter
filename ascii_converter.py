from PIL import Image, ImageFilter, ImageFont, ImageDraw
import os
os.system("cls")
filepath = "C:\\Users\\newton_pi\\Pictures\\"
def converter(name):        
    try:
        gradient = '@MW%$NB0Gw&Rgm#69DHQ8E5Obdpq4ACKPUh3SXZaeFVnsu2koy7LTY[]cz{}Jftvx|1?j()*+/\\l<=>I^ri!"~_;,-:.` '
        gradient = gradient[::-1]
        #print(gradient)
        lenght = len(gradient)
        ascii_art = []
        myimg = Image.open(filepath + name)
        b_wLmode = myimg.convert("L")
        form = myimg.size
        target_width = int(input("Размер картинки\n"))
        if (target_width == 0):
            target_width = form[0]
        aspect_ratio = form[0]/form[1]
        #print(aspect_ratio)
        pixel_height = target_width / aspect_ratio
        #b_wLmode.show()
        target_height = int(pixel_height // 2)
        b_wLmode = b_wLmode.resize((target_width, target_height))
        #b_wLmode.show()
        pixels = b_wLmode.load()
        sz = b_wLmode.size
        for y in range(sz[1]):
            for x in range(sz[0]):
                idx = pixels[x, y] / 255 * (lenght - 1)
                idx = int(idx)
                ascii_art.append(gradient[idx])
            ascii_art.append("\n")
        return "".join(ascii_art)
    except FileNotFoundError:
        print("Nenashel(")
        return False
file_list = os.listdir(filepath)
for x, y in enumerate(file_list):
    print(x+1, y)
name = file_list[int(input("Какую картинку хочешь\n"))-1]
my_ascii_text = converter(name)
if (my_ascii_text == False):
    print("CHTOTO NE TO(")
    exit()
output_file = "my_ascii_art.png"

try:
    font_size = 15  
    font_path = r"c:\USERS\NEWTON_PI\APPDATA\LOCAL\MICROSOFT\WINDOWS\FONTS\JETBRAINSMONO-REGULAR.TTF"
    font = ImageFont.truetype(font_path, font_size)
except IOError:
    font_size = 20
    print("NENASHEL SHRIFT")
    font = ImageFont.load_default()

dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))
bbox = dummy.textbbox((0, 0), my_ascii_text, font=font)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
padding = 5

image_width = text_width + padding * 2
image_height = text_height + padding * 2

image = Image.new("RGB", (image_width, image_height), "black")
draw = ImageDraw.Draw(image)

draw.text((padding, padding), my_ascii_text, fill="white", font=font)

image.save(output_file)
image.show()
print("GOTOVO")