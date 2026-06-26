from django.urls import path
from api.views.auth import RegisterView, CustomTokenObtainPairView, LogoutView
from api.views.products import ProductSearchAPIView, ProductDetailView, CategoryListView, ProductCreateView
from api.views.analytics import UserSearchHistoryView, TopSearchesView

urlpatterns = [
    # Auth
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    
    # Products
    path('products/', ProductCreateView.as_view(), name='product-create'),
    path('products/search/', ProductSearchAPIView.as_view(), name='product-search'),
    path('products/<int:id>/', ProductDetailView.as_view(), name='product-detail'),
    path('products/category/<str:category>/', CategoryListView.as_view(), name='category-list'),

    # Analytics
    path('analytics/history/', UserSearchHistoryView.as_view(), name='search-history'),
    path('analytics/top-searches/', TopSearchesView.as_view(), name='top-searches'),
]
