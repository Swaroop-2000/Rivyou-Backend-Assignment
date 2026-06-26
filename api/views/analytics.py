from rest_framework import generics, views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Count
from api.models import SearchLog
from api.serializers import SearchLogSerializer

class UserSearchHistoryView(generics.ListAPIView):
    """
    Returns the search history for the currently authenticated user.
    """
    serializer_class = SearchLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SearchLog.objects.filter(user=self.request.user).order_by('-created_at')[:20]

class TopSearchesView(views.APIView):
    """
    Returns the top most searched queries globally. Admin only.
    """
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        top_queries = SearchLog.objects.values('query').annotate(
            search_count=Count('query')
        ).order_by('-search_count')[:10]
        
        return Response(top_queries, status=status.HTTP_200_OK)
