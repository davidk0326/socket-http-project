import socket      # TCP 통신을 위한 소켓 모듈
import datetime    # 응답 메시지에 날짜 헤더를 넣기 위해 사용
import os          # 파일 읽기/쓰기/삭제 등을 위한 OS 모듈

HOST = '127.0.0.1'  # 서버 주소 (localhost)
PORT = 8080         # 서버 포트 번호

# TCP 소켓 생성 및 바인딩, 연결 대기 시작
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # 포트 재사용 허용 (재실행시 Address already in use 방지)
server_socket.bind((HOST, PORT))
server_socket.listen()
print(f"서버가 {HOST}:{PORT}에서 실행 중입니다...")

# 클라이언트 요청을 무한 루프로 계속 수신
while True:
    client_socket, addr = server_socket.accept()  # 클라이언트 접속 대기
    with client_socket:
        try:
            message = client_socket.recv(1024).decode()  # 요청 수신 및 디코딩
            headers = message.split()                   # 요청 헤더 파싱
            print(f"[요청] {headers}")

            method = headers[0]                          # HTTP 메서드 추출
            path = headers[1][1:] if len(headers) > 1 else "unknown.txt"  # 요청 파일 경로
            response = ""                                # 응답 메시지 초기화
            now = datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S KST")  # 현재 시간

            # OPTIONS 요청: 지원하는 메서드 목록 응답
            if method == "OPTIONS":
                response = (
                    "HTTP/1.0 200 OK\r\n"
                    "Allow: GET, POST, PUT, DELETE, OPTIONS, HEAD\r\n"
                    "Content-Length: 0\r\n"
                    f"Date: {now}\r\n\r\n"
                )

            # GET 요청: 파일 읽어서 본문과 함께 응답
            elif method == "GET":
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    content_bytes = content.encode('utf-8')  # Content-Length는 바이트 기준이어야 함 (한글 대응)
                    response_headers = (
                        "HTTP/1.0 200 OK\r\n"
                        "Content-Type: text/plain; charset=utf-8\r\n"
                        f"Content-Length: {len(content_bytes)}\r\n"
                        f"Date: {now}\r\n\r\n"
                    )
                    # 헤더 전송 후 본문(바이트) 전송 → 인코딩 이슈 없이 정확히 전송
                    client_socket.send(response_headers.encode())
                    client_socket.send(content_bytes + b"\r\n")
                    continue  # 아래 공통 send 구문을 건너뜀 (이미 위에서 전송 완료)
                except FileNotFoundError:
                    response = (
                        "HTTP/1.0 404 Not Found\r\n"
                        "Content-Type: text/plain; charset=utf-8\r\n"
                        f"Date: {now}\r\n\r\n"
                        "File not found.\r\n"
                    )

            # POST 요청: 파일이 있으면 append, 없으면 새로 생성
            elif method == "POST":
                if "Expect: 100-continue" in message:
                    # 클라이언트가 Expect 헤더를 보냈다면, 본문 처리 전에 1xx 응답으로 먼저 알림
                    client_socket.send("HTTP/1.0 100 Continue\r\n\r\n".encode())

                body = message.split("\r\n\r\n")[1] if "\r\n\r\n" in message else ""
                body_bytes = body.encode('utf-8')
                if os.path.exists(path):
                    with open(path, 'a', encoding='utf-8') as f:
                        f.write(body + '\n')
                    status = "200 OK"
                else:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(body + '\n')
                    status = "201 Created"

                response = (
                    f"HTTP/1.0 {status}\r\n"
                    "Content-Type: text/plain; charset=utf-8\r\n"
                    f"Content-Length: {len(body_bytes)}\r\n"
                    f"Date: {now}\r\n\r\n"
                    f"{body}\r\n"
                )

            # PUT 요청: 파일을 덮어써서 저장
            elif method == "PUT":
                if "Expect: 100-continue" in message:
                    # PUT도 동일하게 본문을 받기 전에 1xx(100 Continue)로 먼저 응답
                    client_socket.send("HTTP/1.0 100 Continue\r\n\r\n".encode())

                body = message.split("\r\n\r\n")[1] if "\r\n\r\n" in message else ""
                body_bytes = body.encode('utf-8')
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(body + '\n')
                response = (
                    "HTTP/1.0 204 No Content\r\n"
                    f"Content-Location: /{path}\r\n"
                    f"Content-Length: {len(body_bytes)}\r\n"
                    f"Date: {now}\r\n\r\n"
                )

            # DELETE 요청: 파일 삭제
            elif method == "DELETE":
                try:
                    os.remove(path)
                    response = (
                        "HTTP/1.0 200 OK\r\n"
                        "Content-Type: text/plain; charset=utf-8\r\n"
                        f"Date: {now}\r\n\r\n"
                        "File deleted.\r\n"
                    )
                except FileNotFoundError:
                    response = (
                        "HTTP/1.0 404 Not Found\r\n"
                        f"Date: {now}\r\n\r\n"
                        "File not found.\r\n"
                    )

            # HEAD 요청: 파일의 크기 정보만 응답 (본문 없음)
            elif method == "HEAD":
                try:
                    size = os.path.getsize(path)  # 이미 바이트 단위이므로 그대로 사용
                    response = (
                        "HTTP/1.0 200 OK\r\n"
                        "Content-Type: text/plain; charset=utf-8\r\n"
                        f"Content-Length: {size}\r\n"
                        f"Date: {now}\r\n\r\n"
                    )
                except FileNotFoundError:
                    response = (
                        "HTTP/1.0 404 Not Found\r\n"
                        f"Date: {now}\r\n\r\n"
                    )

            # 지원하지 않는 HTTP 메서드
            else:
                response = (
                    "HTTP/1.0 400 Bad Request\r\n"
                    f"Date: {now}\r\n\r\n"
                    "Invalid HTTP method.\r\n"
                )

        except Exception as e:
            print(f"에러: {e}")
            response = (
                "HTTP/1.0 500 Internal Server Error\r\n\r\n"
            )

        # 응답 메시지가 비어 있는 경우 대비 처리
        if not response:
            response = (
                "HTTP/1.0 500 Internal Server Error\r\n"
                f"Date: {now}\r\n\r\n"
                "Empty response.\r\n"
            )

        client_socket.send(response.encode())  # 응답 전송
