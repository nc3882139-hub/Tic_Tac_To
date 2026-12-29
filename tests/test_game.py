import unittest
import random
import tempfile
from pathlib import Path

from tic_tac_to.ai import choose_basic_move, choose_medium_move
from tic_tac_to.game import TicTacTo
from tic_tac_to.statistics import StatisticsStore


class FakeLabel:
    def config(self, **options):
        self.options = options


class FakeStatistics:
    def __init__(self, game):
        self.game = game

    def record_result(self, mode, winner):
        self.game.scores[winner] += 1
        self.game.scores["Total"] += 1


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

    def test_returns_exact_cells_for_all_winning_combinations(self):
        combinations = [
            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),
            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),
            (0, 4, 8),
            (2, 4, 6),
        ]
        for combination in combinations:
            board = [""] * 9
            for index in combination:
                board[index] = "X"
            game = self.make_game(board)

            self.assertEqual(game.get_winning_cells(), combination)

    def test_occupied_cell_cannot_be_changed(self):
        game = TicTacTo.__new__(TicTacTo)
        game.board = [""] * 9
        game.game_over = False
        game.current_players = "X"
        game.game_mode = "pvp"
        game.ai_thinking = False
        game.event_sequence = 0
        game.event_stream = []
        game.match_started_at = None
        game.event_stream_widget = None
        game.log_event = lambda *args, **kwargs: None
        game.animate_symbol = lambda index, player: None
        game.play_tone = lambda frequency: None
        game.check_game_status = lambda: None

        TicTacTo.player_move(game, 0)
        TicTacTo.player_move(game, 0)

        self.assertEqual(game.board[0], "X")

    def test_move_is_blocked_after_game_completion(self):
        game = TicTacTo.__new__(TicTacTo)
        game.board = [""] * 9
        game.game_over = True
        game.current_players = "X"
        game.game_mode = "pvp"
        game.ai_thinking = False
        game.event_sequence = 0
        game.event_stream = []
        game.match_started_at = None
        game.event_stream_widget = None
        game.log_event = lambda *args, **kwargs: None
        game.animate_symbol = lambda index, player: None
        game.play_tone = lambda frequency: None
        game.check_game_status = lambda: None

        TicTacTo.player_move(game, 4)

        self.assertEqual(game.board[4], "")

    def test_human_move_is_blocked_while_ai_is_thinking(self):
        game = TicTacTo.__new__(TicTacTo)
        game.board = [""] * 9
        game.game_over = False
        game.current_players = "O"
        game.game_mode = "pvc"
        game.ai_thinking = True
        game.animate_symbol = lambda index, player: None
        game.play_tone = lambda frequency: None
        game.check_game_status = lambda: None

        TicTacTo.player_move(game, 4)

        self.assertEqual(game.board[4], "")

    def test_basic_ai_uses_center_for_opening_move(self):
        self.assertEqual(choose_basic_move([""] * 9), 4)

    def test_basic_ai_returns_first_available_preferred_corner(self):
        board = ["", "O", "X", "", "X", "", "", "", ""]

        self.assertEqual(choose_basic_move(board), 0)

    def test_medium_ai_takes_immediate_winning_move(self):
        board = ["O", "O", "", "X", "X", "", "", "", ""]

        self.assertEqual(choose_medium_move(board), 2)

    def test_medium_ai_prefers_center_on_opening(self):
        self.assertEqual(choose_medium_move([""] * 9, random.Random(1)), 4)

    def test_medium_ai_blocks_immediate_opponent_win(self):
        board = ["X", "X", "", "O", "", "", "", "", "O"]

        self.assertEqual(choose_medium_move(board), 2)

    def test_medium_ai_does_not_move_after_game_completion(self):
        board = ["X", "X", "X", "O", "O", "", "", "", ""]

        self.assertIsNone(choose_medium_move(board))

    def test_medium_ai_rejects_invalid_board(self):
        self.assertIsNone(choose_medium_move([""] * 8))

    def test_medium_ai_returns_no_move_on_completed_draw(self):
        board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]

        self.assertIsNone(choose_medium_move(board))

    def test_player_name_defaults_and_formatting(self):
        game = TicTacTo.__new__(TicTacTo)

        self.assertEqual(game.clean_player_name("  nova  pilot ", "PLAYER X"), "NOVA PILOT")
        self.assertEqual(game.clean_player_name("", "PLAYER X"), "PLAYER X")

    def test_completed_match_updates_statistics_exactly_once(self):
        game = TicTacTo.__new__(TicTacTo)
        game.board = ["X", "X", "X", "", "O", "", "", "O", ""]
        game.game_over = False
        game.scores = {"X": 0, "O": 0, "Draw": 0, "Total": 0}
        game.game_mode = "pvp"
        game.statistics = FakeStatistics(game)
        game.event_sequence = 0
        game.event_stream = []
        game.match_started_at = None
        game.event_stream_widget = None
        game.log_event = lambda *args, **kwargs: None
        game.status_label = FakeLabel()
        game.active_player_label = FakeLabel()
        game.get_player_name = lambda player: player
        game.update_scoreboard = lambda: None
        game.update_active_profile = lambda player: None
        game.sync_current_scores = lambda: None
        game.animate_winning_line = lambda player: None
        game.schedule_post_match = lambda player: None
        game.play_tone = lambda frequency: None

        game.check_game_status()
        game.check_game_status()

        self.assertEqual(game.scores["X"], 1)
        self.assertEqual(game.scores["Total"], 1)

    def test_statistics_persist_and_distinguish_core_wins(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "statistics.json"
            store = StatisticsStore(path)
            store.record_result("pvc", "O")
            reloaded = StatisticsStore(path)

            self.assertEqual(reloaded.get_mode("pvc")["Core"], 1)
            self.assertEqual(reloaded.get_mode("pvc")["Total"], 1)


if __name__ == "__main__":
    unittest.main()
