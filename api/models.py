from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    product_name = models.CharField(max_length=255)
    product_description = models.TextField(blank=True, null=True)
    category = models.CharField(max_length=100, db_index=True)
    tags = models.JSONField(default=list)

    def __str__(self):
        return self.product_name

class SearchLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    query = models.CharField(max_length=255)
    category_filter = models.CharField(max_length=100, blank=True, null=True)
    results_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.query} - {self.results_count} results"
