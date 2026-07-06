import socket  # 소켓 라이브러리 import

HOST = '127.0.0.1'  # 서버 IP (localhost)
PORT = 8080         # 서버 포트 번호

print("요청 형식: METHOD /파일명 (예: GET /test.txt)")
print("종료하려면 'exit' 입력\n")

# 프로그램을 매번 재실행하지 않도록 반복문으로 여러 요청을 계속 보낼 수 있게 함
while True:
    method_input = input(">>> ").strip()

    if method_input.lower() == "exit":
        print("클라이언트를 종료합니다.")
        break

    if not method_input:
        continue  # 빈 입력이면 다시 물어봄

    body_input = ""

    # POST 또는 PUT 요청인 경우, 본문 데이터도 함께 입력 받음
    if method_input.startswith("POST") or method_input.startswith("PUT"):
        print("본문 입력 >>")
        body_input = input()
        # Expect: 100-continue 헤더 추가 → 서버가 먼저 1xx(100 Continue)로 응답하도록 요청
        request = f"{method_input} HTTP/1.0\r\nHost: {HOST}\r\nExpect: 100-continue\r\n\r\n{body_input}"
    else:
        request = f"{method_input} HTTP/1.0\r\nHost: {HOST}\r\n\r\n"

    # 요청마다 새로운 TCP 연결을 생성 (HTTP/1.0 방식: 요청-응답 후 연결 종료)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            print("🟢 서버에 연결 중...")
            s.connect((HOST, PORT))             # 서버에 연결
            print("📤 요청 전송 중...")
            s.sendall(request.encode())         # 요청 메시지 전송
            print("📥 응답 대기 중...")
            # 서버가 100 Continue + 최종 응답처럼 여러 번에 나눠 보낼 수 있으므로
            # 연결이 끊길 때까지(recv가 빈 값을 반환할 때까지) 반복해서 모두 수신
            response_bytes = b""
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                response_bytes += chunk
            response = response_bytes.decode(errors="replace")
            print("\n✅ 응답 도착:")
            print(response)                     # 응답 출력
    except ConnectionRefusedError:
        print("❌ 서버에 연결할 수 없습니다. server.py가 실행 중인지 확인하세요.\n")

    print("-" * 40)  # 요청 구분선
