from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
 
from .forms import (
    CustomUserCreationForm,
    DiaryEntryForm,
    ProductSearchForm,
    ProfileUpdateForm,
)
from .models import CustomUser, DiaryEntry, Product
 
 
class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")
 
 
class CustomLoginView(LoginView):
    template_name = "registration/login.html"
 
 
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("login")
 
 
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("dashboard_redirect")
 
    def get_object(self):
        return self.request.user
 
 
class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "registration/admin_dashboard.html"
 
    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN
 
 
class UserDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "registration/user_dashboard.html"
 
    def test_func(self):
        return self.request.user.role == CustomUser.Role.USER
 
 
class DashboardRedirectView(LoginRequiredMixin, TemplateView):
    def get(self, request, *args, **kwargs):
        if request.user.role == CustomUser.Role.ADMIN:
            return redirect("admin_dashboard")
        return redirect("user_dashboard")
 
 
class DiaryListView(LoginRequiredMixin, ListView):
    model = DiaryEntry
    template_name = "registration/diary_list.html"
    context_object_name = 'entries'
 
    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user).select_related('user').order_by('-entry_date')
 
 
class DiaryCreateView(LoginRequiredMixin, CreateView):
    model = DiaryEntry
    form_class = DiaryEntryForm
    template_name = "registration/diary_form.html"
    success_url = reverse_lazy('diary_list')
 
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Diary entry saved successfully.")
        return super().form_valid(form)
 
 
class DiaryUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = DiaryEntry
    form_class = DiaryEntryForm
    template_name = "registration/diary_form.html"
    success_url = reverse_lazy('diary_list')
 
    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user)
 
    def test_func(self):
        entry = self.get_object()
        return entry.user == self.request.user
 
    def form_valid(self, form):
        messages.success(self.request, "Diary entry updated successfully.")
        return super().form_valid(form)
 
 
class DiaryDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = DiaryEntry
    template_name = "registration/diary_confirm_delete.html"
    success_url = reverse_lazy('diary_list')
 
    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user)
 
    def test_func(self):
        entry = self.get_object()
        return entry.user == self.request.user
 
    def form_valid(self, form):
        messages.success(self.request, "Diary entry deleted successfully.")
        return super().form_valid(form)
 
 
class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = "registration/product_list.html"
    context_object_name = 'products'
 
    def get_queryset(self):
        query = self.request.GET.get('query')
        safety = self.request.GET.get('safety')
 
        products = Product.objects.all()
        if query:
            products = products.filter(Q(name__icontains=query) | Q(brand__icontains=query))
        if safety:
            products = products.filter(safety_result=safety)
        return products
 
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = ProductSearchForm(self.request.GET)
        return context
 
 
class ProductCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Product
    fields = ('name', 'brand', 'ingredients', 'safety_result')
    template_name = "registration/product_form.html"
    success_url = reverse_lazy('product_list')
 
    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN
 
    def form_valid(self, form):
        messages.success(self.request, "Product added successfully.")
        return super().form_valid(form)