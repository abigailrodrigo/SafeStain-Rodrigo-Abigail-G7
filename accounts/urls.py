from django.urls import path
from .views import (
    SignUpView, CustomLoginView, CustomLogoutView,
    ProfileUpdateView, DashboardRedirectView,
    AdminDashboardView, UserDashboardView,
    DiaryListView, DiaryCreateView, DiaryUpdateView, DiaryDeleteView,
    ProductListView, ProductCreateView,
)

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path("login/", CustomLoginView.as_view(), name="login"),
    path("logout/", CustomLogoutView.as_view(), name="logout"),
    path("profile/", ProfileUpdateView.as_view(), name="profile"),
    path("dashboard/", DashboardRedirectView.as_view(), name="dashboard_redirect"),
    path("dashboard/user/", UserDashboardView.as_view(), name="user_dashboard"),
    path("dashboard/admin/", AdminDashboardView.as_view(), name="admin_dashboard"),
    
    path("diary/", DiaryListView.as_view(), name="diary_list"),
    path("diary/new/", DiaryCreateView.as_view(), name="diary_create"),
    path("diary/<int:pk>/edit/", DiaryUpdateView.as_view(), name="diary_update"),
    path("diary/<int:pk>/delete/", DiaryDeleteView.as_view(), name="diary_delete"),

    path("products/", ProductListView.as_view(), name="product_list"),
    path("products/new/", ProductCreateView.as_view(), name="product_create"),
]