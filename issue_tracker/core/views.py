import csv
from django.db import transaction
from django.db.models import Avg, Count, F
from django.utils.timezone import now
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .models import Issue, Comment, Label, IssueHistory
from .serializers import IssueSerializer, CommentSerializer

class IssueListCreateView(generics.ListCreateAPIView):
    queryset = Issue.objects.all()
    serializer_class = IssueSerializer
    filterset_fields = ['status', 'assignee']
class IssueDetailView(generics.RetrieveUpdateAPIView):
    queryset = Issue.objects.all()
    serializer_class = IssueSerializer
class CommentCreateView(generics.CreateAPIView):
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        serializer.save(issue_id=self.kwargs['id'])
class IssueLabelReplaceView(APIView):
    @transaction.atomic
    def put(self, request, id):
        issue = Issue.objects.get(id=id)
        issue.labels.clear()

        for name in request.data.get('labels', []):
            label, _ = Label.objects.get_or_create(name=name)
            issue.labels.add(label)

        IssueHistory.objects.create(issue=issue, action="Labels updated")
        return Response({"message": "Labels replaced"})

class BulkStatusUpdateView(APIView):

    @transaction.atomic
    def post(self, request):
        issue_ids = request.data.get('issue_ids')
        status_value = request.data.get('status')

        if not issue_ids:
            return Response(
                {"error": "issue_ids is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(issue_ids, list):
            return Response(
                {"error": "issue_ids must be a list"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if status_value not in ['open', 'in_progress', 'closed']:
            return Response(
                {"error": "Invalid status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        issues = Issue.objects.select_for_update().filter(id__in=issue_ids)

        if issues.count() != len(issue_ids):
            return Response(
                {"error": "One or more issues not found"},
                status=status.HTTP_400_BAD_REQUEST
            )

        for issue in issues:
            if issue.status == 'closed':
                return Response(
                    {"error": f"Issue {issue.id} already closed"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            issue.status = status_value
            if status_value == 'closed':
                issue.closed_at = now()
            issue.save()

        return Response({"message": "Bulk status updated successfully"})

class IssueCSVImportView(APIView):
    def post(self, request):
        file = request.FILES.get('file')   

        if not file:
            return Response(
                {"error": "CSV file is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        reader = csv.DictReader(file.read().decode('utf-8').splitlines())

        success, failed = 0, 0

        for row in reader:
            try:
                Issue.objects.create(
                    title=row.get('title'),
                    description=row.get('description')
                )
                success += 1
            except Exception:
                failed += 1

        return Response({
            "created": success,
            "failed": failed
        })

class TopAssigneesReport(APIView):
    def get(self, request):
        data = Issue.objects.values('assignee__username') \
            .annotate(total=Count('id')) \
            .order_by('-total')

        return Response(data)
class LatencyReport(APIView):
    def get(self, request):
        data = Issue.objects.filter(closed_at__isnull=False) \
            .annotate(duration=F('closed_at') - F('created_at')) \
            .aggregate(avg_time=Avg('duration'))

        return Response(data)
class IssueTimelineView(APIView):
    def get(self, request, id):
        history = IssueHistory.objects.filter(issue_id=id) \
            .values('action', 'created_at')

        return Response(history)



