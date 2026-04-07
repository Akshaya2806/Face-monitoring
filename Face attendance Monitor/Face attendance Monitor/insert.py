import sqlite3

def convert_to_binary(filename):
    with open(filename, 'rb') as file:
        return file.read()

name = input("Enter name: ")
image_path = input("Enter image path: ")

img = convert_to_binary(image_path)

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("INSERT INTO students (name, image) VALUES (?, ?)", (name, img))

conn.commit()
conn.close()

print("Image stored in DB ✅")