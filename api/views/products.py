from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from api.models import Product, SearchLog
from api.serializers import ProductSerializer
from api.pagination import CustomCursorPagination
from django.core.cache import cache
from thefuzz import fuzz
from django.db.models import Q
import django_rq

def log_search(user_id, query, category_filter, results_count):
    SearchLog.objects.create(
        user_id=user_id,
        query=query,
        category_filter=category_filter,
        results_count=results_count
    )

class ProductSearchAPIView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ProductSerializer
    pagination_class = CustomCursorPagination

    def get_queryset(self):
        return Product.objects.all()

    def list(self, request, *args, **kwargs):
        query = request.query_params.get('q', '')
        if not query:
            return Response({"error": "Query parameter 'q' is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        category_filter = request.query_params.get('category_filter', '')
        q_lower = query.lower()

        # --- CACHING STRATEGY ---
        cache_key = f"search_results_{q_lower}_{category_filter.lower()}"
        scored_products = cache.get(cache_key)

        if scored_products is None:
            # Step 1: Candidate Fetching
            candidates = Product.objects.all()
            if category_filter:
                candidates = candidates.filter(category__iexact=category_filter)

            scored_products = []
            for p in candidates:
                score = 0.0
                reason = ""
                
                p_cat = p.category.lower()
                p_name = p.product_name.lower()
                p_desc = p.product_description.lower() if p.product_description else ""
                tags_lower = [t.lower() for t in p.tags]
                
                # Tier 1: Category match
                if q_lower in p_cat or fuzz.partial_ratio(q_lower, p_cat) > 85:
                    matching_tags = sum(1 for t in tags_lower if q_lower in t)
                    score = 0.8 + (min(matching_tags, 10) * 0.01) # Cap subscore
                    reason = "Category match"
                else:
                    # Tier 2: Tag match
                    exact_matches = sum(1 for t in tags_lower if q_lower == t)
                    partial_matches = sum(1 for t in tags_lower if q_lower in t and q_lower != t)
                    
                    # Fuzzy matching on tags
                    fuzzy_matches = sum(1 for t in tags_lower if fuzz.ratio(q_lower, t) > 80)
                    
                    if exact_matches > 0 or partial_matches > 0 or fuzzy_matches > 0:
                        score = 0.5 + (exact_matches * 0.1) + (partial_matches * 0.05) + (fuzzy_matches * 0.02)
                        reason = f"Tag match ({query})"
                    else:
                        # Tier 3: Name / Description match
                        if q_lower in p_name or fuzz.partial_ratio(q_lower, p_name) > 85:
                            score = 0.3
                            reason = "Name match"
                        elif q_lower in p_desc or fuzz.partial_ratio(q_lower, p_desc) > 85:
                            score = 0.2
                            reason = "Description match"
                
                if score > 0:
                    p.relevance_score = min(score, 1.0)
                    p.rank_reason = reason
                    scored_products.append(p)

            # Sort by relevance descending
            scored_products.sort(key=lambda x: x.relevance_score, reverse=True)

            # Cache the fully ranked python list of products for 15 minutes!
            cache.set(cache_key, scored_products, timeout=60 * 15)

        # Log search asynchronously
        django_rq.enqueue(
            log_search, 
            request.user.id if request.user.is_authenticated else None, 
            query, 
            category_filter, 
            len(scored_products)
        )

        # Pagination with custom Cursor-based Logic
        page = self.paginate_queryset(scored_products)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            for i, item in enumerate(data):
                item['relevance_score'] = round(page[i].relevance_score, 2)
                item['rank_reason'] = page[i].rank_reason
            return self.get_paginated_response(data)

        # Fallback
        serializer = self.get_serializer(scored_products, many=True)
        data = serializer.data
        for i, item in enumerate(data):
            item['relevance_score'] = round(scored_products[i].relevance_score, 2)
            item['rank_reason'] = scored_products[i].rank_reason
            
        return Response({
            "query": query,
            "total_results": len(scored_products),
            "results": data
        })

class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = (IsAuthenticated,)
    lookup_field = 'id'

class CategoryListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        category = self.kwargs['category']
        return Product.objects.filter(category__iexact=category)

class ProductCreateView(generics.CreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = (IsAdminUser,)
