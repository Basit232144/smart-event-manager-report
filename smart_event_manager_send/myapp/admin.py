from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
from django.utils.translation import gettext_lazy as _

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # Admin interface mein columns ki setting
    list_display = ('email', 'role', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)

    # User edit karte waqt jo fields nazar ayengi
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Custom Role'), {'fields': ('role',)}), # Aapka custom role field
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    # Naya user create karte waqt jo fields nazar ayengi
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'role', 'is_staff', 'is_active'),
        }),
    )

    # Filter horizontal permissions ko asaan bananay ke liye
    filter_horizontal = ('groups', 'user_permissions',)

    # IMPORTANT: Kyunki humne username remove kiya hai
    # isliye humein batana hai ke username field admin mein na dikhaye
    filter_horizontal = ('groups', 'user_permissions',)