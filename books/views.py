from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Category, Book, Thread, Comment
from .serializers import (
    CategorySerializer, BookListSerializer, BookSerializer,
    ThreadListSerializer, ThreadCreateSerializer, ThreadSerializer, CommentSerializer,
)


@api_view(['GET'])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def book_list(request):
    books = Book.objects.all()
    # 추가 기능: ?category=<id> 로 카테고리별 도서만 조회
    category = request.query_params.get('category')
    if category:
        books = books.filter(category_id=category)
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def book_detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = BookSerializer(book)
    return Response(serializer.data)


@api_view(['GET'])
def book_search(request):
    q = request.query_params.get('q', '').strip()
    if not q:
        return Response({'message': '검색어를 입력해주세요.'})
    books = Book.objects.filter(Q(title__icontains=q) | Q(author__icontains=q))
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def thread_list(request):
    threads = Thread.objects.select_related('book')
    serializer = ThreadListSerializer(threads, many=True)
    return Response(serializer.data)


@api_view(['GET', 'PUT', 'DELETE'])
def thread_detail(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)

    if request.method == 'GET':
        serializer = ThreadSerializer(thread)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ThreadSerializer(thread, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    elif request.method == 'DELETE':
        thread.delete()
        # 명세 예시(그림 7)와 같은 형태. 204는 본문이 없는 게 원칙이라 클라이언트에 따라 메시지가 안 보일 수 있다.
        return Response({'message': f'thread {thread_pk} is deleted.'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
def create_thread(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = ThreadCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(book=book)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def create_comment(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    serializer = CommentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(thread=thread)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def comment_detail(request, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)

    if request.method == 'GET':
        serializer = CommentSerializer(comment)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    elif request.method == 'DELETE':
        comment.delete()
        return Response({'message': f'comment {comment_pk} is deleted.'}, status=status.HTTP_204_NO_CONTENT)
