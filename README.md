# 08-pjt · 작은 서재

도서·카테고리·독서 기록(게시글)·메모(댓글)를 다루는 Django REST Framework API 서버와,
그 API만 써서 동작하는 한 페이지짜리 화면.

![책장](docs/screenshots/UI_01_bookcase.png)

## 실행

```bash
python -m venv venv
source venv/bin/activate          # Windows: source venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata categories books threads comments
python manage.py runserver
```

- 화면: http://127.0.0.1:8000/
- API(브라우저로 열면 DRF 화면): http://127.0.0.1:8000/api/v1/books/
- 테스트: `pytest`

명세 환경은 Python 3.11, Django 5.2. 실제 개발과 테스트는 Python 3.14에서 했고, `requirements.txt`의 패키지는 모두 Python 3.11 이상을 지원함(Requires-Python 확인). 3.11 자체로 돌려 보지는 않았음.

## 모델 (N:1 관계)

```
Category 1 ── N Book 1 ── N Thread 1 ── N Comment
```

| 모델 | 필드 |
|---|---|
| Category | name |
| Book | category(FK), title, description, isbn, cover, publisher, pub_date, author, customer_review_rank |
| Thread | book(FK), title, content, reading_date, created_at, updated_at |
| Comment | thread(FK), content, created_at, updated_at |

N:M 관계는 목표(1.1)에는 있지만 이번 요구사항에 해당하는 모델이 없어서 만들지 않았음.

fixture는 FK가 가리키는 쪽부터 넣어야 해서 `categories → books → threads → comments` 순서로 로드함.

## API

| 요구사항 | Method | URL | 설명 |
|---|---|---|---|
| F807 | GET | `/api/v1/categories/` | 카테고리 목록 (id, name) |
| F808 | GET | `/api/v1/books/` | 도서 목록 (id, title, author, isbn, cover). `?category=<id>` 필터는 추가 기능 |
| F809 | GET | `/api/v1/books/<book_pk>/` | 도서 상세 + 카테고리 + 게시글 목록 + 게시글 수 |
| F810 | GET | `/api/v1/threads/` | 게시글 목록 (id, title, book.title) |
| F811 | GET, PUT, DELETE | `/api/v1/threads/<thread_pk>/` | 게시글 조회(댓글 목록, 댓글 수 포함), 수정, 삭제 |
| F812 | POST | `/api/v1/books/<book_pk>/threads/` | 해당 도서에 게시글 작성 |
| F813 | POST | `/api/v1/threads/<thread_pk>/comments/` | 해당 게시글에 댓글 작성 |
| F814 | GET, PUT, DELETE | `/api/v1/comments/<comment_pk>/` | 댓글 조회(게시글 제목 포함), 수정, 삭제 |
| F815 | GET | `/api/v1/books/search/?q=<검색어>` | 제목·작가 검색. 검색어가 없으면 `{"message": "검색어를 입력해주세요."}` |

- NF802 RESTful: URL에는 자원(명사)만 두고 동작은 Method로 나눔. 게시글·댓글이 어디에 속하는지는 본문이 아니라 URL(`books/<pk>/threads/`)로 표현함.
- NF803 Method 제한: `@api_view([...])`에 적은 Method만 받음. 나머지는 DRF가 405로 응답.
- 잘못된 입력은 `is_valid(raise_exception=True)`로 400과 필드별 에러, 없는 자원은 `get_object_or_404`로 404.
- 삭제 응답은 명세 예시대로 204에 메시지를 담았음. 204는 원래 본문이 없는 응답이라 클라이언트에 따라 메시지가 안 보일 수 있음.

## 실행 결과

캡처는 전부 `docs/screenshots/`에 있음. 수정·삭제는 fixture 데이터를 건드리지 않으려고 새로 만든 게시글(10번)과 댓글(19번)로 실행했음.

| 요구사항 | 캡처 |
|---|---|
| F807 category_list | [GET](docs/screenshots/F807_category_list.png) |
| F808 book_list | [GET](docs/screenshots/F808_book_list.png) |
| F809 book_detail | [GET](docs/screenshots/F809_book_detail.png) |
| F810 thread_list | [GET](docs/screenshots/F810_thread_list.png) |
| F811 thread_detail | [GET](docs/screenshots/F811_thread_detail_GET.png), [PUT 200](docs/screenshots/F811_thread_detail_PUT_200.png), [PUT 400](docs/screenshots/F811_thread_detail_PUT_400.png), [DELETE 204](docs/screenshots/F811_thread_detail_DELETE_204.png) |
| F812 create_thread | [GET 405 + 입력 폼](docs/screenshots/F812_create_thread_form_405.png), [POST 201](docs/screenshots/F812_create_thread_POST_201.png) |
| F813 create_comment | [GET 405 + 입력 폼](docs/screenshots/F813_create_comment_form_405.png), [POST 201](docs/screenshots/F813_create_comment_POST_201.png) |
| F814 comment_detail | [GET](docs/screenshots/F814_comment_detail_GET.png), [PUT 200](docs/screenshots/F814_comment_detail_PUT_200.png), [DELETE 204](docs/screenshots/F814_comment_detail_DELETE_204.png) |
| F815 도서 검색 | ['데미안'](docs/screenshots/F815_search_demian.png), ['한강'](docs/screenshots/F815_search_hangang.png), [검색어 없음](docs/screenshots/F815_search_empty.png) |
| 없는 자원 | [404](docs/screenshots/NF802_not_found_404.png) |

