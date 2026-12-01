from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ProjetocomClasses import User
import unittest

class Database:
    def __init__(self, db_file):
        self.engine = create_engine(f'sqlite:///database.db')

    def authenticate(self, rfid):
        Session = sessionmaker(bind=self.engine)
        session = Session()
        user = session.query(User).filter_by(rfid=rfid).first()
        if user:
            return user.name, user.city
        else:
            return None, None

def verify_rfid(rfid):
    db = Database('database.db')
    name, city = db.authenticate(rfid)
    if name and city:
        return True
    else:
        return False

class TestRFID(unittest.TestCase):
    # Check an existing RFID code.
    def test_existing_rfid(self):
        rfid = 313
        result = verify_rfid(rfid)
        self.assertTrue(result)

    # Check an unknown RFID code.
    def test_unknown_rfid(self):
        rfid = 999
        result = verify_rfid(rfid)
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
