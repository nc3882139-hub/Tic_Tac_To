"""Persistent per-mode and career statistics."""

import json
from pathlib import Path


class StatisticsStore:
    def __init__(self, path=None):
        self.path = path or (
            Path.home() / ".tic_tac_to_nexus" / "statistics.json"
        )
        self.data = self._load()

    def get_mode(self, mode):
        return self.data["modes"].setdefault(mode, self._empty_mode(mode))

    def record_result(self, mode, winner):
        mode_stats = self.get_mode(mode)
        mode_stats["Total"] += 1
        if winner:
            result_key = self._result_key(mode, winner)
            mode_stats[result_key] += 1
            streak_player = mode_stats["current_streak"]["player"]
            streak_count = mode_stats["current_streak"]["count"]
            if streak_player == result_key:
                streak_count += 1
            else:
                streak_player = result_key
                streak_count = 1
            mode_stats["current_streak"] = {
                "player": streak_player,
                "count": streak_count,
            }
            longest_key = f"longest_{result_key}_streak"
            mode_stats[longest_key] = max(
                mode_stats[longest_key],
                streak_count,
            )
        else:
            mode_stats["Draw"] += 1
            mode_stats["current_streak"] = {"player": "Draw", "count": 0}
        self._calculate_percentages(mode_stats)
        self._save()
        return mode_stats

    def reset(self):
        self.data = self._empty_data()
        self._save()

    def career_summary(self):
        modes = self.data["modes"]
        total_matches = sum(mode["Total"] for mode in modes.values())
        victories = sum(
            mode["X"] + mode["O"] for mode in modes.values()
        )
        human_wins = modes["pvp"].get("X", 0) + modes["pvc"].get("Human", 0)
        core_wins = modes["pvc"].get("Core", 0)
        pvp_o_wins = modes["pvp"].get("O", 0)
        draws = sum(mode["Draw"] for mode in modes.values())
        return {
            "total_matches": total_matches,
            "total_victories": victories,
            "total_defeats": victories,
            "draw_percentage": _percentage(draws, total_matches),
            "win_rate": _percentage(victories, total_matches),
            "most_successful": max(
                (
                    ("PLAYER X", modes["pvp"].get("X", 0)),
                    ("PLAYER O", pvp_o_wins),
                    ("HUMAN", modes["pvc"].get("Human", 0)),
                    ("NEXUS CORE", core_wins),
                ),
                key=lambda item: item[1],
            )[0],
            "human_wins": human_wins,
            "core_wins": core_wins,
        }

    def _load(self):
        try:
            if self.path.exists():
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and "modes" in data:
                    data.setdefault("modes", {})
                    data["modes"].setdefault("pvp", self._empty_mode("pvp"))
                    data["modes"].setdefault("pvc", self._empty_mode("pvc"))
                    return data
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        return self._empty_data()

    def _save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(self.data, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def _empty_data(self):
        return {
            "modes": {
                "pvp": self._empty_mode("pvp"),
                "pvc": self._empty_mode("pvc"),
            }
        }

    def _empty_mode(self, mode):
        if mode == "pvc":
            return {
                "Human": 0,
                "Core": 0,
                "Draw": 0,
                "Total": 0,
                "Human_win_percentage": 0,
                "Core_win_percentage": 0,
                "current_streak": {"player": None, "count": 0},
                "longest_Human_streak": 0,
                "longest_Core_streak": 0,
            }
        return {
            "X": 0,
            "O": 0,
            "Draw": 0,
            "Total": 0,
            "X_win_percentage": 0,
            "O_win_percentage": 0,
            "current_streak": {"player": None, "count": 0},
            "longest_X_streak": 0,
            "longest_O_streak": 0,
        }

    def _result_key(self, mode, winner):
        if mode != "pvc":
            return winner
        return "Human" if winner == "X" else "Core"

    def _calculate_percentages(self, mode_stats):
        total = mode_stats["Total"]
        if "Human" in mode_stats:
            mode_stats["Human_win_percentage"] = _percentage(
                mode_stats["Human"],
                total,
            )
            mode_stats["Core_win_percentage"] = _percentage(
                mode_stats["Core"],
                total,
            )
        else:
            mode_stats["X_win_percentage"] = _percentage(
                mode_stats["X"],
                total,
            )
            mode_stats["O_win_percentage"] = _percentage(
                mode_stats["O"],
                total,
            )


def _percentage(value, total):
    return round(value * 100 / total, 1) if total else 0
