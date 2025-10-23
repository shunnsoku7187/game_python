from tools import GameMaster,Renderer
import tkinter as tk

class TkRenderer(Renderer):
    def __init__(self, text_widget, language="ja"):
        super().__init__(output="gui", language=language, gui_callback=self.gui_callback)
        self.text_widget = text_widget

    def gui_callback(self, message):
        self.text_widget.insert("end", message + "\n")
        self.text_widget.see("end")
        self.text_widget.update_idletasks()

# GUI実行
def start_gui_game():
    root = tk.Tk()
    root.title("Bluff Game")

    text_area = tk.Text(root, width=70, height=25, state="normal")
    text_area.pack(padx=10, pady=10)

    renderer = TkRenderer(text_area)
    gm = GameMaster(renderer)

    def on_start():
        text_area.delete("1.0", "end")
        gm.start_game()

    start_btn = tk.Button(root, text="ゲーム開始", command=on_start)
    start_btn.pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    start_gui_game()