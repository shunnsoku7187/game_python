from .providers import AIInputProvider,GUIInputProvider,HANDS

class Player:
    def __init__(self, name,renderer):
      self.name = name
      self.life = 5
      self.hand = []
      self.bluff_declared = None  # current declared bluff
      self.vote = None
      self.provider = None
      self.is_ai = True
      self.renderer = renderer

    def initialize(self, is_ai=True,root = None):
      self.life = 5
      self.hand = []
      self.vote = None
      self.bluff_declared = None

      self.is_ai = is_ai
      # is_aiに応じてProviderを設定
      self.provider = AIInputProvider() if self.is_ai else GUIInputProvider(root)
      print(f"DEBAG [{self.name}]を{'AI' if self.is_ai else 'Human'}で設定")

    def choose_vote(self):
      self.vote = self.provider.choose_vote(self)
      self.renderer.show_message(f"[{self.name}] の投票: {self.vote}",visibilty = "private",target = self)

    def receive_cards(self,cards):
      self.hand.extend(cards)

    def request_prep(self,bluff_allowed=True):
      if bluff_allowed:
        self.bluff_declared = self.provider.maybe_declare(self)
        self.renderer.show_message(f"[{self.name}]の宣言: {self.bluff_declared}")
      else:
        self.bluff_declared = None

    def request_play_card(self):
      index = self.provider.choose_card(self)
      if index is None:
        print(f"DEBAG [プレイヤー{self.name}]のエラー:手札切れ")
        return None
      card = self.play_card(index)
      self.renderer.show_message(f"[プレイヤー{self.name}]は{index}番目のカード {card}をプレイ")
      return card

    def play_card(self, index=0):
      if not self.hand:
        return None
      if index < 0 or index >= len(self.hand):
        raise IndexError(f"Hand index out of range: {index}")
      return self.hand.pop(index)

    def __repr__(self):
        return f"<Player {self.name}: life={self.life}, vote={self.vote}, hand={self.hand}>"