from django.urls import path
from .views import *

urlpatterns = [
    path('issues', IssueListCreateView.as_view()),
    path('issues/<int:pk>', IssueDetailView.as_view()),
    path('issues/<int:id>/comments', CommentCreateView.as_view()),
    path('issues/<int:id>/labels', IssueLabelReplaceView.as_view()),
    path('issues/bulk-status', BulkStatusUpdateView.as_view()),
    path('issues/import', IssueCSVImportView.as_view()),
    path('reports/top-assignees', TopAssigneesReport.as_view()),
    path('reports/latency', LatencyReport.as_view()),
    path('issues/<int:id>/timeline', IssueTimelineView.as_view()),
]
