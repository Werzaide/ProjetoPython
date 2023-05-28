import json
import sqlite3
import requests
import tkinter.messagebox
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import tkinter as tk
from tkinter import ttk


# API do IPMA
api_url = "https://api.ipma.pt/open-data/forecast/meteorology/cities/daily/"
localidades = {
    "Aveiro": 1010500,
    "Porto": 1131200,
    "Faro": 1210600,
    "Lisboa": 1110600
}

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    rfid = Column(Integer)
    city = Column(String)

# Cria a conexão com a database
engine = create_engine('sqlite:///database.db')

# Criação da tabela de utilizadores
Base.metadata.create_all(engine)
    

def authenticate(rfid):
    # Criação de uma sessão com a database
    Session = sessionmaker(bind=engine)
    session = Session()

    # Procura o utilizador na database
    user = session.query(User).filter_by(rfid=rfid).first()

    if user:
        # Se o utilizador foi encontrado retorna o nome e a cidade
        return user.name, user.city
    else:
        # Se o utilizador não foi encontrado retorna None
        return None, None


def add_user():
    # Cria uma nova janela
    new_user_window = tk.Toplevel(root)
    

    # Cria as labels e entries para coletar os dados do utilizador
    name_label = tk.Label(new_user_window, text="Nome:")
    name_label.pack()
    name_entry = tk.Entry(new_user_window)
    name_entry.pack(side=tk.TOP, padx=10, pady=10)

    rfid_label = tk.Label(new_user_window, text="RFID:")
    rfid_label.pack()
    rfid_entry = tk.Entry(new_user_window)
    rfid_entry.pack(side=tk.TOP, padx=10, pady=10)

    city_label = tk.Label(new_user_window, text="Cidade:")
    city_label.pack()
    city_entry = tk.Entry(new_user_window)
    city_entry.pack(side=tk.TOP, padx=10, pady=10)

    def insert_user():
        # Conecta-se a database e insere o novo utilizador na tabela de users
        db = sqlite3.connect('database.db')
        c = db.cursor()
        c.execute(f"INSERT INTO users (name, rfid, city) VALUES ('{name_entry.get()}', '{rfid_entry.get()}', '{city_entry.get()}')")
        db.commit()
        db.close()
        # Fecha a janela de criação de utilizador
        tk.messagebox.showinfo("Sucesso", "Utilizador adicionado com sucesso!")
        new_user_window.destroy()

    # Cria um botão para inserir o utilizador na database
    add_user_button = tk.Button(new_user_window, text="Adicionar utilizador", command=insert_user)
    add_user_button.pack(side=tk.TOP, padx=30, pady=20)

def update_database():
    # Cria a conexão com a database
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Atualiza os dados da tabela de utilizadores
    for city, id in localidades.items():
        url = api_url + str(id)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            temp_min = data['data'][0]['tMin']
            temp_max = data['data'][0]['tMax']
            precipta_prob = data['data'][0]['precipitaProb']
            c.execute(f"UPDATE users SET temp_min = {temp_min}, temp_max = {temp_max}, precipita_prob = {precipta_prob} WHERE city = '{city}'")

    # Commita as mudanças na database
    conn.commit()

    # Fecha a conexão com a database
    conn.close()


def update_user():
    # Cria uma nova janela
    update_user_window = tk.Toplevel(root)

    # Cria as labels e entries para coletar os novos dados do utilizador
    name_label = tk.Label(update_user_window, text="Novo Nome:")
    name_label.pack()
    name_entry = tk.Entry(update_user_window)
    name_entry.pack(side=tk.TOP, padx=10, pady=10)

    rfid_label = tk.Label(update_user_window, text="Novo RFID:")
    rfid_label.pack()
    rfid_entry = tk.Entry(update_user_window)
    rfid_entry.pack(side=tk.TOP, padx=10, pady=10)

    city_label = tk.Label(update_user_window, text="Nova Cidade:")
    city_label.pack()
    city_entry = tk.Entry(update_user_window)
    city_entry.pack(side=tk.TOP, padx=10, pady=10)

    def save_user():
        # Conecta-se à database e atualiza os dados do utilizador
        db = sqlite3.connect('database.db')
        c = db.cursor()
        c.execute(f"UPDATE users SET name = '{name_entry.get()}', rfid = '{rfid_entry.get()}', city = '{city_entry.get()}' WHERE rfid = '{rfid_entry.get()}'")
        db.commit()
        db.close()

        # Fecha a janela de atualização de utilizador
        update_user_window.destroy()
    
    # Cria um botão para salvar as alterações na database
    save_user_button = tk.Button(update_user_window, text="Guardar Alterações", command=save_user)
    save_user_button.pack(side=tk.TOP, padx=30, pady=20)
