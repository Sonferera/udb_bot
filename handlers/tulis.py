import os, time, random, io
from PIL import Image, ImageDraw, ImageFont

bhn = {
    'gambar': {
        1:{'nama':'bahan_1.jpg','baris':25,'perEnter':92,'samping':347,'atas':527},
        2:{'nama':'bahan_2(1).jpg','baris':25,'perEnter':104,'samping':322,'atas':570},
        3:{'nama':'bahan_3.jpg','baris':31,'perEnter':92,'samping':280,'atas':505},
        4:{'nama':'bahan_4(3).jpg','baris':31,'perEnter':95,'samping':313,'atas':515},
        5:{'nama':'bahan_5.jpg','baris':31,'perEnter':95,'samping':325,'atas':555}
    },
    'font': {
        1:{'nama':'font1.ttf','ukuran':48,'warna':(49,50,50),'autoEnter':{1:80,2:87,3:88,4:89,5:88}},
        2:{'nama':'font2.ttf','ukuran':67,'warna':(42,43,43),'autoEnter':{1:74,2:82,3:83,4:83,5:83}},
        3:{'nama':'font3.ttf','ukuran':115,'warna':(42,43,43),'autoEnter':{1:69,2:74,3:75,4:74,5:74}}
    }
}

def proses_tulis(text):
    kertas_id = random.randint(1, 5)
    font_id = random.randint(1, 3)

    kertas_data = bhn["gambar"][kertas_id]
    font_data = bhn["font"][font_id]

    kertas_img = Image.open(f"bahan/{kertas_data['nama']}")
    d1 = ImageDraw.Draw(kertas_img)
    myfont = ImageFont.truetype(f"bahan/{font_data['nama']}", font_data["ukuran"])

    max_char = font_data['autoEnter'][kertas_id]
    perEnter = kertas_data['perEnter']
    posisiAtas = kertas_data['atas']
    posisiSamping = kertas_data['samping']

    lines = []
    for line in text.split('\n'):
        while len(line) > max_char:
            lines.append(line[:max_char])
            line = line[max_char:]
        lines.append(line)
    if len(lines) > kertas_data["baris"]:
        lines = lines[:kertas_data["baris"]]

    for i, line in enumerate(lines):
        d1.text((posisiSamping, posisiAtas + i * perEnter), line, font=myfont, fill=font_data["warna"])

    buffer = io.BytesIO()
    kertas_img.save(buffer, format="JPEG")
    buffer.seek(0)

    return buffer, kertas_id, font_id

async def tulis_writer(update, context):
    if update.message.text:
        text = update.message.text
    elif update.message.document:
        file = await update.message.document.get_file()
        text = (await file.download_to_memory()).getvalue().decode("utf-8", errors="ignore")
    elif os.path.exists("Tulisan.txt"):
        with open("Tulisan.txt", "r", encoding="utf-8") as f:
            text = f.read()
    else:
        await update.message.reply_text("⚠️ Kirim teks, file `.txt`, atau buat Tulisan.txt di folder bot.")
        return

    buffer, kertas_id, font_id = proses_tulis(text)
    await update.message.reply_photo(
        photo=buffer,
        caption=f"✅ Tulisan selesai!\n📄 Template: {kertas_id}\n🔤 Font: {font_id}"
    )
