from pymodbus.client import ModbusTcpClient
import time

# pip install pymodbus  라이브러리 설치 필요!!

# ===== 연결/주소 설정 =====
DEVICE_IP = "168.131.153.58"   # 장비 IP(실제 IP입력 해주세요)
DEVICE_PORT = 19139             # Modbus TCP 포트
CTRL_REG = 20                 # 우측 천장 개폐 제어가 매핑된 "워드 주소" 
BIT_OPEN = 14                 # 우측 열기
BIT_CLOSE = 15                # 우측 닫기

def connect():
    client = ModbusTcpClient(DEVICE_IP, port=DEVICE_PORT)
    if not client.connect():
        raise RuntimeError("장비 연결 실패")
    return client

def read_word(client, addr):
    resp = client.read_holding_registers(addr, count=1)
    if resp.isError():
        raise RuntimeError(f"읽기 실패: reg {addr}")
    return resp.registers[0]

def write_word(client, addr, value):
    resp = client.write_register(addr, value)
    if resp.isError():
        raise RuntimeError(f"쓰기 실패: reg {addr}, val {value}")

def set_bit(value, bit, on):
    return (value | (1 << bit)) if on else (value & ~(1 << bit))

def open_right_roof(client):
    """우측 열기: 14=1, 15=0 (서로 배타)"""
    word = read_word(client, CTRL_REG)
    word = set_bit(word, BIT_CLOSE, False)  # 닫기 OFF
    word = set_bit(word, BIT_OPEN, True)    # 열기 ON
    write_word(client, CTRL_REG, word)
    print("🟢 우측 열기 시작")              # 필요 시 구동 유지 시간

def close_right_roof(client):
    """우측 닫기: 15=1, 14=0 (서로 배타)"""
    word = read_word(client, CTRL_REG)
    word = set_bit(word, BIT_OPEN, False)   # 열기 OFF
    word = set_bit(word, BIT_CLOSE, True)   # 닫기 ON
    write_word(client, CTRL_REG, word)
    print("🔴 우측 닫기 시작")

def stop_right_roof(client):
    """정지: 14=0, 15=0"""
    word = read_word(client, CTRL_REG)
    word = set_bit(word, BIT_OPEN, False)
    word = set_bit(word, BIT_CLOSE, False)
    write_word(client, CTRL_REG, word)
    print("⏹ 정지(신호 OFF)")

def read_state(client):
    """현재 워드와 비트 상태 출력"""
    word = read_word(client, CTRL_REG)
    o = 1 if (word >> BIT_OPEN) & 1 else 0
    c = 1 if (word >> BIT_CLOSE) & 1 else 0
    print(f"레지스터[{CTRL_REG:4d}] = 0d{word:<8d}, 0b{word:016b} (열기bit={o}, 닫기bit={c})")
    return word, o, c

if __name__ == "__main__":
    client = connect()
    try:
        read_state(client) # 초기상태
        time.sleep(5)

        open_right_roof(client) # 천장 우 열기
        read_state(client)
        time.sleep(10)

        close_right_roof(client) # 천장 우 닫기
        read_state(client)
        time.sleep(10)

        stop_right_roof(client) # 천장 우 정지
        read_state(client)
        time.sleep(5)
    finally:
        client.close()
