from dataclasses import dataclass
from typing import Optional

#共通のデータフォーマット
@dataclass
class BattleResult:
    def __init__(self, winner=None, loser=None, damage=0, status="continue", declared=None):
        self.winner = winner   # 勝者の名前（必要に応じてNone）
        self.loser = loser     # 敗者の名前
        self.damage = damage   # ダメージ量
        self.status = status   # 下記いずれかの状態
        self.declared = declared  # ブラフ宣言の内容（あれば）

VALID_STATUSES = {
    "continue",      # ゲーム続行（特に勝敗が決まらない）
    "battle_draw",   # あいこ
    "battle_win",    # 通常勝利（1ダメージ）
    "bluff_success", # 宣言通りの手で勝利 → 2ダメージ
    "bluff_fail",    # 宣言外の手で敗北 → 自分に2ダメージ
    "deck_draw",     # 手札切れで引き分け
}

class BaseRule:
    def judge_damage(self, card_a, card_b, player_a, player_b):
        if card_a == card_b:
            return BattleResult(status="battle_draw")

        win_map = {"グー": "チョキ", "チョキ": "パー", "パー": "グー"}
        if win_map[card_a] == card_b:
            return BattleResult(winner=player_a.name, loser=player_b.name, damage=1, status="battle_win")
        else:
            return BattleResult(winner=player_b.name, loser=player_a.name, damage=1, status="battle_win")

class BluffRule:
    def judge_damage(self, card_a, card_b, player_a, player_b):
        # あいこ → ブラフは無効、通常のあいこ処理
        if card_a == card_b:
            return BattleResult(status="battle_draw")

        # 勝敗判定用マップ
        win_map = {"グー": "チョキ", "チョキ": "パー", "パー": "グー"}

        # 各プレイヤーの勝敗チェック
        for player, opponent, my_card, op_card in [
            (player_a, player_b, card_a, card_b),
            (player_b, player_a, card_b, card_a),
        ]:
            if player.bluff_declared:
                # ブラフ成功条件: 宣言した手を実際に出し、それで勝つ
                if player.bluff_declared == my_card and win_map[my_card] == op_card:
                    return BattleResult(
                        winner=player.name,
                        loser=opponent.name,
                        damage=2,
                        status="bluff_success",
                        declared=player.bluff_declared,
                    )

                # ブラフ失敗条件: 宣言した手以外を出して負ける
                if player.bluff_declared != my_card and win_map[op_card] == my_card:
                    return BattleResult(
                        winner=opponent.name,
                        loser=player.name,
                        damage=2,
                        status="bluff_fail",
                        declared=player.bluff_declared,
                    )

        # ブラフ条件を満たさなければ通常判定
        if win_map[card_a] == card_b:
            return BattleResult(
                winner=player_a.name,
                loser=player_b.name,
                damage=1,
                status="battle_win"
            )
        else:
            return BattleResult(
                winner=player_b.name,
                loser=player_a.name,
                damage=1,
                status="battle_win"
            )