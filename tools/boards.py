from .rules import BluffRule,BattleResult
from .players import Player

#盤面
class Board:
    def __init__(self,renderer):
      self.deck = []
      self.discard = []
      self.players = []
      self.renderer = renderer

    def initialize_players(self, player_infos,root = None):
      self.players = []
      for info in player_infos:
        p = Player(info['name'],self.renderer)
        p.initialize(is_ai=info.get('is_ai', True),root = root)
        self.players.append(p)
      print(f"[盤面]参加プレイヤー一覧: {', '.join(p.name for p in self.players)}")

    def vote_and_build(self):
      print("[盤面]投票受付")
      for p in self.players:
        p.choose_vote()
      print(f"[盤面]投票結果:{[p.vote for p in self.players]}")

      self.build_deck([p.vote for p in self.players])
      print(f"[盤面]デッキ枚数:{len(self.deck)} 枚")

    def build_deck(self, votes):
      base = {"グー": 1, "パー": 1, "チョキ": 1}
      for v in votes:
        base[v] += 1
      self.deck = []
      for hand, count in base.items():
        self.deck.extend([hand] * count * 20)
      import random
      random.shuffle(self.deck)
      print("[盤面]デッキを構築しました")

    def reset_bluff(self):
      for p in self.players:
        p.bluff_declared = None
        print(f"[盤面]{p.name}のブラフ:{p.bluff_declared}")

    def draw(self, player, num=5):
      drawn = self.deck[:num]
      self.deck = self.deck[num:]
      player.receive_cards(drawn)
      return drawn

    def discard_hand(self, player):
      self.discard.extend(player.hand)
      player.hand = []

    def set_hands(self):
      for p in self.players:
        self.discard_hand(p)
        self.draw(p,5)
        print(f"[盤面] {p.name} の手札: {p.hand}")

    def request_prep_players(self):
      a, b = self.players
      # Board が「誰が負けているか」を教える
      a_loss = a.life < b.life
      b_loss = b.life < a.life

      a.request_prep(bluff_allowed=a_loss)
      b.request_prep(bluff_allowed=b_loss)

    def phase_battle(self):
        print("[盤面]バトルスタート")
        rule = BluffRule()
        a, b = self.players

        while a.hand and b.hand:
            card_a = a.request_play_card()
            card_b = b.request_play_card()
            self.renderer.show_message(f"[盤面]{a.name} が {card_a} を出す | {b.name} が {card_b} を出す")

            result = rule.judge_damage(card_a, card_b, a, b)

            if result.loser and result.damage > 0:
                loser = a if result.loser == a.name else b
                loser.life -= result.damage

            self.renderer.render_event(result)

            if result.status != "battle_draw":
                return  # 勝敗がついたら終了

        # 手札切れ → 引き分け
        result = BattleResult(status="deck_draw")
        self.renderer.render_event(result)

    def is_empty(self):
      return len(self.deck) == 0

    def has_player_with_zero_life(self):
      """ライフが0以下のプレイヤーが存在するか確認"""
      return any(p.life <= 0 for p in self.players)

    def judge_game(self):
      a, b = self.players
      print(f"[盤面]ゲーム結果: {a.name}={a.life} | {b.name}={b.life}")
      if a.life > b.life:
          winner = a.name
      elif b.life > a.life:
          winner = b.name
      else:
          winner = None
      return winner

    def __repr__(self):
      return f"<Board deck={len(self.deck)} discard={len(self.discard)} players={len(self.players)}>"