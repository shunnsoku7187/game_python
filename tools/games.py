from .render import Renderer
from .boards import Board

#ゲーム管理
class GameMaster:
    def __init__(self,renderer: Renderer):
        self.board = None
        self.turn_count = 0
        self.running = False
        self.renderer = renderer
        self.phase = None

    def start_game(self):
        print("=== ゲーム開始 ===")
        self.running = True
        self.initial()
        self.vote()
        self.turn_loop()
        self.end_game()

    def initial(self):
        self.phase = "初期化"
        self.turn_count = 0
        self.renderer.render_event("phase_start",phase=self.phase)
        player_infos = [{"name": "you", "is_ai": False}, {"name": "CPU", "is_ai": True}]
        self.board = Board(self.renderer)
        self.board.initialize_players(player_infos)
        print("プレイヤーと盤面を初期化しました。")

    def vote(self):
        self.phase = "投票"
        self.renderer.render_event("phase_start",phase=self.phase)
        self.board.vote_and_build()

    def turn_loop(self):
      self.phase = "turn"
      print("[ターン開始]")
      while self.running:
        self.turn_count += 1
        turn = Turn(self.turn_count, self.board, self.renderer)
        turn.execute()  # ← Board が更新される

        # GM は Board の状態を監視して次へ進むか決める
        if self.board.is_empty():  # デッキ切れ
            self.renderer.show_message("デッキ切れ！残りライフで勝敗を決定します。")
            self.running = False
        elif self.board.has_player_with_zero_life():  # ライフ0
            self.renderer.show_message("ライフ0！勝敗を決定します。")
            self.running = False

    def end_game(self):
        self.phase = "エンド"
        print("=== ゲーム終了 ===")
        winner = self.board.judge_game()
        if winner:
            self.renderer.show_message(f"ゲーム終了！{winner}の勝利！")
        else:
            self.renderer.show_message("ゲーム終了！引き分け！")

class Turn:
    def __init__(self, number, board, renderer):
        self.number = number
        self.board = board
        self.finished = False
        self.renderer = renderer

    def execute(self):
        print(f"\n=== ターン {self.number} ===")
        self.phase_setup()
        self.phase_draw()
        self.phase_prep()
        self.phase_battle()
        self.phase_end()

    def phase_setup(self):
      self.renderer.render_event("phase_start",phase="セットアップ")
      self.board.reset_bluff()

    def phase_draw(self):
      print("[ドローフェイズ]")
      self.board.set_hands()

    def phase_prep(self):
      print("[仕込みフェイズ]")
      self.board.request_prep_players()

    def phase_battle(self):
      print("[バトルフェイズ]")
      self.board.phase_battle()

    def phase_end(self):
      print("[ターン終了フェイズ]")