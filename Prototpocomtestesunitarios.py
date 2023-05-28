import json
import sqlite3
import requests
import tkinter as tk
import tkinter.messagebox
from tkinter import ttk
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

api = "https://api.ipma.pt/open-data/forecast/meteorology/cities/daily/"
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
    temp_min = Column(Integer)
    temp_max = Column(Integer)
    precipita_prob = Column(Integer)


class Database:
    def __init__(self, db_file):
        self.engine = create_engine(f'sqlite:///database.db')
        Base.metadata.create_all(self.engine)
    
    def authenticate(self, rfid):
        Session = sessionmaker(bind=self.engine)
        session = Session()
        user = session.query(User).filter_by(rfid=rfid).first()
        if user:
            return user.name, user.city
        else:
            return None, None

    def add_user(self):

        new_user_window = tk.Toplevel()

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
            rfid = rfid_entry.get()
            # Verifica se o RFID já existe na tabela de users
            db = sqlite3.connect('database.db')
            c = db.cursor()
            c.execute(f"SELECT COUNT(*) FROM users WHERE rfid = '{rfid}'")
            result = c.fetchone()
            if result[0] > 0:
                tk.messagebox.showerror("Erro", "RFID já existe na base de dados.")
            else:
                # Insere o novo utilizador na tabela de users
                c.execute(f"INSERT INTO users (name, rfid, city) VALUES ('{name_entry.get()}', '{rfid_entry.get()}', '{city_entry.get()}')")
                db.commit()
                db.close()
                tk.messagebox.showinfo("Sucesso", "Utilizador adicionado com sucesso!")
                new_user_window.destroy()

        add_user_button = tk.Button(new_user_window, text="Adicionar utilizador", command=insert_user)
        add_user_button.pack(side=tk.TOP, padx=30, pady=20)

    def update_user(self):
        update_user_window = tk.Toplevel()

        rfid_label = tk.Label(update_user_window, text="RFID do utilizador:")
        rfid_label.pack()
        rfid_entry = tk.Entry(update_user_window)
        rfid_entry.pack(side=tk.TOP, padx=10, pady=10)

        def verify_user():
            rfid = rfid_entry.get()
            Session = sessionmaker(bind=self.engine)
            session = Session()
            user = session.query(User).filter_by(rfid=rfid).first()
            if user:
                update_user_window.destroy()
                self.edit_user_data(user)
            else:
                tk.messagebox.showerror("Erro", "Utilizador não encontrado na base de dados.")

        verify_button = tk.Button(update_user_window, text="Verificar", command=verify_user)
        verify_button.pack(side=tk.TOP, padx=30, pady=20)

    def edit_user_data(self, user):
        edit_user_window = tk.Toplevel()

        name_label = tk.Label(edit_user_window, text="Novo Nome:")
        name_label.pack()
        name_entry = tk.Entry(edit_user_window)
        name_entry.pack(side=tk.TOP, padx=10, pady=10)

        city_label = tk.Label(edit_user_window, text="Nova Cidade:")
        city_label.pack()
        city_entry = tk.Entry(edit_user_window)
        city_entry.pack(side=tk.TOP, padx=10, pady=10)

        def save_user():
            # Conecta-se à database e atualiza os dados do utilizador
            Session = sessionmaker(bind=self.engine)
            session = Session()
            user_to_update = session.query(User).get(user.id)
            user_to_update.name = name_entry.get()
            user_to_update.city = city_entry.get()
            session.commit()
            session.close()
            edit_user_window.destroy()
            tk.messagebox.showinfo("Sucesso", "Dados do utilizador atualizados com sucesso!")
        
        save_user_button = tk.Button(edit_user_window, text="Guardar Alterações", command=save_user)
        save_user_button.pack(side=tk.TOP, padx=30, pady=20)

    def update_database(self):

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        # Atualiza os dados da tabela de utilizadores
        for city, id in localidades.items():
            url = api + str(id)
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                temp_min = data['data'][0]['tMin']
                temp_max = data['data'][0]['tMax']
                precipita_prob = data['data'][0]['precipitaProb']
                c.execute(f"UPDATE users SET temp_min = {temp_min}, temp_max = {temp_max}, precipita_prob = {precipita_prob} WHERE city = '{city}'")

        conn.commit()
        conn.close()

class WeatherAPI:
    def __init__(self, api):
        self.api = api

    def get_weather(self, city):
        url = self.api + str(localidades[city])
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            return None


