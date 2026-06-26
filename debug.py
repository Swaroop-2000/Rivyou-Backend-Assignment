import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rivyou_search.settings')
django.setup()

from api.models import Product
from django.core.cache import cache

def debug():
    count = Product.objects.count()
    print(f"Total products in DB: {count}")
    
    cache_key = "search_results_smartphone_"
    cached = cache.get(cache_key)
    if cached is None:
        print("Cache for 'smartphone' is empty (None)")
    else:
        print(f"Cache for 'smartphone' contains {len(cached)} items")

if __name__ == '__main__':
    debug()
