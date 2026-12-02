import tkinter as tk

# ---------- 파스텔 팔레트 ----------
BG       = "#FFF4EC"   # 배경 (크림 피치)
CARD     = "#FFFFFF"   # 카드
CANVAS   = "#FFE3D6"   # 일러스트 배경
TEXT     = "#5A4A42"   # 기본 글자
SUBTEXT  = "#9C8A80"   # 보조 글자
ACCENT   = "#F4A59A"   # 포인트 (코랄 핑크)
GREEN    = "#A8DDB5"   # 성공 / 구매
RED      = "#F5A3A3"   # 오류 / 반환
BLUE     = "#8DBDE8"   # 안내
YELLOW   = "#FFD9A0"   # 빠른 금액 버튼
TRACK    = "#F3E3D8"   # 게이지 배경
LCD_BG   = "#E6F6EC"   # 투입금 표시창
LCD_FG   = "#3F8F66"
RECEIPT  = "#FFFDF5"
FONT     = "맑은 고딕"

# 메시지 글자색 (파스텔 배경에서도 읽히도록 조금 진하게)
MSG_OK, MSG_ERR, MSG_INFO, MSG_WARN = "#3F8F66", "#D9534F", "#4A86C5", "#D9822B"


class FlatButton(tk.Label):
    """OS와 상관없이 색이 잘 먹는 커스텀 버튼 (Label 기반)"""
    def __init__(self, master, text, command, bg=ACCENT, fg=TEXT,
                 font=(FONT, 11, "bold"), **kw):
        super().__init__(master, text=text, bg=bg, fg=fg, font=font,
                         cursor="hand2", padx=10, pady=6, **kw)
        self.normal, self.hover = bg, self._darken(bg)
        self.command, self.enabled = command, True
        self.bind("<Enter>", lambda e: self.enabled and self.config(bg=self.hover))
        self.bind("<Leave>", lambda e: self.enabled and self.config(bg=self.normal))
        self.bind("<Button-1>", lambda e: self.enabled and self.command())

    @staticmethod
    def _darken(color):
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        return f"#{int(r*0.93):02x}{int(g*0.93):02x}{int(b*0.93):02x}"

    def disable(self):
        self.enabled = False
        self.config(bg="#E4DAD3", fg="#B3A69D", cursor="arrow")


