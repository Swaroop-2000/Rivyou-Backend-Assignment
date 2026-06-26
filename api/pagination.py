import base64
import json
from rest_framework.pagination import BasePagination
from rest_framework.response import Response
from rest_framework.utils.urls import replace_query_param, remove_query_param

class CustomCursorPagination(BasePagination):
    """
    A custom cursor-based pagination tailored specifically for in-memory python lists 
    (like our fuzzy matched and manually ranked search results), instead of relying 
    strictly on database-level QuerySet ordering.
    """
    page_size = 20

    def paginate_queryset(self, queryset, request, view=None):
        self.request = request
        self.count = len(queryset)
        
        cursor_str = request.query_params.get('cursor', None)
        offset = 0
        if cursor_str:
            try:
                decoded = base64.b64decode(cursor_str).decode('utf-8')
                offset = json.loads(decoded).get('offset', 0)
            except Exception:
                offset = 0
                
        self.offset = offset
        self.limit = self.page_size
        self.has_next = (offset + self.limit) < self.count
        self.has_previous = offset > 0
        
        # Paginate python list
        return queryset[offset:offset + self.limit]

    def _encode_cursor(self, offset):
        data = json.dumps({'offset': offset}).encode('utf-8')
        return base64.b64encode(data).decode('utf-8')

    def get_next_link(self):
        if not self.has_next:
            return None
        next_offset = self.offset + self.limit
        cursor = self._encode_cursor(next_offset)
        url = self.request.build_absolute_uri()
        url = remove_query_param(url, 'page')
        return replace_query_param(url, 'cursor', cursor)

    def get_previous_link(self):
        if not self.has_previous:
            return None
        prev_offset = max(0, self.offset - self.limit)
        cursor = self._encode_cursor(prev_offset)
        url = self.request.build_absolute_uri()
        url = remove_query_param(url, 'page')
        return replace_query_param(url, 'cursor', cursor)

    def get_paginated_response(self, data):
        return Response({
            'total_results': self.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
