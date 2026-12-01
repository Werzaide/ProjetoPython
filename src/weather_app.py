import sqlite3
from pathlib import Path
from contextlib import closing
import requests
import tkinter as tk
import tkinter.messagebox
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

API_URL = "https://api.ipma.pt/open-data/forecast/meteorology/cities/daily/"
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
    precipitation_probability = Column("precipita_prob", Integer)


class Database:
    def __init__(self, db_file):
        self.db_file = Path(db_file).resolve()
        self.engine = create_engine(URL.create("sqlite", database=str(self.db_file)))
        Base.metadata.create_all(self.engine)

    def authenticate(self, rfid):
        Session = sessionmaker(bind=self.engine)
        with Session() as session:
            user = session.query(User).filter_by(rfid=rfid).first()
            return (user.name, user.city) if user else (None, None)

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

        def validate_input(new_text):
            return new_text.isdigit() or new_text == ""

        def insert_user():
            rfid = rfid_entry.get()

            with closing(sqlite3.connect(self.db_file)) as db:
                c = db.cursor()
                c.execute("SELECT COUNT(*) FROM users WHERE rfid = ?", (rfid,))
                if c.fetchone()[0] > 0:
                    tk.messagebox.showerror("Error", "This RFID code already exists.")
                    return
                c.execute("INSERT INTO users (name, rfid, city) VALUES (?, ?, ?)",
                          (name_entry.get(), rfid, city_entry.get()))
                db.commit()
            tk.messagebox.showinfo("Success", "User added.")
            new_user_window.destroy()

        validation = new_user_window.register(validate_input)

        rfid_entry.config(validate="key", validatecommand=(validation, '%P'))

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

        conn = sqlite3.connect(self.db_file)
        c = conn.cursor()

        for city, city_id in CITIES.items():
            url = API_URL + str(city_id)
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                temp_min = data['data'][0]['tMin']
                temp_max = data['data'][0]['tMax']
                precipitation_probability = data['data'][0]['precipitaProb']
                c.execute("UPDATE users SET temp_min = ?, temp_max = ?, precipita_prob = ? WHERE city = ?", (temp_min, temp_max, precipitation_probability, city))

        conn.commit()
        conn.close()

class WeatherAPI:
    def __init__(self, api):
        self.api = api

    def get_weather(self, city):
        url = self.api + str(CITIES[city])
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            return None


class WeatherApp:
    def __init__(self, database):
        self.database = database
        self.weather_api = WeatherAPI(API_URL)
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

def main():
    db = Database(Path(__file__).resolve().parents[1] / "database.db")
    WeatherApp(db)


if __name__ == "__main__":
    main()
