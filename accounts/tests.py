from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
 
from .models import DiaryEntry, Product
 
CustomUser = get_user_model()
 
 
class SafeStainHardeningTests(TestCase):
    def setUp(self):
        self.user_password = "StrongPassword123!"
        self.user = CustomUser.objects.create_user(
            username="alice",
            email="alice@example.com",
            password=self.user_password,
            role=CustomUser.Role.USER,
            skin_type="Combination",
            skin_triggers="fragrance",
        )
        self.other_user = CustomUser.objects.create_user(
            username="bob",
            email="bob@example.com",
            password=self.user_password,
            role=CustomUser.Role.USER,
            skin_type="Oily",
            skin_triggers="alcohol",
        )
        self.admin = CustomUser.objects.create_user(
            username="admin",
            email="admin@example.com",
            password=self.user_password,
            role=CustomUser.Role.ADMIN,
        )
        self.alice_diary = DiaryEntry.objects.create(
            user=self.user,
            skin_rating="Happy",
        )
        self.bob_diary = DiaryEntry.objects.create(
            user=self.other_user,
            skin_rating="Sad",
        )
        self.product = Product.objects.create(
            name="Gentle Cleanser",
            brand="SafeBrand",
            ingredients="Aqua, Glycerin",
            safety_result="Green",
        )
 
    # 1. Login required on a core view
    def test_diary_list_requires_login(self):
        response = self.client.get(reverse("diary_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)
 
    # 2. Valid input: authenticated user can create a diary entry
    def test_diary_create_valid_input(self):
        self.client.login(username="alice", password=self.user_password)
        response = self.client.post(
            reverse("diary_create"),
            {"skin_rating": "Okay"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            DiaryEntry.objects.filter(user=self.user, skin_rating="Okay").exists()
        )
 
    # 3. Invalid input: invalid skin_rating is rejected by form validation
    def test_diary_create_invalid_input(self):
        self.client.login(username="alice", password=self.user_password)
        initial_count = DiaryEntry.objects.count()
        response = self.client.post(
            reverse("diary_create"),
            {"skin_rating": "NotARealRating"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(DiaryEntry.objects.count(), initial_count)
 
    # 4. Blocked access to another user's record (GET edit)
    def test_user_cannot_access_other_users_diary_edit(self):
        self.client.login(username="alice", password=self.user_password)
        response = self.client.get(reverse("diary_update", args=[self.bob_diary.pk]))
        self.assertIn(response.status_code, (403, 404))
 
    # 5. Blocked access to another user's record (POST edit)
    def test_user_cannot_modify_other_users_diary(self):
        self.client.login(username="alice", password=self.user_password)
        response = self.client.post(
            reverse("diary_update", args=[self.bob_diary.pk]),
            {"skin_rating": "Happy"},
        )
        self.assertIn(response.status_code, (403, 404))
        self.bob_diary.refresh_from_db()
        self.assertEqual(self.bob_diary.skin_rating, "Sad")
 
    # 6. Role check: non-admin cannot access admin dashboard
    def test_non_admin_blocked_from_admin_dashboard(self):
        self.client.login(username="alice", password=self.user_password)
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(response.status_code, 403)
 
    # 7. Role check: admin can access product creation view
    def test_admin_can_access_product_create(self):
        self.client.login(username="admin", password=self.user_password)
        response = self.client.get(reverse("product_create"))
        self.assertEqual(response.status_code, 200)
 
    # 8. Search filtering on product list
    def test_product_search_filters_by_safety_rating(self):
        Product.objects.create(
            name="Harsh Scrub",
            brand="RoughCo",
            ingredients="Walnut Shell",
            safety_result="Red",
        )
        self.client.login(username="alice", password=self.user_password)
        response = self.client.get(reverse("product_list"), {"safety": "Green"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gentle Cleanser")
        self.assertNotContains(response, "Harsh Scrub")