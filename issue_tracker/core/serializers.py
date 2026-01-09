from rest_framework import serializers
from .models import Issue, Comment, Label

class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = ['id', 'name']


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'author', 'body', 'created_at']

    def validate_body(self, value):
        if not value.strip():
            raise serializers.ValidationError("Comment body cannot be empty")
        return value


class IssueSerializer(serializers.ModelSerializer):
    labels = LabelSerializer(many=True, read_only=True)

    class Meta:
        model = Issue
        fields = '__all__'
        read_only_fields = ['version', 'created_at']

    def update(self, instance, validated_data):
        request_version = self.context['request'].data.get('version')
        if request_version != instance.version:
            raise serializers.ValidationError("Version conflict detected")

        instance.version += 1
        return super().update(instance, validated_data)
