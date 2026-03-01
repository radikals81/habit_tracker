## Habit Tracker (Django)

- **기술 스택**: Python, Django 5.2, SQLite, Bootstrap 5
- **기능**:
  - 사용자 회원가입/로그인/로그아웃
  - 나의 습관 등록/수정/삭제 및 활성/비활성 관리
  - 오늘 체크인 페이지에서 일일 완료 처리
  - 기본 통계(스트릭, 성공률)를 보여주는 대시보드
  - 친구 추가/요청 수락 및 친구 활동 피드

### 로컬 실행 방법 (Windows)

1. 저장소 클론 또는 프로젝트 폴더 열기
2. 가상환경 생성 및 활성화

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. 의존성 설치

```bash
pip install -r requirements.txt
```

4. 마이그레이션 및 서버 실행

```bash
python manage.py migrate
python manage.py runserver
```

브라우저에서 `http://127.0.0.1:8000/` 에 접속합니다.

### GitHub 릴리즈

- `main` 브랜치에 MVP가 준비되면 `v0.1.0` 태그를 생성하고 GitHub Releases에 주요 변경 사항을 정리해 올리면 됩니다.
- 예시:
  - 기능: 인증, 습관 관리, 체크인, 친구/피드, 기본 UI
  - 기술: Django 5.2, Bootstrap 5

