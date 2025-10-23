#入力管理＋デバッグ用AI
import random
import tkinter as tk

HANDS = ["グー", "パー", "チョキ"]

class InputProvider:
    """プレイヤーの入力を供給するための基底クラス"""
    def choose_vote(self, player, opponent):
        raise NotImplementedError
    def maybe_declare(self, player, opponent):
        raise NotImplementedError

class AIInputProvider(InputProvider):
    """デバッグ用AI。ランダムで選択"""
    def choose_vote(self, player):
        import random
        hand = random.choice(HANDS)
        print(f"[AI_{player.name}] の選択: {hand}")
        return hand

    def maybe_declare(self, player):
        blluf_hand = random.choice(HANDS)
        print(f"[AI_{player.name}] はブラフを宣言！: {blluf_hand}")
        return blluf_hand

    def choose_card(self, player):
        """手札からランダムにカードを選んで出す"""
        if not player.hand:
            return None
        index = random.randint(0, len(player.hand) - 1)
        print(f"[AI_{player.name}] は{index}番目を選択")
        return index

class GUIInputProvider(InputProvider):
    def __init__(self, root):
        self.root = root
        self.choice = tk.StringVar()  # プレイヤーの選択を保持

    def choose_vote(self, player):
        # ボタンが押されると choice.set("グー") などが入る
        self.choice.set("")  
        win = tk.Toplevel(self.root)
        win.title(f"{player.name} の投票")

        for hand in ["グー", "チョキ", "パー"]:
            tk.Button(win, text=hand, 
                      command=lambda h=hand: self.choice.set(h)).pack()

        win.wait_variable(self.choice)
        win.destroy()
        return self.choice.get()
    
    def choose_card(self, player):
        """プレイヤーの手札から1枚を選ばせる"""
        self.choice.set(-1)
        win = tk.Toplevel(self.root)
        win.title(f"{player.name} のカード選択")

        tk.Label(win, text=f"{player.name} の手札: {player.hand}").pack(pady=5)

        for i, card in enumerate(player.hand):
            tk.Button(win, text=f"{i}: {card}",
                      command=lambda idx=i: self.choice.set(idx)).pack(fill="x")

        # ボタンが押されるまで待機
        win.wait_variable(self.choice)
        idx = int(self.choice.get())
        win.destroy()
        return idx
    
    def maybe_declare(self, player, opponent=None):
        self.choice.set("")  
        win = tk.Toplevel(self.root)
        win.title(f"{player.name} のブラフ宣言")

        tk.Label(win, text="ブラフを宣言しますか？").pack(pady=5)

        # 宣言しないボタン
        tk.Button(win, text="宣言しない", 
                  command=lambda: self.choice.set("")).pack(fill="x", pady=2)

        # 3択（グー・チョキ・パー）
        for hand in ["グー", "チョキ", "パー"]:
            tk.Button(win, text=f"{hand} を宣言",
                      command=lambda h=hand: self.choice.set(h)).pack(fill="x", pady=2)

        win.wait_variable(self.choice)
        choice = self.choice.get()
        win.destroy()

        return choice if choice else None