import unittest
from unittest.mock import patch, MagicMock
from main import FinanceTracker, FinanceUI

class TestFinanceTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = FinanceTracker()

    def test_add_income(self):
        self.assertEqual(self.tracker.add_income(100, "Salary"), 100.0)
        self.assertEqual(self.tracker.balance, 100.0)
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0], ("Income", 100, "Salary"))

    def test_add_expense_sufficient_funds(self):
        self.tracker.add_income(200, "Salary")
        self.assertEqual(self.tracker.add_expense(50, "Groceries"), 150.0)
        self.assertEqual(self.tracker.balance, 150.0)
        self.assertEqual(len(self.tracker.transactions), 2)
        self.assertEqual(self.tracker.transactions[1], ("Expense", 50, "Groceries"))

    def test_add_expense_insufficient_funds(self):
        with self.assertRaises(ValueError) as context:
            self.tracker.add_expense(50, "Groceries")
        self.assertEqual(str(context.exception), "Not enough balance for this expense!")
        self.assertEqual(self.tracker.balance, 0.0)
        self.assertEqual(len(self.tracker.transactions), 0)

    def test_get_balance(self):
        self.assertEqual(self.tracker.get_balance(), 0.0)
        self.tracker.add_income(150, "Bonus")
        self.assertEqual(self.tracker.get_balance(), 150.0)

    def test_get_transactions(self):
        self.assertEqual(self.tracker.get_transactions(), [])
        self.tracker.add_income(100, "Salary")
        self.tracker.add_expense(50, "Groceries")
        expected_transactions = [("Income", 100, "Salary"), ("Expense", 50, "Groceries")]
        self.assertEqual(self.tracker.get_transactions(), expected_transactions)

    def test_clear(self):
        self.tracker.add_income(100, "Salary")
        self.tracker.add_expense(50, "Groceries")
        self.tracker.clear()
        self.assertEqual(self.tracker.balance, 0.0)
        self.assertEqual(self.tracker.transactions, [])

class TestFinanceUI(unittest.TestCase):
    def setUp(self):
        self.ui = FinanceUI()
        self.ui.tracker.clear()

    @patch('builtins.input', side_effect=['100', 'Salary'])
    @patch('builtins.print')
    def test_add_income_ui(self, mock_print, mock_input):
        self.ui.add_income()
        self.assertEqual(self.ui.tracker.balance, 100.0)
        self.assertEqual(len(self.ui.tracker.transactions), 1)
        self.assertEqual(self.ui.tracker.transactions[0], ("Income", 100, "Salary"))
        mock_print.assert_called_with(f"Added income! New balance: {self.ui.tracker.balance:.2f}")

    @patch('builtins.input', side_effect=['50', 'Groceries'])
    @patch('builtins.print')
    def test_add_expense_ui_sufficient_funds(self, mock_print, mock_input):
        self.ui.tracker.add_income(200, "Salary")
        self.ui.add_expense()
        self.assertEqual(self.ui.tracker.balance, 150.0)
        self.assertEqual(len(self.ui.tracker.transactions), 2)
        self.assertEqual(self.ui.tracker.transactions[1], ("Expense", 50, "Groceries"))
        mock_print.assert_called_with(f"Added expense! New balance: {self.ui.tracker.balance:.2f}")

    @patch('builtins.input', side_effect=['50', 'Groceries'])
    @patch('builtins.print')
    def test_add_expense_ui_insufficient_funds(self, mock_print, mock_input):
        self.ui.add_expense()
        mock_print.assert_called_with("Error: Not enough balance for this expense!")
        self.assertEqual(self.ui.tracker.balance, 0.0)
        self.assertEqual(len(self.ui.tracker.transactions), 0)

    @patch('builtins.print')
    def test_show_balance_ui(self, mock_print):
        self.ui.tracker.add_income(150, "Bonus")
        self.ui.show_balance()
        mock_print.assert_called_with(f"Your current balance is: {self.ui.tracker.get_balance():.2f}")

    @patch('builtins.print')
    def test_show_transactions_ui_no_transactions(self, mock_print):
        self.ui.show_transactions()
        mock_print.assert_called_with("No transactions yet.")

    @patch('builtins.print')
    def test_show_transactions_ui_with_transactions(self, mock_print):
        self.ui.tracker.add_income(100, "Salary")
        self.ui.tracker.add_expense(50, "Groceries")
        self.ui.show_transactions()
        calls = [call("\n--- Transactions ---"),
                 call("Income: 100.00 (Salary)"),
                 call("Expense: 50.00 (Groceries)")]
        mock_print.assert_has_calls(calls, any_order = False)

    @patch('builtins.input', side_effect=['123.45'])
    def test_get_number_input_valid(self, mock_input):
        result = self.ui.get_number_input("Enter a number: ")
        self.assertEqual(result, 123.45)

    @patch('builtins.input', side_effect=['abc', '456'])
    @patch('builtins.print')
    def test_get_number_input_invalid_then_valid(self, mock_print, mock_input):
        result = self.ui.get_number_input("Enter a number: ")
        self.assertEqual(result, 456.0)
        mock_print.assert_called_with("Please enter a valid number!")

    @patch('builtins.print')
    def test_show_menu(self, mock_print):
      self.ui.tracker.balance = 100.50
      self.ui.show_menu()
      calls = [call("\n--- Finance Menu ---"),
               call("1. Add Income"),
               call("2. Add Expense"),
               call("3. View Balance"),
               call("4. View Transactions"),
               call("5. Exit"),
               call(f"Current Balance: {self.ui.tracker.get_balance():.2f}")]
      mock_print.assert_has_calls(calls, any_order=False)

    @patch('builtins.input', side_effect=['5'])
    @patch('builtins.print')
    def test_start_exit(self, mock_print, mock_input):
        self.ui.start()
        mock_print.assert_called_with("Thank you for using Finance Tracker!")

    @patch('builtins.input', side_effect=['invalid', '5'])
    @patch('builtins.print')
    def test_start_invalid_choice(self, mock_print, mock_input):
        self.ui.start()
        calls = [call("Invalid choice! Please enter 1-5."),
                 call("Thank you for using Finance Tracker!")]
        mock_print.assert_has_calls(calls)
    
    @patch('main.FinanceUI.show_menu')
    @patch('builtins.input', side_effect=[KeyboardInterrupt])
    @patch('builtins.print')
    def test_start_keyboard_interrupt(self, mock_print, mock_input, mock_show_menu):
      with self.assertRaises(SystemExit) as context: # Catch SystemExit which is called by break
        self.ui.start()
      self.assertEqual(context.exception.code, None) # Check if the code is None(successful exit)

    @patch('main.FinanceUI.show_menu')
    @patch('builtins.input', side_effect=['1'])
    @patch('main.FinanceUI.add_income', side_effect=[Exception("Generic Error")])
    @patch('builtins.print')
    def test_start_generic_exception(self, mock_print, mock_add_income, mock_input, mock_show_menu):
        self.ui.start()
        mock_print.assert_called_with("Error: Generic Error")

if __name__ == '__main__':
    unittest.main()