## 화면

`/`에서 열리는 화면은 위 API만 `fetch`로 부름(서버 렌더링 없음). 초록 벽지에 호두나무 책장이 놓인 서재를 모티프로 잡았음.

- 책장(홈): 카테고리마다 책장 한 칸, 놋쇠 명패. 책 70권이 세로쓰기 책등으로 꽂혀 있고, 마우스를 올리면 책이 빠져나오며 표지 카드가 뜸.
- 검색: 결과를 목록으로 따로 띄우지 않고 책장에서 맞는 책에 빨간 책갈피를 꽂음. 검색어는 주소(`#/?q=한강`)에 남아서 새로고침, 공유, 뒤로 가기에도 유지됨.
- 도서 상세: 펼친 책 모양. 왼쪽 페이지에 표지와 목록 카드, 오른쪽에 소개. 아래에 이 책의 기록과 기록 남기기 폼.
- 모든 기록: 대출 장부 모양 표.
- 기록 상세: 괘선 인덱스 카드 위 감상문과 독서일 도장. 기록 고치기·지우기, 메모 남기기·고치기·지우기.
- 모바일: 책등을 탭하면 바로 상세로 감. 표지 미리보기는 마우스가 있는 넓은 화면에서만.

| | |
|---|---|
| ![검색](docs/screenshots/UI_02_search_bookmark.png) | ![펼친 책](docs/screenshots/UI_03_book_spread.png) |
| ![대출 장부](docs/screenshots/UI_04_ledger.png) | ![기록 카드](docs/screenshots/UI_05_record_stamp.png) |
| ![모바일 Safari 엔진](docs/screenshots/UI_07_mobile_safari_search.png) | ![모바일 기록 카드](docs/screenshots/UI_08_mobile_safari_record.png) |

모바일 캡처는 Playwright WebKit(Safari 엔진)에 iPhone 13 설정을 줘서 찍은 것. 실제 iPhone 기기 확인은 아님.

## 테스트

`books/tests/test_views.py`, pytest-django 11개. 모든 API의 응답 필드, 상태 코드(200/201/204/400/404/405), 게시글 삭제 시 댓글 CASCADE, 검색을 확인함.

## Git 운영 규칙 (NF801)

처음에 정한 규칙.

- `master`는 제출 기준 브랜치라서 직접 커밋하지 않음. 작업이 다 끝나면 `pjt08`을 `master`로 `--no-ff` 병합함.
- 이번 프로젝트 통합 브랜치 `pjt08`을 `master`에서 따고, 기능마다 브랜치를 따서 작업한 뒤 `--no-ff`로 `pjt08`에 합침. 기능 단위가 커밋 그래프에 그대로 남게 하려고 fast-forward를 막았음.
- 브랜치 이름은 `feature/pjt08-<기능>`, 문서는 `docs/pjt08-<내용>`.
- 커밋 제목은 `type(scope): 요약` 영어 한 줄. type은 feat(기능), test(테스트), docs(문서), chore(설정·뼈대) 중 하나.
- 커밋 시점은 실행해서 확인된 한 덩어리가 끝났을 때. 테스트가 깨진 상태로는 커밋하지 않음.

브랜치 용도.

| 브랜치 | 용도 |
|---|---|
| `pjt08` | 이번 프로젝트 통합 브랜치. 기능 브랜치를 모으는 곳 |
| `feature/pjt08-models` | 프로젝트·앱 생성, 모델 4개, 마이그레이션, fixture |
| `feature/pjt08-api` | Serializer, view 9개, URL, pytest |
| `feature/pjt08-frontend` | API를 쓰는 화면(서재 테마) |
| `docs/pjt08-readme` | README, 실행 결과 캡처 |
| `feature/pjt08-polish` | 명세 그림과 응답 맞추기(생성 응답, 검색 메시지), `.gitignore`, 글꼴·대체 표지 |
| `docs/pjt08-readme-update` | 캡처 다시 찍기, README 갱신 |
| `docs/pjt08-retrospective` | 느낀 점 |
| `chore/pjt08-clean-comments` | 자동 생성 주석과 코드를 되풀이하는 주석 정리 |

