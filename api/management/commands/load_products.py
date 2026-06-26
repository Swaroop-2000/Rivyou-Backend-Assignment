import csv
import os
from django.core.management.base import BaseCommand
from api.models import Product

class Command(BaseCommand):
    help = 'Load products from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='The path to the CSV file')

    def handle(self, *args, **kwargs):
        csv_file_path = kwargs['csv_file']
        
        if not os.path.exists(csv_file_path):
            self.stdout.write(self.style.ERROR(f'File "{csv_file_path}" does not exist.'))
            return

        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            products_to_create = []
            
            for row in reader:
                # tags are comma separated in the CSV like "5g,camera,performance"
                tags_str = row.get('tags', '')
                tags_list = [t.strip() for t in tags_str.split(',') if t.strip()]
                
                products_to_create.append(
                    Product(
                        id=row.get('id'),
                        product_name=row.get('product_name', ''),
                        product_description=row.get('product_description', ''),
                        category=row.get('category', ''),
                        tags=tags_list
                    )
                )

            # Bulk create for efficiency
            Product.objects.bulk_create(products_to_create, ignore_conflicts=True)
            
            self.stdout.write(self.style.SUCCESS(f'Successfully loaded {len(products_to_create)} products.'))
