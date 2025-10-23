from .rules import BattleResult

class Renderer:
    def __init__(self, output="console", language="ja", gui_callback=None,owner=None):
        self.output = output
        self.gui_callback = gui_callback
        self.builder = MessageBuilder(language)
        self.owner = owner

    def render_event(self, event, **kwargs):
        """ゲームロジックから呼ばれる：event_typeをメッセージ化して出力"""
        if isinstance(event, BattleResult):
            event_type = event.status
            kwargs.update(
                winner=event.winner,
                loser=event.loser,
                damage=event.damage,
                declared=event.declared,
            )
        else:
            event_type = event

        message = self.builder.build(event_type, **kwargs)
        visibility = kwargs.get("visibility", "public")
        target = kwargs.get("target", None)

        self._send(message,visibility,target)

    def _send(self, message: str,visibilty = "public",target = None):
        if self.output == "console":
            print(message)
        elif self.output == "gui" and self.gui_callback:
            if visibilty == "public":
                self.gui_callback(message)
            elif visibilty == "private" and target == self.owner:
                self.gui_callback(message)
        else:
            raise ValueError(f"未対応の出力先: {self.output}")

    def show_message(self, message: str,visibilty = "public",target = None):
        self._send(message,visibilty,target)

class MessageBuilder:
    def __init__(self, language="ja"):
        self.language = language
        self.templates = {
            "ja": {
                "phase_start": "[ {phase}フェイズ開始 ]",
                "battle_draw": "👉 あいこ！ 続行",
                "battle_win": "👉 {loser} が {damage} ダメージ！",
                "bluff_success": "👉 [ブラフ成功] {winner} が宣言通りの手で勝利！ {loser} に {damage} ダメージ！",
                "bluff_fail": "👉 [ブラフ失敗] {loser} が宣言「{declared}」に失敗！ {loser} に {damage} ダメージ！",
                "deck_draw": "👉 デッキ切れ！ 引き分け！",
                "prompt_input": "👉 あなたの手を選んでください: ",
            }
        }

    def build(self, event_type: str, **kwargs) -> str:
        template = self.templates[self.language].get(event_type, f"[未定義:{event_type}]")
        return template.format(**kwargs)