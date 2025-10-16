from pymodbus.client import ModbusTcpClient
import time

# pip install pymodbus  라이브러리 설치 필요!!

# ===== 연결/주소 설정 =====
DEVICE_IP = "168.131.153.58"   # 장비 IP(실제 IP입력 해주세요)
DEVICE_PORT = 19139             # Modbus TCP 포트

# ===== 센서 주소 설정 =====
# 6개 센서의 레지스터 주소 (실제 주소로 변경 필요)
SENSOR_ADDRESSES = {
    "센서1": 72,    # 온도 센서
    "센서2": 73,    # 습도 센서  
    "센서3": 74,    # 압력 센서
    "센서4": 76,    # 유량 센서
    "센서5": 62,    # 레벨 센서
    "센서6": 105,    # 진동 센서
}

# 센서 단위 설정
SENSOR_UNITS = {
    "센서1": "°C",     # 온도
    "센서2": "%RH",    # 습도
    "센서3": "kPa",    # 압력
    "센서4": "L/min",  # 유량
    "센서5": "mm",     # 레벨
    "센서6": "Hz",     # 진동
}

def connect():
    """Modbus TCP 클라이언트 연결"""
    client = ModbusTcpClient(DEVICE_IP, port=DEVICE_PORT)
    if not client.connect():
        raise RuntimeError("장비 연결 실패")
    return client

def read_sensor_value(client, sensor_name):
    """개별 센서값 읽기"""
    if sensor_name not in SENSOR_ADDRESSES:
        raise ValueError(f"알 수 없는 센서: {sensor_name}")
    
    addr = SENSOR_ADDRESSES[sensor_name]
    resp = client.read_holding_registers(addr, count=1)
    
    if resp.isError():
        raise RuntimeError(f"센서 읽기 실패: {sensor_name} (주소: {addr})")
    
    return resp.registers[0]

def read_all_sensors(client):
    """모든 센서값 읽기"""
    sensor_data = {}
    
    for sensor_name in SENSOR_ADDRESSES.keys():
        try:
            value = read_sensor_value(client, sensor_name)
            unit = SENSOR_UNITS[sensor_name]
            sensor_data[sensor_name] = {
                'value': value,
                'unit': unit,
                'raw': value
            }
        except Exception as e:
            sensor_data[sensor_name] = {
                'value': "ERROR",
                'unit': SENSOR_UNITS[sensor_name],
                'raw': None,
                'error': str(e)
            }
    
    return sensor_data

def display_sensor_data(sensor_data):
    """센서 데이터 출력"""
    print("\n" + "="*60)
    print("📊 센서값 읽기 결과")
    print("="*60)
    
    for sensor_name, data in sensor_data.items():
        if 'error' in data:
            print(f"❌ {sensor_name:8s}: ERROR - {data['error']}")
        else:
            print(f"✅ {sensor_name:8s}: {data['value']:8d} {data['unit']:6s} (Raw: {data['raw']:5d})")
    
    print("="*60)

def continuous_monitoring(client, interval=5):
    """연속 모니터링"""
    print(f"🔄 센서 모니터링 시작 (간격: {interval}초)")
    print("Ctrl+C로 중지")
    
    try:
        while True:
            sensor_data = read_all_sensors(client)
            display_sensor_data(sensor_data)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n⏹ 모니터링 중지됨")

def single_read(client):
    """한 번만 읽기"""
    sensor_data = read_all_sensors(client)
    display_sensor_data(sensor_data)
    return sensor_data

if __name__ == "__main__":
    client = connect()
    try:
        print("🔌 센서값 읽기 프로그램")
        print("1. 한 번만 읽기")
        print("2. 연속 모니터링")
        
        choice = input("선택하세요 (1 또는 2): ").strip()
        
        if choice == "1":
            single_read(client)
        elif choice == "2":
            interval = int(input("모니터링 간격(초): ") or "5")
            continuous_monitoring(client, interval)
        else:
            print("잘못된 선택입니다. 한 번만 읽기를 실행합니다.")
            single_read(client)
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
    finally:
        client.close()
        print("🔌 연결 종료")
