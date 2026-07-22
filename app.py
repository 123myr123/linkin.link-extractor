from atexit import register
import json
import os
from flask import Flask, request, redirect, render_template
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def extract_text_from_url(url:str):
    """
    Extracts and saves the plain text content from the specified URL.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        for element in soup(["script", "style"]):
            element.decompose()
        return soup
    except requests.exceptions.RequestException as e:
        return (1)

def create_folder(name:str):
    os.mkdir(name, mode=0o766,  dir_fd=None)
def create_file(name:str,text:str):
    file = open(name +".html",'w', encoding='utf-8')
    file.write(text)
    file.close()
def chek(name:str,list_chek:list):
    for x in list_chek:
        if x == name:
            return 1
    return 2
@app.route('/')
def upload_form():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'Нет файла в запросе'
    
    file = request.files['file']

    if file.filename == '':
        return 'Файл не выбран'
    
    if file:
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))

    f = open('uploads/' +file.filename, 'r', encoding='utf-8'           )
    data = json.load(f)
    return render_template("file.html", data_list = data)
@app.route('/submit', methods=['POST'])
def test():
    # Получаем финальное значение счетчика (по умолчанию 0, если что-то пошло не так)
    total_count = int(request.form.get('total_count', 0))
    
    selected_items = []
    
    # Проходим циклом от 0 до total_count
    for i in range(total_count):
        # Чекбоксы отправляют данные, только если они отмечены
        # Имя каждого инпута — это строковое представление числа (например, '0', '1', '2')
        val = request.form.get(str(i))
        if val:
            selected_items.append(val)
            
    # Теперь в selected_items лежат value всех отмеченных чекбоксов
    print(f"Всего элементов было: {total_count}")
    print(f"Выбранные элементы: {selected_items}")
    with open("links.json",'r', encoding='utf-8') as file:
        data = json.load(file)
    for text in data:
        for subgrp in text['subgrp']:
            if chek(text['ttl'],selected_items) == 1:
                break
            try:
                create_folder(text['ttl'])
            except FileExistsError:
                print("папка уже существует")
            
            for link in subgrp['lnk']:
                if chek(subgrp['ttl'],selected_items) == 1:
                    break
                try:
                    pyti = text['ttl'] + "/"
                    create_folder(pyti + subgrp['ttl'])
                except FileExistsError:
                    print("Папка уже существует")
                pyti_file = pyti + subgrp['ttl']
                abs_file = pyti_file + "/"
                y = str(link['ttl'])
                clear_text = str(y).replace("/",")")
                x = str(clear_text).replace("|",")")
                clear_text = str(x).replace(":",")")
                x = str(clear_text).replace("?",")")
                clear_text = str(x).replace("*",")")
                if chek(link['ttl'],selected_items) == 2:
                    url_text = extract_text_from_url(link['url'])
                    if not url_text == None or not url_text == "" or url_text == 1:
                        try:
                            print(clear_text)
                            create_file(abs_file + clear_text,str(url_text))
                        except:
                            print("не удалось извлечь текст или создать файл" + link['ttl'])
                    else:
                            print("не удалось извлечь текст" + link['ttl'])
                else: 
                    print("Отмена скачивания сайта")
    return "Данные успешно приняты!"

if __name__ == '__main__':
    app.run(debug=True)
