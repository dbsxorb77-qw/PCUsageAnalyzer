# PC Usage Analyzer

Windows PC 사용 패턴을 간단하게 측정하고 요약해 주는 데스크톱 앱입니다.

## 1. 프로젝트 개요
- 목적: 사용자의 앱 사용 시간, 유휴 시간(idle), 상위 사용 앱을 기록해 PC 사용 패턴을 분석
- 대상 환경: **Windows 10/11**
- 주요 기능:
  - 현재 활성 창(foreground window) 추적
  - 앱별 사용 시간 누적
  - 유휴 시간 추정(기본 60초 이상 입력 없음)
  - 당일 요약 대시보드
  - CSV 내보내기
  - 요약 차트 PNG 저장

## 2. 저장소 구조
```text
PCUsageAnalyzer/
├─ src/
│  ├─ main.py
│  └─ pc_usage_analyzer/
│     ├─ app.py
│     ├─ analyzer.py
│     ├─ charts.py
│     ├─ database.py
│     └─ tracker.py
├─ assets/
├─ requirements.txt
├─ build_exe.bat
├─ README.md
└─ project_report.html
```

## 3. 실행 환경
- OS: Windows 10 또는 Windows 11
- Python: 3.10 이상 권장
- 추가 라이브러리:
  - matplotlib
- 기본 내장 모듈 사용:
  - tkinter
  - sqlite3
  - ctypes

## 4. 설치 절차
### 방법 A. Python으로 바로 실행
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src\main.py
```

### 방법 B. exe 빌드
```bash
build_exe.bat
```
빌드가 끝나면 아래 위치에 실행 파일이 생성됩니다.
```text
dist\PCUsageAnalyzer\PCUsageAnalyzer.exe
```

## 5. 실행 방법
1. 앱 실행
2. `Start tracking` 버튼 클릭
3. 평소처럼 PC 사용
4. `Refresh summary`로 당일 요약 확인
5. 필요 시 `Export CSV`, `Save chart` 사용

## 6. 관리자 권한 필요 여부
- **기본적으로 관리자 권한은 필요하지 않습니다.**
- 단, 일부 보안 정책이 강한 환경에서는 foreground 프로세스 이름 조회가 제한될 수 있습니다.

## 7. 데이터 저장 위치
- SQLite DB: `~/.pc_usage_analyzer/usage.db`
- CSV/PNG 내보내기: 실행 폴더 기준 `exports/`

## 8. 한계
- Windows 전용 API 사용
- 브라우저 내부 탭 단위 추적은 제공하지 않음
- 생산성 판단은 앱 이름 기반의 단순 추정이므로 절대 지표가 아님

## 9. GitHub 업로드 가이드
1. 새 GitHub Repository 생성
2. 현재 프로젝트 폴더 업로드
3. `project_report.html`을 루트에 함께 업로드
4. Release 탭에 exe 또는 ZIP 첨부

## 10. ZIP 패키징 예시
제출용 ZIP에는 아래 항목이 들어가면 됩니다.
- `src/` 소스 코드
- `README.md`
- `project_report.html`
- `requirements.txt`
- 빌드 완료 후에는 `dist/PCUsageAnalyzer/` 또는 exe 파일 포함 가능
