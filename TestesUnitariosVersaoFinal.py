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

# Função para verificar se o RFID está na base de dados
def verificar_rfid(rfid):
    db = Database('database.db')
    name, city = db.authenticate(rfid)
    if name and city:
        return True
    else:
        return False

# Classe de teste unitário
class TestRFID(unittest.TestCase):
    # Teste para verificar se o RFID 313 está na base de dados
    def teste_rfid_existente(self):
        rfid = 313
        resultado = verificar_rfid(rfid)
        self.assertTrue(resultado)

    # Teste para verificar se um RFID inexistente está na base de dados
    def teste_rfid_não_existente(self):
        rfid = 999
        resultado = verificar_rfid(rfid)
        self.assertFalse(resultado)

# Executar os testes
if __name__ == '__main__':
    unittest.main()
