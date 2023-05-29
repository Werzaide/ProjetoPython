import unittest
from unittest.mock import patch
import Prototpocomtestesunitarios

if __name__ == '__main__':
    class TestUserVerification(unittest.TestCase):

        
        def verify_user(self, rfid_entry):
            pass

        @patch('tkinter.messagebox.showerror')
        def test_verify_user_existing_user(self, mock_showerror):
            # Simula a entrada do uilizador que existe
            rfid_entry = "313"

            # Chama a função verify_user()
            result = self.verify_user(rfid_entry)


            # Verifica se showerror() foi chamada corretamente
            mock_showerror.assert_not_called()

        @patch('tkinter.messagebox.showerror')
        def test_verify_user_non_existing_user():
            # Simula a entrada de um usuário não existente
            rfid_entry = "5555"

            # Chama a função verify_user() do módulo main
            try:
                main.verify_user(rfid_entry)
                self.fail("ValueError not raised")
            except ValueError as e:
                self.assertEqual(str(e), "Utilizador não encontrado na base de dados.")

if __name__ == '__main__':
    unittest.main()