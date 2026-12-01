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
CITIES = {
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

        name_label = tk.Label(new_user_window, text="Name:")
        name_label.pack()
        name_entry = tk.Entry(new_user_window)
        name_entry.pack(side=tk.TOP, padx=10, pady=10)

        rfid_label = tk.Label(new_user_window, text="RFID:")
        rfid_label.pack()
        rfid_entry = tk.Entry(new_user_window)
        rfid_entry.pack(side=tk.TOP, padx=10, pady=10)

        city_label = tk.Label(new_user_window, text="City:")
        city_label.pack()
        city_entry = tk.Entry(new_user_window)
        city_entry.pack(side=tk.TOP, padx=10, pady=10)

        def insert_user():
            rfid = rfid_entry.get()
            db = sqlite3.connect('database.db')
            c = db.cursor()
            c.execute(f"SELECT COUNT(*) FROM users WHERE rfid = '{rfid}'")
            result = c.fetchone()
            if result[0] > 0:
                tk.messagebox.showerror("Error", "This RFID code already exists.")
            else:
                c.execute(f"INSERT INTO users (name, rfid, city) VALUES ('{name_entry.get()}', '{rfid_entry.get()}', '{city_entry.get()}')")
                db.commit()
                db.close()
                tk.messagebox.showinfo("Success", "User added.")
                new_user_window.destroy()

        add_user_button = tk.Button(new_user_window, text="Add user", command=insert_user)
        add_user_button.pack(side=tk.TOP, padx=30, pady=20)

    def update_user(self):
        update_user_window = tk.Toplevel()

        rfid_label = tk.Label(update_user_window, text="User RFID:")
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
                tk.messagebox.showerror("Error", "User not found.")

        verify_button = tk.Button(update_user_window, text="Verify", command=verify_user)
        verify_button.pack(side=tk.TOP, padx=30, pady=20)

    def edit_user_data(self, user):
        edit_user_window = tk.Toplevel()

        name_label = tk.Label(edit_user_window, text="New name:")
        name_label.pack()
        name_entry = tk.Entry(edit_user_window)
        name_entry.pack(side=tk.TOP, padx=10, pady=10)

        city_label = tk.Label(edit_user_window, text="New city:")
        city_label.pack()
        city_entry = tk.Entry(edit_user_window)
        city_entry.pack(side=tk.TOP, padx=10, pady=10)

        def save_user():
            Session = sessionmaker(bind=self.engine)
            session = Session()
            user_to_update = session.query(User).get(user.id)
            user_to_update.name = name_entry.get()
            user_to_update.city = city_entry.get()
            session.commit()
            session.close()
            edit_user_window.destroy()
            tk.messagebox.showinfo("Success", "User details updated.")

        save_user_button = tk.Button(edit_user_window, text="Save changes", command=save_user)
        save_user_button.pack(side=tk.TOP, padx=30, pady=20)

    def update_database(self):

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        for city, id in CITIES.items():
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
        url = self.api + str(CITIES[city])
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
        self.root.title("Weather forecast")


        rfid_frame = tk.Frame(self.root)
        rfid_frame.pack(side=tk.TOP, padx=20, pady=20)

        self.rfid_label = tk.Label(rfid_frame, text="Scan your card:")
        self.rfid_label.pack(side=tk.LEFT)

        self.rfid_entry = tk.Entry(rfid_frame)
        self.rfid_entry.pack()

        self.rfid_entry.bind('<Return>', lambda event: self.display_weather())

        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, padx=10, pady=10)

        display_button = tk.Button(button_frame, text="Show forecast", command=self.display_weather)
        display_button.pack(side=tk.TOP, padx=10, pady=10)

        add_user_button_frame = tk.Frame(self.root)
        add_user_button_frame.pack(side=tk.TOP, padx=10, pady=10)

        add_user_button = tk.Button(add_user_button_frame, text="Add user", command=self.database.add_user)
        add_user_button.pack()

        update_button_frame = tk.Frame(self.root)
        update_button_frame.pack(side=tk.TOP, padx=10, pady=10)

        update_button = tk.Button(update_button_frame, text="Refresh stored forecasts", command=self.update_database)
        update_button.pack()

        update_user_button_frame = tk.Frame(self.root)
        update_user_button_frame.pack(side=tk.TOP, padx=10, pady=10)

        update_user_button = tk.Button(update_user_button_frame, text="Update user", command=self.database.update_user)
        update_user_button.pack()
        if self.root:
            self.root.mainloop()

    def display_weather(self):
        rfid = self.rfid_entry.get()
        name, city = self.database.authenticate(rfid)
        if name and city:
            if city in CITIES:
                data = self.weather_api.get_weather(city)
                if data:
                    self.rfid_entry.delete(0, tk.END)
                    tk.messagebox.showinfo("Weather forecast", f"Hello, {name}!\n\nForecast for {city}:\n"
                                                                    f"Minimum temperature: {data['data'][0]['tMin']}°C\n"
                                                                    f"Maximum temperature: {data['data'][0]['tMax']}°C\n"
                                                                    f"Precipitation probability: {data['data'][0]['precipitaProb']}%")

                else:
                    self.rfid_entry.delete(0, tk.END)
                    tk.messagebox.showerror("Error", "Could not retrieve the weather forecast.")
            else:
                self.rfid_entry.delete(0, tk.END)
                tk.messagebox.showerror("Error", "Forecast unavailable for your city.")
        else:
            self.rfid_entry.delete(0, tk.END)
            tk.messagebox.showerror("Error", "RFID code not recognized.")

    def update_database(self):
        self.database.update_database()

db = Database('database.db')
app = WeatherApp(db)



import unittest
from unittest.mock import patch

class TestUserVerification(unittest.TestCase):
    def verify_user(self, rfid_entry):
        # TODO: implement verify_user().
        # TODO: initialize the engine, window and other dependencies.
        pass

    @patch('tkinter.messagebox.showerror')
    def test_verify_user_existing_user(self, mock_showerror):
        rfid_entry = "RFID_EXISTENTE"

        result = self.verify_user(rfid_entry)


        mock_showerror.assert_not_called()

    @patch('tkinter.messagebox.showerror')
    def test_verify_user_non_existing_user(self, mock_showerror):
        rfid_entry = "RFID_NAO_EXISTENTE"

        result = self.verify_user(rfid_entry)

        mock_showerror.assert_not_called()

if __name__ == '__main__':
    unittest.main()
