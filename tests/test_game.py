import unittest

from tic_tac_to.game import TicTacTo


class TicTacToLogicTests(unittest.TestCase):
    def make_game(self, board):
        game = TicTacTo.__new__(TicTacTo)
        game.board = board
        return game

    def test_detects_row_winner(self):
        game = self.make_game(["X", "X", "X", "", "O", "", "", "O", ""])

        self.assertEqual(game.check_winner(), "X")

    def test_detects_diagonal_winner(self):
        game = self.make_game(["O", "", "", "", "O", "", "", "", "O"])

        self.assertEqual(game.check_winner(), "O")

    def test_detects_draw(self):
        game = self.make_game(["X", "O", "X", "X", "O", "O", "O", "X", "X"])

        self.assertTrue(game.check_draw())


if __name__ == "__main__":
    unittest.main()
