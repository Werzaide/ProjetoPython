import unittest
from unittest.mock import patch
import Prototpocomtestesunitarios

if __name__ == '__main__':
    class TestUserVerification(unittest.TestCase):


        def verify_user(self, rfid_entry):
            pass

        @patch('tkinter.messagebox.showerror')
        def test_verify_user_existing_user(self, mock_showerror):
            rfid_entry = "313"

            result = self.verify_user(rfid_entry)


            mock_showerror.assert_not_called()

        @patch('tkinter.messagebox.showerror')
        def test_verify_user_non_existing_user():
            rfid_entry = "5555"

            try:
                main.verify_user(rfid_entry)
                self.fail("ValueErrorr not raised")
            except ValueErrorr as e:
                self.assertEqual(str(e), "User not found.")

if __name__ == '__main__':
    unittest.main()
