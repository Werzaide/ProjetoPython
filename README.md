# ProjetoPython — RFID weather forecast

Academic Python project that retrieves local weather forecasts from the Portuguese Institute for Sea and Atmosphere (IPMA). A Tkinter desktop application identifies a registered user by RFID code and displays the forecast for their city.

## Run locally

Requires Python 3, Tkinter and an internet connection for IPMA requests.

```powershell
git clone https://github.com/Werzaide/ProjetoPython.git
cd ProjetoPython
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.weather_app
```

On Linux or macOS, use `source .venv/bin/activate` and run the equivalent commands with `python`. Some Linux distributions require a separate Tkinter package.

Select **Add user**, enter a name, numeric RFID code and city (Aveiro, Porto, Faro or Lisboa). Enter the same code in the main window, or use a reader that emulates keyboard input, to retrieve minimum and maximum temperatures and precipitation probability.

The application creates `database.db` locally. Back up any existing database before updating the application.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The database tests use temporary SQLite files without opening the GUI or contacting IPMA.

## Project files

- `src/weather_app.py`: Tkinter interface, SQLAlchemy/SQLite database and IPMA requests.
- `tests/`: database tests.
- `archive/prototypes/`: earlier versions and incomplete test experiments, kept for reference.
- `docs/`: [initial diagram](docs/diagrams/Diagram.drawio.png), [final diagram](docs/diagrams/Diagramfinal.drawio.png) and [original academic reports](docs/reports/).

The original reports and diagrams are retained in their original language. RFID lookup in this project is not secure authentication; it should not be used for production access control.
