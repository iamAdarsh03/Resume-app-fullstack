import os
import hashlib
import pdfplumber
from docx import Document

from django.conf import settings
from django.db import connection
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import ResumeSerializer
from .utils.name_extractor import extract_candidate_name
from .utils.basic_extractor import extract_email, extract_phone
from .utils.skills_extractor import extract_skills
from .utils.ats_score import calculate_ats_score

from django.http import FileResponse, Http404

from parserapp.ai_utils import extract_name_with_gemini




class ResumeUploadView(APIView):
    """
    Upload resume → extract text → parse info → save using RAW SQL
    """

    print("📥 ResumeUploadView POST hit")


    def post(self, request):
        serializer = ResumeSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = serializer.validated_data["file"]

        # 1️⃣ Save file manually
        file_path = os.path.join("resumes", uploaded_file.name)
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, "wb+") as f:
            for chunk in uploaded_file.chunks():
                f.write(chunk)

        # 2️⃣ Compute file hash (DUPLICATE CHECK)
        def generate_file_hash(path):
            sha256 = hashlib.sha256()
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256.update(chunk)
            return sha256.hexdigest()

        file_hash = generate_file_hash(full_path)

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM parserapp_resume WHERE file_hash = %s",
                [file_hash],
            )
            if cursor.fetchone():
                return Response(
                    {"error": "Duplicate resume detected"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # 3️⃣ Extract text
        extracted_text = ""
        ext = os.path.splitext(uploaded_file.name)[1].lower()

        if ext == ".pdf":
            with pdfplumber.open(full_path) as pdf:
                for page in pdf.pages:
                    extracted_text += page.extract_text() or ""

        elif ext == ".docx":
            doc = Document(full_path)
            for para in doc.paragraphs:
                extracted_text += para.text + "\n"

        else:
            return Response(
                {"error": "Unsupported file format"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Image-only PDF check
        if ext == ".pdf" and not extracted_text.strip():
            return Response(
                {"error": "PDF appears to be image-only, cannot extract text"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        print("📄 Extracted text length:", len(extracted_text))
        print("📄 Extracted text preview:", extracted_text[:200])


        # 4️⃣ Parse fields
        # 4️⃣ Parse fields
        name, name_source = extract_candidate_name(extracted_text)

        print("🧠 Rule-based name:", name)
        print("🧠 Rule-based source:", name_source)


        # 🔁 AI fallback using Gemini
        if not name or name.lower() in ["resume", "not found", "unknown"]:

            print("🤖 AI parsing enabled:", settings.ENABLE_AI_NAME_PARSING)


            ai_name = extract_name_with_gemini(extracted_text)

            if ai_name:
                name = ai_name
                name_source = "ai"
            else:
                name_source = "unknown"

        print("✅ Final name:", name)
        print("✅ Final name_source:", name_source)

        email = extract_email(extracted_text) or "Not Found"
        phone = extract_phone(extracted_text) or "Not Found"
        skills_list = extract_skills(extracted_text)

        if isinstance(skills_list, list):
            skills = ", ".join(skills_list)
        else:
            skills = skills_list or "Not Found"

        score = calculate_ats_score(extracted_text) or 0

        # 5️⃣ Save using RAW SQL
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO parserapp_resume
                (
                    file,
                    uploaded_at,
                    extracted_text,
                    email,
                    name,
                    phone,
                    skills,
                    score,
                    name_source,
                    file_hash,
                    parse_status
                )
                VALUES (%s, CURRENT_TIMESTAMP, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                [
                    file_path,
                    extracted_text,
                    email,
                    name,
                    phone,
                    skills,
                    score,
                    name_source,
                    file_hash,
                    "success",
                ],
            )



        return Response(
            {
                "message": "Resume uploaded and parsed successfully",
                "data": {
                    "file": file_path,
                    "name": name,
                    "name_source": name_source,
                    "email": email,
                    "phone": phone,
                    "skills": skills,
                    "score": score,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class ResumeListView(APIView):
    """
    List resumes with pagination + search + filters + sorting
    """

    def get(self, request):
        page = int(request.GET.get("page", 1))
        page_size = 5
        offset = (page - 1) * page_size

        search = request.GET.get("search", "").strip()
        skill = request.GET.get("skill", "").strip()
        min_score = request.GET.get("min_score", "").strip()
        name_source = request.GET.get("name_source", "").strip()
        ordering = request.GET.get("ordering", "-uploaded_at")

        query = """
            SELECT id, file, name, email, phone, skills, score, name_source, uploaded_at
            FROM parserapp_resume
            WHERE 1=1
        """

        params = []

        # 🔍 Search
        if search:
            query += """
                AND (
                    name LIKE %s
                    OR email LIKE %s
                    OR skills LIKE %s
                )
            """
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

        # 🎯 Skill filter
        if skill:
            query += " AND skills LIKE %s"
            params.append(f"%{skill}%")

        # 📊 Score filter
        if min_score:
            query += " AND score >= %s"
            params.append(min_score)

        # 🤖 Name source filter
        if name_source:
            query += " AND name_source = %s"
            params.append(name_source)

        # 🔃 Sorting (safe whitelist)
        allowed_ordering = {
            "uploaded_at": "uploaded_at ASC",
            "-uploaded_at": "uploaded_at DESC",
            "score": "score ASC",
            "-score": "score DESC",
        }

        order_clause = allowed_ordering.get(ordering, "uploaded_at DESC")

        query += f" ORDER BY {order_clause} LIMIT %s OFFSET %s"
        params.extend([page_size, offset])

        with connection.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()

        results = []
        for row in rows:
            results.append(
                {
                    "id": row[0],
                    "file": row[1],
                    "name": row[2],
                    "email": row[3],
                    "phone": row[4],
                    "skills": row[5],
                    "score": row[6],
                    "name_source": row[7],
                    "uploaded_at": row[8].strftime("%Y-%m-%d %H:%M:%S"),
                }
            )

        return Response(
            {
                "page": page,
                "page_size": page_size,
                "ordering": ordering,
                "filters": {
                    "search": search,
                    "skill": skill,
                    "min_score": min_score,
                    "name_source": name_source,
                },
                "results": results,
            },
            status=status.HTTP_200_OK,
        )


class ResumeDetailView(APIView):
    """
    Single resume details
    """

    def get(self, request, pk):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file, extracted_text, name, name_source, email, phone, skills, score, uploaded_at
                FROM parserapp_resume
                WHERE id = %s
                """,
                [pk],
            )
            row = cursor.fetchone()

        if not row:
            return Response({"error": "Resume not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response(
            {
                "id": row[0],
                "file": row[1],
                "file_download_url": request.build_absolute_uri(
                    f"/api/resume/{pk}/download/"
                ),
                "extracted_text": row[2],
                "name": row[3],
                "name_source": row[4],
                "email": row[5],
                "phone": row[6],
                "skills": row[7],
                "score": row[8],
                "uploaded_at": row[9].strftime("%Y-%m-%d %H:%M:%S"),
            },
            status=status.HTTP_200_OK,
        )


class ResumeFileDownloadView(APIView):
    def get(self, request, pk):
        from django.db import connection
        from django.http import FileResponse, Http404
        from django.conf import settings
        import os

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT file FROM parserapp_resume WHERE id = %s",
                [pk]
            )
            row = cursor.fetchone()

        if not row:
            raise Http404("Resume not found")

        file_path = os.path.join(settings.MEDIA_ROOT, row[0])

        if not os.path.exists(file_path):
            raise Http404("File not found")

        return FileResponse(open(file_path, "rb"), as_attachment=True)



class ResumeParsingStatsView(APIView):
    """
    Shows how names were extracted (rule vs AI)
    """

    def get(self, request):
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) AS total,
                    SUM(CASE WHEN name_source='rule' THEN 1 ELSE 0 END) AS rule_count,
                    SUM(CASE WHEN name_source='ai' THEN 1 ELSE 0 END) AS ai_count,
                    SUM(CASE WHEN name_source='unknown' THEN 1 ELSE 0 END) AS unknown_count
                FROM parserapp_resume
            """)

            row = cursor.fetchone()

        return Response({
            "total_resumes": row[0],
            "rule_based": row[1],
            "ai_based": row[2],
            "unknown": row[3],
        })

