import csv
import io
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer
from .models import User
from Machine_test.core.decorators import api_view

@api_view(["POST"])
def add_user_data(request):
    file = request.FILES.get("file")

    if not file:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    if not file.name.endswith(".csv"):
        return Response({"error": "Only CSV files are allowed"}, status=status.HTTP_400_BAD_REQUEST)

    decoded_file = file.read().decode("utf-8")
    io_string = io.StringIO(decoded_file)
    reader = csv.DictReader(io_string)

    saved_count, rejected_count = 0, 0
    errors = []

    for idx, row in enumerate(reader, start=1):
        serializer = UserSerializer(data=row)
        if serializer.is_valid():
            try:
                serializer.save()
                saved_count += 1
            except Exception:
                rejected_count += 1
                errors.append({"row": idx, "errors": {"email": "Duplicate email"}})
        else:
            rejected_count += 1
            errors.append({"row": idx, "errors": serializer.errors})

    return Response({
        "saved_records": saved_count,
        "rejected_records": rejected_count,
        "errors": errors,
    })
