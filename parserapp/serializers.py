from rest_framework import serializers
import os

ALLOWED_EXTENSIONS = ['.pdf', '.docx']
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB

class ResumeSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise serializers.ValidationError("Only PDF or DOCX allowed.")
        if value.size > MAX_FILE_SIZE:
            raise serializers.ValidationError("Max file size is 2 MB.")
        return value