커밋 그래프는 아래 [커밋 기록](#커밋-기록)에 있음. GitLab 화면 캡처는 push한 뒤 GitLab의 Repository > Graph 화면을 찍어서 이 아래에 붙일 것.

돌아보기: 규칙은 지켰음. 혼자 작업이라 브랜치 충돌은 없었고 기능 브랜치를 순서대로 하나씩 합쳤음. 페어로 하면 `feature/pjt08-api`와 `feature/pjt08-frontend`를 동시에 진행할 수 있는데, 둘 다 `mypjt/urls.py`를 고치기 때문에 이 파일에서 충돌이 날 수 있음.

## 학습 내용

- N:1 관계: `ForeignKey`를 둔 쪽에서 `thread.book`, 반대쪽에서 `book.thread_set`으로 조회. Serializer에서 `source='thread_set'`으로 역참조 목록을, `source='thread_set.count'`로 개수를 바로 꺼낼 수 있음.
- 중첩 Serializer와 `read_only`: 응답에는 `book: {title}`처럼 중첩해서 보여주되, 입력은 `read_only=True`로 막고 `serializer.save(book=book)`처럼 URL에서 찾은 객체를 넣음. 사용자가 본문으로 다른 책 id를 보내 소속을 바꾸지 못하게 됨.
- 같은 모델이라도 목록과 상세에 다른 Serializer를 쓰면 응답 크기와 쿼리 수를 요구사항에 맞게 조절할 수 있음.
- `@api_view`의 Method 목록이 곧 허용 Method. 나머지는 405가 자동으로 나가고, 브라우저로 열면 DRF가 입력 폼을 그려줌.
- 상태 코드: 생성 201, 삭제 204, 검증 실패 400, 없음 404, 허용 안 된 Method 405. 204는 원칙상 본문이 없어서 명세 예시처럼 메시지를 넣어도 받는 쪽에 따라 버려짐.
- `Q(...) | Q(...)`로 OR 조건 검색.
- pytest-django: `django_db` 마크, `autouse` fixture로 매 테스트 fixture 로드, DRF `APIClient`로 실제 URL에 요청.
- 프론트: fetch로 DRF의 400 응답(`{필드: [메시지]}`)을 받아 입력칸마다 에러를 붙이는 방식, 사용자 입력을 HTML에 넣기 전 escape(XSS 방지), `history.pushState`로 화면을 다시 그리지 않고 주소만 바꾸기.

## 느낀 점

모델을 만들 때는 필드만 맞추면 될 줄 알았는데, 실제로 시간이 가장 많이 든 건 응답에 무엇을 얼마나 담을지 Serializer로 나누는 일이었다. 같은 게시글이라도 전체 목록, 도서 상세 안, 단독 상세에서 보여줘야 하는 모양이 다 달라서 Serializer를 여러 개 두게 됐다. 처음엔 중복처럼 보였는데, 요구사항 표의 한 줄 한 줄을 코드로 옮기는 가장 솔직한 방법이 이거라는 걸 알게 됐다.

게시글을 만들 때 도서를 본문이 아니라 URL로 받는 것도 처음엔 형식 맞추기라고 생각했다. 그런데 `read_only`를 빼 보니 사용자가 본문에 아무 책 id나 넣어서 다른 책에 글을 달 수 있었다. RESTful하게 URL을 설계하는 게 보기 좋은 주소의 문제가 아니라 데이터를 지키는 문제와도 이어진다는 게 이번에 가장 크게 남았다.

명세 예시대로 삭제할 때 204와 메시지를 같이 보냈더니, 브라우저 fetch에서는 그 메시지가 사라졌다. 204는 원래 본문이 없는 응답이기 때문이었다. 명세를 그대로 따를지 HTTP 규약을 따를지 정답이 하나로 떨어지지 않는 상황이었고, 결국 명세를 따르되 README에 이유를 남기는 쪽을 골랐다. 상태 코드 하나에도 약속이 담겨 있다는 걸 체감했다.

## 커밋 기록

README 작성 시점의 `git log --graph`. 이 뒤에 README 갱신 병합과 `pjt08` → `master` 병합이 이어짐.

```
* ca65c45 docs(pjt08): refresh screenshots and README after spec check
*   77cf0ff Merge branch 'feature/pjt08-polish' into pjt08
|\  
| * 45fd798 feat(frontend): switch fonts, add cloth placeholder covers, drop light mode
| * 1ccf654 fix(books): match spec figures for create_thread response and empty search message
| * b0c3c0b chore(pjt08): add .gitignore so 08-pjt can be pushed on its own
|/  
*   94251b5 Merge branch 'docs/pjt08-readme' into pjt08
|\  
| * 7b2abda docs(pjt08): write README with API, results, git rules and retrospective
| * d4c2ad3 docs(pjt08): add API and UI screenshots for each requirement
|/  
*   f1c2528 Merge branch 'feature/pjt08-frontend' into pjt08
|\  
| * 9ae11b1 feat(frontend): add bookcase-themed single page on top of the API
|/  
*   e849e28 Merge branch 'feature/pjt08-api' into pjt08
|\  
| * a51929a test(books): cover every API with pytest-django
| * 7f8455e feat(books): add REST API for categories, books, threads, comments and search
|/  
*   9289f4b Merge branch 'feature/pjt08-models' into pjt08
|\  
| * fc48b56 feat(books): add Category, Book, Thread, Comment models with fixtures
| * d6ec8b3 chore(pjt08): create mypjt project and books app
|/  
* 0090230 chore: init 08-pjt
```