class WeatherApp:
    def __init__(self, database):
        self.database = database
        self.weather_api = WeatherAPI(api)
        self.root = tk.Tk()
        self.root.title("Previsão Meteorológica")

        #self.root.title("Previsão Meteorológica")

        # Cria o frame que contém o campo de RFID
        rfid_frame = tk.Frame(self.root)
        rfid_frame.pack(side=tk.TOP, padx=20, pady=20)

        # Cria o label e o entry do campo de RFID
        self.rfid_label = tk.Label(rfid_frame, text="Passe o seu cartão:")
        self.rfid_label.pack(side=tk.LEFT)

        self.rfid_entry = tk.Entry(rfid_frame)
        self.rfid_entry.pack()

        # Adiciona o bind na tecla Enter do widget Entry
        self.rfid_entry.bind('<Return>', lambda event: self.display_weather())

        # Cria o botão para exibir a previsão meteorológica
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, padx=10, pady=10)

        display_button = tk.Button(button_frame, text="Exibir previsão meteorológica", command=self.display_weather)
        display_button.pack(side=tk.TOP, padx=10, pady=10)
        
        # Cria um botão para adicionar um novo utilizador
        add_user_button_frame = tk.Frame(self.root)
        add_user_button_frame.pack(side=tk.TOP, padx=10, pady=10)
        
        add_user_button = tk.Button(add_user_button_frame, text="Adicionar Utilizador", command=self.database.add_user)
        add_user_button.pack()
        
        # Cria o botão para atualizar a database
        update_button_frame = tk.Frame(self.root)
        update_button_frame.pack(side=tk.TOP, padx=10, pady=10)

        update_button = tk.Button(update_button_frame, text="Atualizar database", command=self.update_database)
        update_button.pack()
        
        # Cria o botão para atualizar o utilizador
        update_user_button_frame = tk.Frame(self.root)
        update_user_button_frame.pack(side=tk.TOP, padx=10, pady=10)
        
        update_user_button = tk.Button(update_user_button_frame, text="Atualizar dados do utilizador", command=self.database.update_user)
        update_user_button.pack()
        if self.root:
            self.root.mainloop()

    def display_weather(self):
        rfid = self.rfid_entry.get()
        name, city = self.database.authenticate(rfid)
        if name and city:
            if city in localidades:
                data = self.weather_api.get_weather(city)
                if data:
                    self.rfid_entry.delete(0, tk.END)
                    # Exibe os dados da previsão meteorológica
                    tk.messagebox.showinfo("Previsão Meteorológica", f"Olá, {name}!\n\nPrevisão para {city}:\n"
                                                                    f"Temperatura mínima: {data['data'][0]['tMin']}°C\n"
                                                                    f"Temperatura máxima: {data['data'][0]['tMax']}°C\n"
                                                                    f"Probabilidade de precipitação: {data['data'][0]['precipitaProb']}%")
                    
                else:
                    self.rfid_entry.delete(0, tk.END)
                    tk.messagebox.showerror("Erro", "Falha ao obter dados da previsão meteorológica.")
            else:
                self.rfid_entry.delete(0, tk.END)
                tk.messagebox.showerror("Erro", "Não é possível mostrar a previsão da sua cidade.")
        else:
            self.rfid_entry.delete(0, tk.END)
            tk.messagebox.showerror("Erro", "Utilizador não autenticado.")

    def update_database(self):
        self.database.update_database()

db = Database('database.db')
app = WeatherApp(db)



import unittest
from unittest.mock import patch

class TestUserVerification(unittest.TestCase):
    def verify_user(self, rfid_entry):
        # Implemente a lógica da função verify_user() aqui
        # Certifique-se de definir self.engine, update_user_window e outras dependências corretamente
        pass

    @patch('tkinter.messagebox.showerror')
    def test_verify_user_existing_user(self, mock_showerror):
        # Simula a entrada do usuário existente
        rfid_entry = "RFID_EXISTENTE"

        # Chama a função verify_user()
        result = self.verify_user(rfid_entry)


        # Verifica se showerror() foi chamada corretamente
        mock_showerror.assert_not_called()

    @patch('tkinter.messagebox.showerror')
    def test_verify_user_non_existing_user(self, mock_showerror):
        # Simula a entrada de um usuário não existente
        rfid_entry = "RFID_NAO_EXISTENTE"

        # Chama a função verify_user()
        result = self.verify_user(rfid_entry)

        # Verifica se showerror() foi chamada corretamente com a mensagem de erro esperada
        mock_showerror.assert_called_once_with("Erro", "Utilizador não encontrado na base de dados.")

if __name__ == '__main__':
    unittest.main()

