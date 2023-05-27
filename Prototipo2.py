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
#Base.metadata.create_all(engine)

def authenticate(rfid):
    # Criação de uma sessão com a database
    Session = sessionmaker(bind=engine)
    session = Session()

    # Procura o utilizador a database
    user = session.query(User).filter_by(rfid=rfid).first()

    if user:
        # Se o utilizador foi encontrado retorna o nome e a cidade
        return user.name, user.city
    else:
        # Se o utilizador não foi encontrado retorna None
        return None, None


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


# Cria o botão para exibir a previsão meteorológica
button_frame = tk.Frame(root)
button_frame.pack(side=tk.TOP, padx=10, pady=10)

display_button = tk.Button(button_frame, text="Exibir previsão meteorológica", command=display_weather)
display_button.pack()

# Cria o label para exibir o resultado
result_label = tk.Label(root, text="", font=("Arial", 10, "bold"))
result_label.pack()

# Inicia o loop da janela principal
root.mainloop()