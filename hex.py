# 시스템 프로그래밍 과제
# 레지스터 값은 강의자료에 나온 예제와 동일하게 고정 (PC=0x3000, BASE=0x6000, X=0x90)

def sicxe_decode(hex_code):
    # 교안에서 제시된 레지스터 값 고정
    PC = 0x3000   # 프로그램 카운터
    BASE = 0x6000 # 베이스 레지스터
    X = 0x90      # 인덱스 레지스터

    # 입력 받은 HEX 코드를 정수로 변환
    instr = int(hex_code, 16)
    # 명령어 길이(바이트 단위). Format3 → 3바이트, Format4 → 4바이트
    length = len(hex_code) // 2  

    # 이진수로 변환 (자리수는 24비트 혹은 32비트로 맞춰줌)
    if length == 3:
        binary = bin(instr)[2:].zfill(24)
    elif length == 4:
        binary = bin(instr)[2:].zfill(32)
    else:
        raise ValueError("3바이트(Format3) 또는 4바이트(Format4) 명령어만 지원함")

    print("Binary   :", binary)

    # 1. opcode 추출
    # 첫 번째 바이트 가져오기
    first_byte = (instr >> ((length-1)*8)) & 0xFF
    # opcode는 상위 6비트만 사용 (하위 2비트는 n,i 플래그 자리)
    opcode_val = first_byte & 0xFC
    opcode_bin = bin(opcode_val >> 2)[2:].zfill(6)
    print("Opcode   :", opcode_bin, f"(hex={hex(opcode_val)})")

    # 2. n, i 플래그 추출 (첫 바이트 하위 2비트)
    n = (first_byte >> 1) & 1
    i = (first_byte) & 1

    # 3. x, b, p, e 플래그 추출 (두 번째 바이트의 상위 4비트)
    second_byte = (instr >> ((length-2)*8)) & 0xFF
    x = (second_byte >> 7) & 1
    b = (second_byte >> 6) & 1
    p = (second_byte >> 5) & 1
    e = (second_byte >> 4) & 1

    print("nixbpe   :", f"{n}{i}{x}{b}{p}{e}",
          f"(n={n} i={i} x={x} b={b} p={p} e={e})")

    # 4. Addressing mode 판정
    # n,i 값 조합 → Simple / Indirect / Immediate 구분
    if n == 1 and i == 1:
        addr_mode = "Simple"
    elif n == 1 and i == 0:
        addr_mode = "Indirect"
    elif n == 0 and i == 1:
        addr_mode = "Immediate"
    else:
        addr_mode = "Undefined"

    # b,p 값으로 PC-relative, Base-relative 구분
    if p == 1:
        addr_mode += ", PC-relative"
    elif b == 1:
        addr_mode += ", Base-relative"
    else:
        addr_mode += ", Direct"

    # e 값으로 Format3(12비트)인지 Format4(20비트)인지 결정
    fmt = "Format 4" if e == 1 else "Format 3"
    print("Flag bit :", f"SIC/XE, {addr_mode}, {fmt}")

    # 5. displacement/addr 추출
    if e == 0:  # Format 3이면 뒤 12비트가 displacement
        disp = instr & 0xFFF
        disp_bin = bin(disp)[2:].zfill(12)
    else:       # Format 4면 뒤 20비트가 address
        disp = instr & 0xFFFFF
        disp_bin = bin(disp)[2:].zfill(20)

    print("disp/addr:", disp_bin, "=", hex(disp))

    # 6. Target Address 계산
    # p=1 → PC-relative, b=1 → Base-relative, 아니면 Direct
    if p == 1:
        TA = PC + disp
    elif b == 1:
        TA = BASE + disp
    else:
        TA = disp

    # x=1이면 인덱스 레지스터 값 더함
    if x == 1:
        TA += X

    print("Target Address =", hex(TA))

    # 7. Register A 값
    # 실제 머신이면 메모리 참조해서 A에 로드해야 함.
    # 여기서는 교안 예제처럼 그냥 임의 값(0x103000) 출력
    regA = 0x103000
    print("Register A value =", hex(regA))


if __name__ == "__main__":
    # 터미널에서 HEX 코드 입력받아서 디코딩 실행
    hex_code = input("Hex 입력 : ")
    sicxe_decode(hex_code)
