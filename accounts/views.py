from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, TemplateView, ListView, DeleteView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from .forms import CustomUserCreationForm, ProfileUpdateForm, DiaryEntryForm
from .models import CustomUser, DiaryEntry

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
        return DiaryEntry.objects.filter(user=self.request.user).order_by('-entry_date')

class DiaryCreateView(LoginRequiredMixin, CreateView):
    model = DiaryEntry
    form_class = DiaryEntryForm
    template_name = "registration/diary_form.html"
    success_url = reverse_lazy('diary_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class DiaryUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = DiaryEntry
    form_class = DiaryEntryForm
    template_name = "registration/diary_form.html"
    success_url = reverse_lazy('diary_list')

    def test_func(self):
        entry = self.get_object()
        return entry.user == self.request.user

class DiaryDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = DiaryEntry
    template_name = "registration/diary_confirm_delete.html"
    success_url = reverse_lazy('diary_list')

    def test_func(self):
        entry = self.get_object()
        return entry.user == self.request.user