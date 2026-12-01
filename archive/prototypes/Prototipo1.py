import json
import sqlite3
import requests
import tkinter.messagebox
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import tkinter as tk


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

# Base.metadata.create_all(engine)

def authenticate(rfid):
    Session = sessionmaker(bind=engine)
    session = Session()

    user = session.query(User).filter_by(rfid=rfid).first()

    if user:
        return user.name, user.city
    else:
        return None, None


def get_weather(city):
    url = api_url + str(CITIES[city])
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        return None



rfid = input("Scan your card: ")

name, city = authenticate(rfid)

if name and city:
    weather_data = get_weather(city)

    if weather_data:
        temp_min = weather_data['data'][0]['tMin']
        temp_max = weather_data['data'][0]['tMax']
        precipta_prob = weather_data['data'][0]['precipitaProb']
        print(f"Hello, {name}, the weather forecast for {city}: Minimum temperature: {temp_min}°C, Maximum temperature: {temp_max}°C, Precipitation probability: {precipta_prob}")
    else:
        print("Could not retrieve the forecast for your city.")
else:
    print("RFID code not recognized.")
