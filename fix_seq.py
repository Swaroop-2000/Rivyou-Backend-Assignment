from django.db import connection

def run():
    with connection.cursor() as cursor:
        cursor.execute("SELECT setval('api_product_id_seq', (SELECT MAX(id) FROM api_product));")
        print("Sequence reset successfully!")

if __name__ == '__main__':
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rivyou_search.settings')
    django.setup()
    run()