class CoffeeVendingMachine:
    MAX_STOCK = 10

    def __init__(self, root):
        self.root = root
        root.title("커피 자판기")
        root.geometry("440x760")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.coffee_price = 300
        self.last_coffee = 10
        self.change = 10000        # 자판기가 보유한 거스름돈
        self.money = 0             # 현재 투입된 금액
        self.qty = 1
        self.sold_out = False

        self.build_ui()
        self.refresh()

    # ---------- UI ----------
    def build_ui(self):
        tk.Label(self.root, text="☕ COFFEE MACHINE", bg=BG, fg=ACCENT,
                 font=(FONT, 20, "bold")).pack(pady=(18, 0))
        tk.Label(self.root, text=f"한 잔 {self.coffee_price}원", bg=BG, fg=SUBTEXT,
                 font=(FONT, 11)).pack(pady=(0, 8))

        self.canvas = tk.Canvas(self.root, width=400, height=150, bg=CANVAS,
                                highlightthickness=0)
        self.canvas.pack(padx=20)
        self.draw_cup()

        # 재고 게이지
        stock = tk.Frame(self.root, bg=BG)
        stock.pack(fill="x", padx=24, pady=(10, 0))
        self.stock_label = tk.Label(stock, bg=BG, fg=TEXT, font=(FONT, 10, "bold"))
        self.stock_label.pack(anchor="w")
        self.gauge = tk.Canvas(stock, width=392, height=12, bg=TRACK,
                               highlightthickness=0)
        self.gauge.pack(pady=3)
        self.gauge_bar = self.gauge.create_rectangle(0, 0, 0, 12, fill=GREEN, width=0)

        # 수량 선택
        qty_card = tk.Frame(self.root, bg=CARD)
        qty_card.pack(fill="x", padx=20, pady=8)
        tk.Label(qty_card, text="수량", bg=CARD, fg=TEXT,
                 font=(FONT, 11)).pack(side="left", padx=14, pady=10)
        FlatButton(qty_card, "+", lambda: self.change_qty(1),
                   bg=YELLOW, width=2).pack(side="right", padx=(4, 12))
        self.qty_label = tk.Label(qty_card, text="1", bg=CARD, fg=TEXT,
                                  font=(FONT, 16, "bold"), width=3)
        self.qty_label.pack(side="right")
        FlatButton(qty_card, "−", lambda: self.change_qty(-1),
                   bg=YELLOW, width=2).pack(side="right")

        # 금액 카드
        money_card = tk.Frame(self.root, bg=CARD)
        money_card.pack(fill="x", padx=20)
        row = tk.Frame(money_card, bg=CARD)
        row.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(row, text="총 금액", bg=CARD, fg=SUBTEXT, font=(FONT, 10)).pack(side="left")
        self.total_label = tk.Label(row, bg=CARD, fg=ACCENT, font=(FONT, 13, "bold"))
        self.total_label.pack(side="right")

        tk.Label(money_card, text="투입 금액", bg=CARD, fg=SUBTEXT,
                 font=(FONT, 10)).pack(anchor="w", padx=14, pady=(6, 0))
        self.money_label = tk.Label(money_card, bg=LCD_BG, fg=LCD_FG,
                                    font=("Consolas", 22, "bold"), anchor="e",
                                    padx=12, pady=6)
        self.money_label.pack(fill="x", padx=14, pady=(2, 8))

        quick = tk.Frame(money_card, bg=CARD)
        quick.pack(pady=(0, 10))
        for amt in (100, 500, 1000, 5000, 10000):
            FlatButton(quick, f"+{amt}", lambda a=amt: self.add_money(a),
                       bg=YELLOW, font=(FONT, 9, "bold")).pack(side="left", padx=2)

        # 상태 메시지
        self.msg = tk.Label(self.root, text="수량을 고르고 돈을 넣어주세요.",
                            bg=BG, fg=MSG_INFO, font=(FONT, 10, "bold"),
                            wraplength=390, height=2)
        self.msg.pack(pady=(8, 2))

        # 구매 / 반환
        btns = tk.Frame(self.root, bg=BG)
        btns.pack(pady=4)
        self.buy_btn = FlatButton(btns, "☕  구매하기", self.buy, bg=GREEN,
                                  font=(FONT, 13, "bold"), width=14)
        self.buy_btn.pack(side="left", padx=5)
        self.refund_btn = FlatButton(btns, "돈 반환", self.refund, bg=RED,
                                     font=(FONT, 13, "bold"), width=8)
        self.refund_btn.pack(side="left", padx=5)

        # 영수증 로그
        tk.Label(self.root, text="RECEIPT", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 9, "bold")).pack(pady=(10, 0))
        self.log = tk.Text(self.root, height=7, width=50, bg=RECEIPT, fg=TEXT,
                           font=("Consolas", 9), state="disabled", relief="flat",
                           padx=8, pady=6, highlightthickness=1,
                           highlightbackground=TRACK)
        self.log.pack(padx=20, pady=(2, 12))
        self.write_log("커피 자판기입니다.")

    def draw_cup(self):
        c = self.canvas
        c.delete("all")
        c.create_oval(140, 112, 260, 134, fill="#F2CDBB", outline="")      # 접시
        c.create_polygon(160, 60, 240, 60, 232, 118, 168, 118,
                         fill="#FFFFFF", outline="#F2CDBB", width=2)         # 컵
        c.create_arc(228, 70, 266, 106, start=-90, extent=180,
                     style="arc", outline="#FFFFFF", width=6)               # 손잡이
        c.create_oval(160, 54, 240, 70, fill="#D9A98A", outline="#FFFFFF", width=2)  # 커피
        for x in (180, 200, 220):                                           # 김
            c.create_line(x, 44, x - 6, 30, x + 6, 16, x, 4, smooth=True,
                          fill="#FFFFFF", width=3)
        for x, y in ((50, 40), (350, 50), (80, 110), (330, 105)):           # 장식
            c.create_text(x, y, text="✦", fill="#FFFFFF", font=(FONT, 14))

    # ---------- 유틸 ----------
    def write_log(self, text):
        self.log.config(state="normal")
        self.log.insert("end", "▸ " + text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def set_msg(self, text, color):
        self.msg.config(text=text, fg=color)

    def refresh(self):
        self.stock_label.config(text=f"남은 커피: {self.last_coffee}잔")
        w = int(392 * self.last_coffee / self.MAX_STOCK)
        color = GREEN if self.last_coffee > 5 else YELLOW if self.last_coffee > 2 else RED
        self.gauge.coords(self.gauge_bar, 0, 0, w, 12)
        self.gauge.itemconfig(self.gauge_bar, fill=color)
        self.qty_label.config(text=str(self.qty))
        self.total_label.config(text=f"{self.coffee_price * self.qty:,}원")
        self.money_label.config(text=f"{self.money:,} 원")

    def change_qty(self, d):
        if self.sold_out:
            return
        self.qty = max(1, min(self.qty + d, 99))
        self.refresh()

    def add_money(self, amt):
        if self.sold_out:
            return
        self.money += amt
        self.set_msg(f"{amt}원이 투입되었습니다.", MSG_INFO)
        self.refresh()

    def refund(self):
        if self.money > 0:
            self.write_log(f"{self.money}원 반환")
            self.set_msg(f"{self.money}원을 반환했습니다.", MSG_INFO)
            self.money = 0
            self.refresh()

    # ---------- 핵심 로직 ----------
    def buy(self):
        if self.sold_out:
            return
        coffee = self.qty

        if coffee > self.last_coffee:
            msg = f"재고가 부족합니다. 최대 {self.last_coffee}잔까지 주문 가능합니다."
            self.write_log(msg)
            self.set_msg(msg, MSG_ERR)
            return

        total = self.coffee_price * coffee
        self.write_log(f"총 금액: {total}원")

        if self.money < total:
            msg = f"돈이 {total - self.money}원 부족합니다. {self.money}원을 반환합니다."
            self.write_log(msg)
            self.set_msg(msg, MSG_ERR)
            self.money = 0
            self.refresh()
            return

        return_money = self.money - total

        if return_money > self.change:
            msg = f"거스름돈이 부족합니다. {self.money}원을 전액 반환합니다."
            self.write_log(msg)
            self.set_msg(msg, MSG_ERR)
            self.money = 0
            self.refresh()
            return

        self.change -= return_money
        self.last_coffee -= coffee
        self.money = 0
        self.qty = min(self.qty, max(1, self.last_coffee))
        self.write_log(f"커피 {coffee}잔 판매 / 거스름돈 {return_money}원")
        self.set_msg(f"커피 {coffee}잔이 나왔습니다! 거스름돈 {return_money}원", MSG_OK)
        self.refresh()

        if self.last_coffee <= 0:
            self.finish()

    def finish(self):
        self.sold_out = True
        self.write_log("커피가 모두 소진되었습니다. 판매를 종료합니다.")
        self.write_log(f"자판기에 남은 거스름돈: {self.change}원")
        self.set_msg(f"품절! 남은 거스름돈: {self.change}원", MSG_WARN)
        self.buy_btn.disable()
        self.refund_btn.disable()
        self.canvas.create_rectangle(0, 0, 400, 150, fill="#FFFFFF", stipple="gray75")
        self.canvas.create_text(200, 75, text="SOLD OUT", fill=ACCENT,
                                font=(FONT, 28, "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    CoffeeVendingMachine(root)
    root.mainloop()