# TCP 소켓 기반 HTTP Server-Client

컴퓨터 네트워크 과제 [선택 1] — TCP 소켓 프로그래밍을 이용한 HTTP 요청/응답 처리 서버-클라이언트 구현

**국민대학교 인공지능학부 20233134 김지원**

## 개요

- TCP 소켓(`socket.AF_INET`, `SOCK_STREAM`) 통신으로 서버-클라이언트 구현
- 클라이언트에서 GET, HEAD, POST, PUT 요청을 서버에 전송
- 서버는 요청에 따라 파일을 읽기/생성/수정/삭제하고 HTTP 형식의 응답 메시지 구성
- Wireshark로 실제 패킷(TCP handshake, HTTP 요청/응답) 캡처 및 분석

## 기술 스택

| 항목 | 내용 |
|---|---|
| 언어 | Python 3 |
| 통신 방식 | TCP Socket |
| 프로토콜 | HTTP/1.0 |
| 테스트 포트 | 127.0.0.1:8080 |
| 개발 환경 | Windows, VS Code |

## 실행 방법

터미널 2개를 열어서 각각 실행합니다.

```bash
# 터미널 1 - 서버 실행
python server.py

# 터미널 2 - 클라이언트 실행
python client.py
```

클라이언트 실행 후 아래 형식으로 요청을 입력합니다.

```
>>> GET /test.txt
>>> PUT /test.txt
>>> POST /test.txt
>>> HEAD /test.txt
>>> DELETE /test.txt
>>> exit      # 종료
```

## 구현된 응답 Case

| Method | 요청 | 응답 |
|---|---|---|
| GET | 파일 없음 | 404 Not Found |
| GET | 파일 있음 | 200 OK |
| PUT | 파일 생성/덮어쓰기 | 100 Continue → 204 No Content |
| POST | 기존 파일 | 100 Continue → 200 OK |
| POST | 신규 파일 | 100 Continue → 201 Created |
| HEAD | 파일 있음 | 200 OK (본문 없음) |
| DELETE | 파일 삭제 | 200 OK |
| 정의되지 않은 메서드 | - | 400 Bad Request |

## 폴더 구조

```
├── client.py          # 클라이언트 소스코드
├── server.py          # 서버 소스코드
├── README.docx/pdf    # 상세 보고서 (코드 설명, 실행 결과, Wireshark 캡처 포함)
└── WIRESHARK/         # Wireshark 캡처 이미지
```

## 상세 문서

코드 라인별 설명, 실행 결과 스크린샷, Wireshark 패킷 분석 내용은 `README.docx` 파일을 참고해주세요.
