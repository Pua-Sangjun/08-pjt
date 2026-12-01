from rest_framework import serializers
from .models import Category, Book, Thread, Comment


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')


class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'cover')


class BookSerializer(serializers.ModelSerializer):
    class ThreadInBookSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('id', 'title', 'content', 'reading_date')

    category = CategorySerializer(read_only=True)
    threads = ThreadInBookSerializer(source='thread_set', many=True, read_only=True)
    num_of_threads = serializers.IntegerField(source='thread_set.count', read_only=True)

    class Meta:
        model = Book
        fields = '__all__'


class BookTitleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('title',)


class ThreadListSerializer(serializers.ModelSerializer):
    book = BookTitleSerializer(read_only=True)

    class Meta:
        model = Thread
        fields = ('id', 'title', 'book')


class CommentSerializer(serializers.ModelSerializer):
    class ThreadTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('title',)

    # 대상 게시글은 URL(thread_pk)로 정하므로 입력받지 않는다.
    thread = ThreadTitleSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'


class ThreadCreateSerializer(serializers.ModelSerializer):
    # 대상 도서는 URL(book_pk)로 정하므로 입력받지 않는다.
    book = BookTitleSerializer(read_only=True)

    class Meta:
        model = Thread
        fields = '__all__'


# 상세 조회·수정 응답: 생성 응답(F812)에 댓글 목록과 댓글 수를 더한 것(F811)
class ThreadSerializer(ThreadCreateSerializer):
    comments = CommentSerializer(source='comment_set', many=True, read_only=True)
    num_of_comments = serializers.IntegerField(source='comment_set.count', read_only=True)
