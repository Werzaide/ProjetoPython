import json
import sqlite3
import requests
import tkinter.messagebox
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import tkinter as tk
from tkinter import ttk


# IPMA API
api_url = "https://api.ipma.pt/open-data/forecast/meteorology/cities/daily/"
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

engine = create_engine('sqlite:///database.db')

Base.metadata.create_all(engine)


def authenticate(rfid):
    Session = sessionmaker(bind=engine)
    session = Session()

    user = session.query(User).filter_by(rfid=rfid).first()

    if user:
        return user.name, user.city
    else:
        return None, None


def add_user():
    new_user_window = tk.Toplevel(root)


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
        db = sqlite3.connect('database.db')
        c = db.cursor()
        c.execute(f"INSERT INTO users (name, rfid, city) VALUES ('{name_entry.get()}', '{rfid_entry.get()}', '{city_entry.get()}')")
        db.commit()
        db.close()
        tk.messagebox.showinfo("Success", "User added.")
        new_user_window.destroy()

    add_user_button = tk.Button(new_user_window, text="Add user", command=insert_user)
    add_user_button.pack(side=tk.TOP, padx=30, pady=20)

def update_database():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    for city, id in CITIES.items():
        url = api_url + str(id)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            temp_min = data['data'][0]['tMin']
            temp_max = data['data'][0]['tMax']
            precipta_prob = data['data'][0]['precipitaProb']
            c.execute(f"UPDATE users SET temp_min = {temp_min}, temp_max = {temp_max}, precipita_prob = {precipta_prob} WHERE city = '{city}'")

    conn.commit()

    conn.close()


def update_user():
    update_user_window = tk.Toplevel(root)

    name_label = tk.Label(update_user_window, text="New name:")
    name_label.pack()
    name_entry = tk.Entry(update_user_window)
    name_entry.pack(side=tk.TOP, padx=10, pady=10)

    rfid_label = tk.Label(update_user_window, text="Novo RFID:")
    rfid_label.pack()
    rfid_entry = tk.Entry(update_user_window)
    rfid_entry.pack(side=tk.TOP, padx=10, pady=10)

    city_label = tk.Label(update_user_window, text="New city:")
    city_label.pack()
    city_entry = tk.Entry(update_user_window)
    city_entry.pack(side=tk.TOP, padx=10, pady=10)

    def save_user():
        db = sqlite3.connect('database.db')
        c = db.cursor()
        c.execute(f"UPDATE users SET name = '{name_entry.get()}', rfid = '{rfid_entry.get()}', city = '{city_entry.get()}' WHERE rfid = '{rfid_entry.get()}'")
        db.commit()
        db.close()

        update_user_window.destroy()

    save_user_button = tk.Button(update_user_window, text="Save changes", command=save_user)
    save_user_button.pack(side=tk.TOP, padx=30, pady=20)
def get_weather(city):
    url = api_url + str(CITIES[city])
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        return None


def display_weather():
    result_label.config(text='')

    name, city = authenticate(rfid_entry.get())

    if name and city:
        weather_data = get_weather(city)

        if weather_data:
            temp_min = weather_data['data'][0]['tMin']
            temp_max = weather_data['data'][0]['tMax']
            precipta_prob = weather_data['data'][0]['precipitaProb']
            result_label.config(text=f"Hello, {name}, the weather forecast for {city}: Minimum temperature: {temp_min}°C, Maximum temperature: {temp_max}°C, Precipitation probability: {precipta_prob}")
            rfid_entry.delete(0, 'end')
        else:
            result_label.config(text="Could not retrieve the forecast for your city.")
    else:
        result_label.config(text="RFID code not recognized.")

root = tk.Tk()
root.title("Weather forecast")

rfid_frame = tk.Frame(root)
rfid_frame.pack(side=tk.TOP, padx=20, pady=20)

rfid_label = tk.Label(rfid_frame, text="Scan your card:")
rfid_label.pack(side=tk.LEFT)

rfid_entry = tk.Entry(rfid_frame)
rfid_entry.pack()

rfid_entry.bind('<Return>', lambda event: display_weather())

button_frame = tk.Frame(root)
button_frame.pack(side=tk.TOP, padx=10, pady=10)

display_button = tk.Button(button_frame, text="Show forecast", command=display_weather)
display_button.pack()

update_button_frame = tk.Frame(root)
update_button_frame.pack(side=tk.TOP, padx=10, pady=10)

update_button = tk.Button(update_button_frame, text="Refresh forecasts", command=update_database)
update_button.pack()

add_user_button = tk.Button(root, text="Add user", command=add_user)
add_user_button.pack(side=tk.TOP, padx=10, pady=10)

update_user_button = tk.Button(root, text="Update details", command=update_user)
update_user_button.pack(side=tk.TOP, padx=10, pady=10)

result_label = tk.Label(root, text="", font=("Arial", 10, "bold"))
result_label.pack()

root.mainloop()