# fazer a chamada à API do IPMA
def get_weather(city):
    # Faz uma chamada para a API do IPMA
    url = api_url + str(localidades[city])
    response = requests.get(url)
    if response.status_code == 200:
        # Se a resposta da API for bem sucedida retorna os dados meteorológicos
        data = response.json()
        return data
    else:
        # Se a resposta da API não for bem sucedida retorna None
        return None


def display_weather():
    # Limpa o conteúdo do label de resultado
    result_label.config(text='')

    # Obtém o valor do combobox e faz a autenticação do utilizador
    name, city = authenticate(rfid_entry.get())

    if name and city:
        # Se o utilizador for autenticado com sucesso vai buscar os dados meteorológicos
        weather_data = get_weather(city)

        if weather_data:
            # Se os dados meteorológicos forem obtidos com sucesso exibe as informações na tela
            temp_min = weather_data['data'][0]['tMin']
            temp_max = weather_data['data'][0]['tMax']
            precipta_prob = weather_data['data'][0]['precipitaProb']
            result_label.config(text=f"Ola {name}, a previsão meteorológica para {city}: Temperatura mínima: {temp_min}°C, Temperatura máxima: {temp_max}°C, Probablidade de precipitação: {precipta_prob}")
            rfid_entry.delete(0, 'end')  # Limpa o conteúdo da caixa de texto
        else:
            result_label.config(text="Não foi possível obter informações meteorológicas para a sua cidade.")
    else:
        result_label.config(text="Não foi possível autenticar o seu cartão.")

# Cria a janela principal do programa
root = tk.Tk()
root.title("Previsão Meteorológica")

# Cria o frame que contém o campo de RFID
rfid_frame = tk.Frame(root)
rfid_frame.pack(side=tk.TOP, padx=20, pady=20)

# Cria o label e o entry do campo de RFID
rfid_label = tk.Label(rfid_frame, text="Por favor, passe o seu cartão:")
rfid_label.pack(side=tk.LEFT)

rfid_entry = tk.Entry(rfid_frame)
rfid_entry.pack()

# Adiciona o bind na tecla Enter do widget Entry
rfid_entry.bind('<Return>', lambda event: display_weather())

# Cria o botão para exibir a previsão meteorológica
button_frame = tk.Frame(root)
button_frame.pack(side=tk.TOP, padx=10, pady=10)

display_button = tk.Button(button_frame, text="Exibir previsão meteorológica", command=display_weather)
display_button.pack()

# Cria o botão para atualizar a database
update_button_frame = tk.Frame(root)
update_button_frame.pack(side=tk.TOP, padx=10, pady=10)

update_button = tk.Button(update_button_frame, text="Atualizar dados", command=update_database)
update_button.pack()

# Cria um botão para adicionar um novo usuário
add_user_button = tk.Button(root, text="Adicionar Utilizador", command=add_user)
add_user_button.pack(side=tk.TOP, padx=10, pady=10)

# Cria um botão para atualizar os dados do utilizador
update_user_button = tk.Button(root, text="Atualizar Dados", command=update_user)
update_user_button.pack(side=tk.TOP, padx=10, pady=10)

# Cria o label para exibir o resultado
result_label = tk.Label(root, text="", font=("Arial", 10, "bold"))
result_label.pack()

# Inicia o loop da janela principal
root.mainloop()