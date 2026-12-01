import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from books.models import Thread, Comment

pytestmark = pytest.mark.django_db
FIXTURES = ['categories', 'books', 'threads', 'comments']


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture(autouse=True)
def load_fixtures():
    call_command('loaddata', *FIXTURES, verbosity=0)


def test_category_list(client):
    res = client.get('/api/v1/categories/')
    assert res.status_code == 200
    assert set(res.data[0]) == {'id', 'name'}


def test_book_list_fields_and_category_filter(client):
    res = client.get('/api/v1/books/')
    assert res.status_code == 200
    assert len(res.data) == 70
    assert set(res.data[0]) == {'id', 'title', 'author', 'isbn', 'cover'}
    assert 0 < len(client.get('/api/v1/books/?category=1').data) < 70


def test_book_detail(client):
    res = client.get('/api/v1/books/1/')
    assert res.data['category'] == {'id': 1, 'name': '소설/시/희곡'}
    assert res.data['num_of_threads'] == len(res.data['threads']) == 3
    assert set(res.data['threads'][0]) == {'id', 'title', 'content', 'reading_date'}
    assert client.get('/api/v1/books/9999/').status_code == 404


def test_thread_list(client):
    res = client.get('/api/v1/threads/')
    assert res.data[0]['book'] == {'title': '소년이 온다'}


def test_thread_detail_get_put_delete(client):
    res = client.get('/api/v1/threads/1/')
    assert res.data['num_of_comments'] == len(res.data['comments'])
    assert res.data['comments'][0]['thread'] == {'title': res.data['title']}

    data = {'title': '수정', 'content': '내용', 'reading_date': '2025-01-12'}
    res = client.put('/api/v1/threads/1/', data)
    assert res.status_code == 200 and res.data['title'] == '수정'
    assert client.put('/api/v1/threads/1/', {'title': '제목만'}).status_code == 400

    assert client.delete('/api/v1/threads/1/').status_code == 204
    assert not Thread.objects.filter(pk=1).exists()
    assert not Comment.objects.filter(thread_id=1).exists()  # CASCADE


def test_create_thread(client):
    data = {'title': '새 감상', 'content': '좋았다', 'reading_date': '2025-02-22'}
    res = client.post('/api/v1/books/2/threads/', data)
    assert res.status_code == 201
    assert res.data['book'] == {'title': '작별하지 않는다'}
    # 그림 8과 같은 필드만 응답한다(댓글 목록·댓글 수는 상세 조회에서만)
    assert list(res.data) == ['id', 'book', 'title', 'content', 'reading_date', 'created_at', 'updated_at']
    assert client.post('/api/v1/books/2/threads/', {'title': 'x'}).status_code == 400
    assert client.get('/api/v1/books/2/threads/').status_code == 405


def test_create_comment_and_detail(client):
    res = client.post('/api/v1/threads/1/comments/', {'content': '공감합니다'})
    assert res.status_code == 201
    pk = res.data['id']
    assert client.get('/api/v1/threads/1/comments/').status_code == 405

    res = client.put(f'/api/v1/comments/{pk}/', {'content': '공감합니다 ^^'})
    assert res.data['content'] == '공감합니다 ^^'
    assert client.get(f'/api/v1/comments/{pk}/').data['thread']['title']
    assert client.delete(f'/api/v1/comments/{pk}/').status_code == 204
    assert client.get(f'/api/v1/comments/{pk}/').status_code == 404


@pytest.mark.parametrize('q', ['데미안', '한강', '소년'])
def test_search_title_or_author(client, q):
    res = client.get('/api/v1/books/search/', {'q': q})
    assert res.status_code == 200 and res.data
    for book in res.data:
        assert q in book['title'] or q in book['author']


def test_search_without_query(client):
    res = client.get('/api/v1/books/search/', {'q': '  '})
    assert res.data == {'message': '검색어를 입력해주세요.'}
