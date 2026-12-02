import customtkinter as ctk
from CoffeeMachine import Coffee   # 자판기 로직(재고/금액 계산)은 CoffeeMachine.py에 있음

ctk.set_appearance_mode("light")   # 라이트 모드 고정
FONT = "맑은 고딕"                   # 리눅스에서 깨지면 "NanumGothic" 등으로 변경

# ---------- 색상 팔레트 (카라멜 라테 톤) ----------
BG         = "#FFF4EC"   # 창 배경
CARD       = "#FFFFFF"   # 카드(흰 박스) 배경
TEXT       = "#5A4A42"   # 기본 글자색
SUB        = "#9C8A80"   # 보조 글자색 (설명, 단위)
PINK       = "#F4A59A"   # 제목 / 재고 적을 때(2잔 이하) 게이지 / hover 색
CARAMEL    = "#E2B98F"   # 구매 버튼 / 재고 충분할 때(6잔 이상) 게이지
CARAMEL_HV = "#D4A574"   # 구매 버튼에 마우스를 올렸을 때
YELLOW     = "#FFD9A0"   # +/- 및 금액 버튼
GAUGE_MID  = "#F2C14E"   # 재고 보통일 때(3~5잔) 게이지 (카라멜과 구분되는 진한 노랑)
# 메시지 색: 성공(커피 갈색) / 실패·오류(빨강) / 안내(파랑) / 경고·품절(주황)
OK, ERR, INFO, WARN = "#8B5A2B", "#D9534F", "#4A86C5", "#D9822B"


class CoffeeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("커피 자판기")
        self.geometry("460x780")
        self.resizable(False, False)
        self.configure(fg_color=BG)

        self.machine = Coffee()   # 자판기 객체 생성 (커피 10개, 보유금 5000원, 가격 300원)
        self.qty = 1              # 사용자가 선택한 커피 개수 (기본 1개)
        self.build_ui()           # 화면 구성
        self.update_view()        # 현재 재고/보유금을 화면에 반영
        self.log("커피 자판기입니다.")   # 로그창 첫 줄

    # ---------- UI 구성 ----------
    def build_ui(self):
        # 상단 제목과 가격 안내
        ctk.CTkLabel(self, text="☕ COFFEE MACHINE", text_color=PINK,
                     font=ctk.CTkFont(FONT, 22, "bold")).pack(pady=(16, 0))
        ctk.CTkLabel(self, text=f"한 잔 {self.machine.coffee_price}원",
                     text_color=SUB, font=ctk.CTkFont(FONT, 12)).pack()

        # [자판기 상태 카드] 남은 커피 / 재고 게이지 / 자판기 보유금
        status = ctk.CTkFrame(self, fg_color=CARD, corner_radius=18)
        status.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(status, text="☕", font=ctk.CTkFont(size=54)).pack(pady=(10, 0))
        self.stock_label = ctk.CTkLabel(status, text_color=TEXT,
                                        font=ctk.CTkFont(FONT, 13, "bold"))
        self.stock_label.pack()   # "남은 커피: N잔" (update_view에서 채움)
        self.stock_bar = ctk.CTkProgressBar(status, height=12, corner_radius=8,
                                            progress_color=CARAMEL)
        self.stock_bar.pack(fill="x", padx=20, pady=6)   # 재고 게이지 (10잔 기준)
        self.cash_label = ctk.CTkLabel(status, text_color=SUB, font=ctk.CTkFont(FONT, 12))
        self.cash_label.pack(pady=(0, 12))   # "자판기 보유금: N원"

        # [입력 카드] 커피 개수 / 넣은 돈 / 빠른 금액 버튼
        inp = ctk.CTkFrame(self, fg_color=CARD, corner_radius=18)
        inp.pack(fill="x", padx=20)

        # 커피 개수 선택 줄: [−] 숫자 [+]  (오른쪽부터 쌓이므로 + → 숫자 → − 순으로 pack)
        row1 = ctk.CTkFrame(inp, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkLabel(row1, text="커피 개수", text_color=TEXT,
                     font=ctk.CTkFont(FONT, 13)).pack(side="left")
        ctk.CTkButton(row1, text="+", width=34, fg_color=YELLOW, text_color=TEXT,
                      hover_color=PINK, command=lambda: self.change_qty(1)).pack(side="right")
        self.qty_label = ctk.CTkLabel(row1, text="1", width=40, text_color=TEXT,
                                      font=ctk.CTkFont(FONT, 18, "bold"))
        self.qty_label.pack(side="right")
        ctk.CTkButton(row1, text="−", width=34, fg_color=YELLOW, text_color=TEXT,
                      hover_color=PINK, command=lambda: self.change_qty(-1)).pack(side="right")

        # 넣은 돈 입력 줄: 직접 숫자를 입력하거나 아래 빠른 금액 버튼으로 채움
        row2 = ctk.CTkFrame(inp, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(row2, text="넣은 돈", text_color=TEXT,
                     font=ctk.CTkFont(FONT, 13)).pack(side="left")
        ctk.CTkLabel(row2, text="원", text_color=SUB).pack(side="right")
        self.money_entry = ctk.CTkEntry(row2, width=140, justify="right",
                                        placeholder_text="0", corner_radius=10,
                                        font=ctk.CTkFont(FONT, 15, "bold"))
        self.money_entry.pack(side="right", padx=4)
        self.money_entry.bind("<Return>", lambda e: self.on_buy())   # Enter 키 = 구매 버튼

        # 빠른 금액 버튼: 누를 때마다 입력창의 금액에 더해짐 (예: +500 두 번 = 1000)
        quick = ctk.CTkFrame(inp, fg_color="transparent")
        quick.pack(pady=(4, 14))
        for amt in (100, 500, 1000, 5000):
            ctk.CTkButton(quick, text=f"+{amt}", width=64, height=28,
                          fg_color=YELLOW, text_color=TEXT, hover_color=PINK,
                          command=lambda a=amt: self.add_money(a)).pack(side="left", padx=3)

        # [결과 메시지] 구매 결과를 색깔로 보여줌 (성공=갈색, 실패=빨강, 안내=파랑)
        self.msg = ctk.CTkLabel(self, text="돈을 넣고 구매 버튼을 눌러주세요.",
                                text_color=INFO, wraplength=400, height=44,
                                font=ctk.CTkFont(FONT, 12, "bold"))
        self.msg.pack(pady=(8, 0))

        # [구매 버튼] 누르면 on_buy 실행 (품절되면 비활성화됨)
        self.buy_btn = ctk.CTkButton(self, text="☕  커피 뽑기", height=46,
                                     corner_radius=14, fg_color=CARAMEL, text_color=TEXT,
                                     hover_color=CARAMEL_HV,
                                     font=ctk.CTkFont(FONT, 15, "bold"),
                                     command=self.on_buy)
        self.buy_btn.pack(fill="x", padx=20, pady=6)

        # [로그창] 거래 내역을 누적해서 보여줌 (사용자가 직접 수정 못 하게 disabled)
        self.logbox = ctk.CTkTextbox(self, height=170, corner_radius=14, fg_color=CARD,
                                     text_color=TEXT, font=ctk.CTkFont("Consolas", 11))
        self.logbox.pack(fill="both", expand=True, padx=20, pady=(4, 16))
        self.logbox.configure(state="disabled")

    # ---------- 유틸 ----------
    def log(self, text):
        # 로그창은 평소 잠겨 있어서, 글을 쓸 때만 잠깐 풀고 다시 잠금
        self.logbox.configure(state="normal")
        self.logbox.insert("end", "▸ " + text + "\n")
        self.logbox.see("end")   # 새 로그가 생기면 맨 아래로 스크롤
        self.logbox.configure(state="disabled")

    def set_msg(self, text, color):
        # 결과 메시지의 글자와 색 변경 (성공 OK / 실패 ERR / 안내 INFO / 경고 WARN)
        self.msg.configure(text=text, text_color=color)

    def update_view(self):
        # 자판기 상태(재고/보유금)와 선택 개수를 화면에 다시 그림. 거래 후마다 호출
        m = self.machine
        self.stock_label.configure(text=f"남은 커피: {m.total_amount}잔")
        self.stock_bar.set(m.total_amount / 10)   # 0.0 ~ 1.0 비율
        # 게이지 색: 6잔 이상 카라멜 / 3~5잔 진한 노랑 / 2잔 이하 분홍(부족 경고)
        self.stock_bar.configure(progress_color=CARAMEL if m.total_amount > 5
                                 else GAUGE_MID if m.total_amount > 2 else PINK)
        self.cash_label.configure(text=f"자판기 보유금: {m.total_amount_price:,}원")
        self.qty_label.configure(text=str(self.qty))

    def change_qty(self, d):
        # +/- 버튼: 개수를 1~99 사이로 제한 (0개 이하, 100개 이상 방지)
        self.qty = max(1, min(self.qty + d, 99))
        self.update_view()

    def add_money(self, amt):
        # 빠른 금액 버튼: 입력창의 현재 금액에 amt를 더함
        try:
            cur = int(self.money_entry.get() or 0)   # 비어 있으면 0원으로 계산
        except ValueError:
            cur = 0                                   # 숫자가 아닌 글자가 있으면 0원부터 다시 시작
        self.money_entry.delete(0, "end")
        self.money_entry.insert(0, str(cur + amt))

    # ---------- 구매 동작 ----------
    def on_buy(self):
        m = self.machine

        # [입력 검증] Coffee.requtest()가 입력값을 검사해서 저장
        # - 숫자가 아닌 경우          -> "돈과 커피 개수는 숫자로 입력해주세요."
        # - 돈이 음수인 경우          -> "돈은 0원 이상이어야 해요."
        # - 커피 개수가 1 미만인 경우 -> "커피는 1개 이상 선택해주세요."
        # 오류가 나면 메시지를 빨갛게 띄우고 구매를 중단 (재고/금액은 변하지 않음)
        try:
            m.requtest(self.money_entry.get(), self.qty)
        except ValueError as e:
            self.set_msg(str(e), ERR)
            return

        self.log(f"요청: {m.put_price}원 / 커피 {m.req_coffee_nums}개")

        # [커피 뽑기] Coffee.get()이 아래 상황 중 하나를 판단해서 (판매 개수, 메시지)를 돌려줌
        # 1) 돈 충분 + 거스름돈 있음      (700원/2개) -> 2개 판매, 거스름돈 100원
        # 2) 돈 딱 맞음, 거스름돈 없음    (600원/2개) -> 2개 판매, 거스름돈 없음
        # 3) 돈이 반만 있음, 거스름돈 있음 (500원/2개) -> 1개만 판매, 거스름돈 200원
        # 4) 돈이 반만 있음, 거스름돈 없음 (300원/2개) -> 1개만 판매, 거스름돈 없음
        # 5) 돈 불충분                    (200원/2개) -> 판매 0개, 넣은 돈 전액 반환
        # 6) 재고 없음(품절)                          -> 판매 0개, 넣은 돈 전액 반환
        # 7) 자판기 거스름돈 부족 (거슬러줄 돈 > 보유금) -> 판매 취소, 전액 반환
        sold, msg = m.get(m.put_price, m.req_coffee_nums)
        self.log(msg)
        self.log(m.info())   # 거래 후 남은 커피/보유금을 로그에 기록

        # 1개 이상 팔렸으면 갈색(성공), 하나도 못 팔았으면(돈 부족/품절/거스름돈 부족) 빨강
        self.set_msg(msg, OK if sold > 0 else ERR)

        # 거래가 끝났으니 입력창을 비움 (돈이 부족했거나 반환된 경우에도 비움)
        self.money_entry.delete(0, "end")

        # 재고가 줄었으니 선택 개수를 남은 재고 이내로 맞춤
        # 예: 재고 2잔인데 qty가 5였다면 2로 줄임 (재고가 0이어도 최소 1 유지)
        self.qty = max(1, min(self.qty, m.total_amount))
        self.update_view()

        # [자판기 점검] Coffee.check_amount()가 판매를 계속할 수 있는지 확인
        # 커피 재고가 0이면 품절 -> 구매 버튼과 입력창을 잠가서 더 이상 못 쓰게 함
        can_sell, status = m.check_amount()
        if not can_sell:
            self.log(status)
            self.set_msg(f"{status}\n남은 보유금: {m.total_amount_price}원", WARN)
            self.buy_btn.configure(state="disabled", fg_color="#E4DAD3")   # 회색으로 비활성화
            self.money_entry.configure(state="disabled")


if __name__ == "__main__":
    CoffeeApp().mainloop()   # 창을 띄우고 버튼 클릭 같은 이벤트를 기다림