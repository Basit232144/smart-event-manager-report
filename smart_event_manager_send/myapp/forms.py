from django import forms
from .models import User

class ProRegistrationForm(forms.ModelForm):
    # Naye fields jo model mein nahi hain lekin form mein chahiye
    full_name = forms.CharField(
        max_length=100, 
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name', 'class': 'form-control rounded-pill'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-control rounded-pill'})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password', 'class': 'form-control rounded-pill'})
    )

    class Meta:
        model = User
        fields = ['email', 'role', 'password'] # Model ke fields
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'Email Address', 'class': 'form-control rounded-pill'}),
            'role': forms.Select(attrs={'class': 'form-select rounded-pill'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # Password matching check
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match!")
        return cleaned_data