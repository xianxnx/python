class Coffee:
    def __init__(self):
        # ---------- 자판기 속성 (제한 사항) ----------
        self.total_amount = 10            # 자판기가 가진 총 커피 개수 (10개)
        self.total_amount_price = 5000    # 자판기가 가진 총 금액 = 거스름돈으로 쓸 돈 (5000원)
        self.coffee_price = 300           # 커피 1개 가격 (300원)

        # ---------- 사용자 입력 ----------
        self.put_price = 0                # 사용자가 넣은 돈
        self.req_coffee_nums = 0          # 사용자가 원하는 커피 개수

        # ---------- 거래 결과 (거래할 때마다 get()이 새로 채움) ----------
        self.remaining_price = 0          # 돌려줄 금액 (거스름돈 또는 전액 반환금)
        self.remaining_coffee_nums = 0    # 못 받은 커피 개수 (요청 개수 - 판매 개수)

    # 사용자로부터 돈과 커피 개수를 입력받는 동작
    # - 인자가 없으면(콘솔 실행) input()으로 직접 입력받음
    # - 인자가 있으면(UI 실행) 그 값을 검증해서 저장만 함
    def requtest(self, put_price=None, req_coffee_nums=None):
        if put_price is None:
            put_price = input("돈을 넣어주세요: ")
        if req_coffee_nums is None:
            req_coffee_nums = input("커피 개수를 입력하세요: ")

        # [상황] 숫자가 아닌 값을 입력한 경우 (예: "abc", 빈 칸)
        try:
            put_price = int(put_price)
            req_coffee_nums = int(req_coffee_nums)
        except (TypeError, ValueError):
            raise ValueError("돈과 커피 개수는 숫자로 입력해주세요.")

        # [상황] 돈이 음수인 경우 (예: -500)
        if put_price < 0:
            raise ValueError("돈은 0원 이상이어야 해요.")
        # [상황] 커피를 0개 이하로 요청한 경우
        if req_coffee_nums < 1:
            raise ValueError("커피는 1개 이상 선택해주세요.")

        # 검증을 통과한 값만 속성에 저장
        self.put_price = put_price
        self.req_coffee_nums = req_coffee_nums

    # 커피를 뽑는 동작 -> (판매 개수, 결과 메시지) 반환
    def get(self, put_price, req_coffee_nums):
        self.put_price = put_price
        self.req_coffee_nums = req_coffee_nums
        # 이전 거래 결과가 남지 않도록 초기화
        self.remaining_price = 0
        self.remaining_coffee_nums = 0

        # (1) [돈 불충분] 커피 1개 값(300원)도 안 되는 경우 (예: 200원, 2개 요청)
        #     -> 판매 없이 넣은 돈 전체가 거스름돈이 됨
        if put_price < self.coffee_price:
            return self._refund_all(
                f"돈이 부족합니다. {put_price}원을 전부 반환합니다.")

        # (2) [품절] 자판기에 커피가 하나도 없는 경우
        #     -> 판매 없이 넣은 돈 전액 반환
        if self.total_amount <= 0:
            return self._refund_all(
                f"커피가 품절입니다. {put_price}원을 전부 반환합니다.")

        # (3) [판매 개수 결정] 아래 세 값 중 가장 작은 값만큼 판매
        #     - req_coffee_nums     : 사용자가 원한 개수
        #     - total_amount        : 자판기 재고 (재고보다 많이는 못 팜)
        #     - put_price // 300    : 낸 돈으로 살 수 있는 최대 개수
        #     예) 700원/2개 -> min(2, 10, 2) = 2개 (돈 충분)
        #         500원/2개 -> min(2, 10, 1) = 1개 (돈을 반만 넣음)
        #         300원/2개 -> min(2, 10, 1) = 1개 (돈을 반만 넣음)
        sell = min(self.req_coffee_nums, self.total_amount,
                   put_price // self.coffee_price)

        # 거스름돈 = 낸 돈 - 판매한 커피 값
        #     예) 700원/2개 -> 100원 (거스름돈 있음)
        #         600원/2개 ->   0원 (거스름돈 없음)
        #         500원/2개 -> 200원 (1개만 팔았으니 200원 반환)
        #         300원/2개 ->   0원 (1개만 팔고 거스름돈 없음)
        change = put_price - sell * self.coffee_price

        # (4) [자판기 거스름돈 부족] 거슬러줄 돈이 자판기 보유금보다 많은 경우
        #     -> 판매를 취소하고 넣은 돈 전액 반환 (재고와 보유금은 변하지 않음)
        if change > self.total_amount_price:
            return self._refund_all(
                f"자판기 거스름돈이 부족합니다. {put_price}원을 전부 반환합니다.")

        # (5) [판매 확정] 위 조건을 모두 통과한 정상 판매
        self.total_amount -= sell            # 자판기 커피 개수에서 줄임
        self.total_amount_price -= change    # 자판기 보유금에서 거스름돈만큼 줄임
        self.remaining_price = change        # 돌려줄 거스름돈 기록
        self.remaining_coffee_nums = self.req_coffee_nums - sell   # 못 받은 개수 기록

        # 결과 메시지 만들기
        msg = f"커피 {sell}개가 나왔습니다."
        # [상황] 돈이 모자라서 요청보다 적게 판 경우 (예: 500원/2개 -> 1개 못 드림)
        if self.remaining_coffee_nums > 0:
            msg += f" (요청 {self.req_coffee_nums}개 중 {self.remaining_coffee_nums}개는 못 드렸어요)"
        # 거스름돈이 있으면 금액 표시, 없으면 "거스름돈 없음"
        msg += f" 거스름돈 {change}원" if change else " 거스름돈 없음"
        return sell, msg

    # 판매 실패 시 공통 처리: 넣은 돈 전액과 요청 개수를 그대로 돌려줌
    # (재고와 자판기 보유금은 건드리지 않고 판매 개수 0을 반환)
    def _refund_all(self, msg):
        self.remaining_price = self.put_price
        self.remaining_coffee_nums = self.req_coffee_nums
        return 0, msg

    # 자판기에 남은 돈과 커피 개수 출력
    # - 콘솔에는 print로 출력하고, UI 로그창에 쓸 수 있게 문자열도 반환
    def info(self):
        text = (f"남은 커피: {self.total_amount}개 / "
                f"자판기 보유금: {self.total_amount_price}원")
        print(text)
        return text

    # 현재 자판기에 남은 돈과 커피 개수 점검 -> (판매 가능 여부, 상태 메시지)
    def check_amount(self):
        # [상황] 커피가 모두 팔린 경우 -> 판매 불가 (UI에서 구매 버튼을 잠금)
        if self.total_amount <= 0:
            return False, "커피가 모두 소진되었습니다. 판매를 종료합니다."
        # [상황] 거스름돈이 바닥난 경우 -> 판매는 가능하지만 정확한 금액만 받을 수 있음
        if self.total_amount_price <= 0:
            return True, "거스름돈이 없어요. 정확한 금액만 넣어주세요."
        # [상황] 정상 -> 계속 판매 가능
        return True, "판매 가능"