# ChurchBook — 교회 재정 관리 프로그램

교회의 수입·지출을 체계적으로 기록하고 주간·월간·연간 재정 보고서를 자동으로 생성하는 Windows용 데스크탑 애플리케이션이다. 로컬에서 단독 실행되며 외부 서버나 인터넷 연결이 필요 없다.

## 주요 기능

- 수입·지출 데이터 입력·수정·삭제
- 교인 등록과 개인별 헌금 이력 관리
- 기간별(일·주·월·연) 조회와 잔액 실시간 계산
- 개인별·주간·월간·연간 PDF 보고서 자동 생성
- 단독 실행 EXE 배포 지원 (PyInstaller)

## 재정 항목

수입 항목 여섯 가지(십일조, 주일헌금, 감사헌금, 건축헌금, 선교헌금, 기타수입)와 지출 항목 네 가지(사례비, 은행이자, 행정비, 기타)로 구분한다.

## 기술 스택

| 구분 | 사용 기술 |
|------|-----------|
| 언어 | Python 3.11+ |
| GUI | Tkinter |
| PDF | ReportLab |
| 데이터 저장 | JSON 파일 (`data/` 폴더) |
| 패키징 | PyInstaller |

## 폴더 구조

```
재정관리/
├── main.py                  애플리케이션 진입점
├── data_manager.py          JSON 입출력 및 CRUD
├── pdf_report.py            PDF 보고서 생성 로직
├── import_data.py           엑셀 데이터 가져오기
├── frames/                  화면 모듈 (대시보드, 수입, 지출, 교인, 보고서, 설정)
├── data/                    JSON 데이터 저장소
├── reports/                 생성된 PDF 보고서 저장소
├── dist/                    PyInstaller 배포본 (ChurchBook.exe)
├── ChurchBook.spec          PyInstaller 스펙
├── build.bat                빌드 스크립트
├── requirements.txt         의존성 목록
└── 기획서.md                프로젝트 기획 문서
```

## 실행 방법

### 소스에서 실행

```bash
pip install -r requirements.txt
python main.py
```

### 배포본 실행

`dist/ChurchBook.exe` 파일을 더블 클릭하면 바로 실행된다.

### EXE 재빌드

```bash
build.bat
```

## 데이터 모델 개요

`data/members.json`, `data/income.json`, `data/expense.json`, `data/settings.json` 네 파일로 구성한다. 상세 스키마는 `기획서.md`의 8절을 참고한다.

## 버전

v1.0 (2026-02-28)

## 비고

본 저장소에는 실제 재정 자료(`재정자료-*.xlsx`)와 생성된 PDF 보고서가 포함될 수 있다. 외부 공유 시 개인 식별 정보와 재정 내역의 공개 범위를 먼저 확인한다.
