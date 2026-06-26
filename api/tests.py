from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User
from api.models import Product

@override_settings(CACHES={'default': {'BACKEND': 'django.core.cache.backends.dummy.DummyCache'}})
class ProductSearchTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_authenticate(user=self.user)

        # Create Tier 1 item (Category match)
        self.smartphone = Product.objects.create(
            id=1,
            product_name="iPhone 15",
            product_description="High-performance flagship device",
            category="Smartphones",
            tags=["camera", "5g", "performance"]
        )
        
        # Create Tier 2 item (Tag match)
        self.charger = Product.objects.create(
            id=2,
            product_name="USB-C Fast Charger",
            product_description="Fast and reliable charging",
            category="Chargers",
            tags=["fast-charging", "smartphone", "portable"]
        )

        # Create Tier 3 item (Description match)
        self.cover = Product.objects.create(
            id=3,
            product_name="Basic Back Cover",
            product_description="A sturdy cover for your smartphone",
            category="Back Covers",
            tags=["protection", "durable"]
        )

        # Create irrelevant item
        self.cable = Product.objects.create(
            id=4,
            product_name="HDMI Cable",
            product_description="Connects TV",
            category="Cables",
            tags=["tv", "hdmi"]
        )

    def test_search_smartphone_ranking(self):
        url = reverse('product-search')
        response = self.client.get(url, {'q': 'smartphone'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        results = response.data['results']
        
        # Should return exactly 3 results (omitting irrelevant HDMI cable)
        self.assertEqual(len(results), 3)
        self.assertEqual(response.data['total_results'], 3)
        
        # Check ranking order
        # 1st: iPhone 15 (Tier 1: Category match "Smartphones")
        self.assertEqual(results[0]['id'], self.smartphone.id)
        self.assertEqual(results[0]['rank_reason'], "Category match")
        
        # 2nd: Charger (Tier 2: Tag match "smartphone")
        self.assertEqual(results[1]['id'], self.charger.id)
        self.assertTrue("Tag match" in results[1]['rank_reason'])
        
        # 3rd: Cover (Tier 3: Description match "smartphone")
        self.assertEqual(results[2]['id'], self.cover.id)
        self.assertEqual(results[2]['rank_reason'], "Description match")
        
        # Check relevance scores are descending
        self.assertTrue(results[0]['relevance_score'] > results[1]['relevance_score'])
        self.assertTrue(results[1]['relevance_score'] > results[2]['relevance_score'])

    def test_search_partial_fuzzy_matching(self):
        url = reverse('product-search')
        # "smrtphone" is a typo, should still match via fuzzy logic
        response = self.client.get(url, {'q': 'smrtphone'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results']
        
        self.assertTrue(len(results) > 0)
        # Assuming the fuzzy match threshold is hit
        self.assertEqual(results[0]['id'], self.smartphone.id)

class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='reguser', password='password123')
        self.admin = User.objects.create_superuser(username='adminuser', email='admin@test.com', password='password123')
        
    def test_unauthenticated_search_fails(self):
        url = reverse('product-search')
        response = self.client.get(url, {'q': 'smartphone'})
        # Should be 401 Unauthorized because no token is provided
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
    def test_authenticated_search_succeeds(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('product-search')
        response = self.client.get(url, {'q': 'smartphone'})
        # Should be 200 OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_regular_user_cannot_create_product(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('product-create')
        data = {
            "product_name": "Test Item",
            "category": "Smartphones"
        }
        response = self.client.post(url, data, format='json')
        # Should be 403 Forbidden because user is not an admin
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_user_can_create_product(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse('product-create')
        data = {
            "product_name": "Test Item",
            "category": "Smartphones"
        }
        response = self.client.post(url, data, format='json')
        # Should be 201 Created because user is an admin
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
