from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from main.models import Book
from accounts.models import ReaderProfile


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={
            "multiple": True,
            "class": "block w-full text-sm text-[#26382E] "
                     "file:mr-4 file:rounded-lg file:border-0 "
                     "file:bg-[#E7EDE5] file:px-4 file:py-2 "
                     "file:font-semibold file:text-[#26382E] "
                     "hover:file:bg-[#DCE5D9]",
        }))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_file_clean(d, initial) for d in data]
        return single_file_clean(data, initial)


class BookForm(forms.ModelForm):
    images = MultipleFileField(
        required=False,
        label="Cover Image(s)",
    )

    class Meta:
        model = Book
        fields = [
            "title",
            "author",
            "year_published",
            "genre",
            "publisher",
            "description",
            "availability",
        ]

        widgets = {
            "description": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Write a short description...",
            }),
            "availability": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_form_fields(self)

        if "description" in self.fields:
            self.fields["description"].widget.attrs.update({
                "class": input_classes,
                "rows": 5,
                "placeholder": "Write a short description...",
            })

        if "images" in self.fields:
            self.fields["images"].widget.attrs.update({
                "class": "block w-full text-sm text-[#26382E] "
                         "file:mr-4 file:rounded-lg file:border-0 "
                         "file:bg-[#E7EDE5] file:px-4 file:py-2 "
                         "file:font-semibold file:text-[#26382E] "
                         "hover:file:bg-[#DCE5D9]",
            })


class RegisterForm(forms.Form):
    first_name = forms.CharField(
        min_length=2,
        max_length=150,
        label="First name",
        error_messages={
            "required": "First name is required.",
            "min_length": "First name must contain at least 2 characters.",
            "max_length": "First name cannot exceed 150 characters.",
        },
    )

    last_name = forms.CharField(
        min_length=2,
        max_length=150,
        label="Last name",
        error_messages={
            "required": "Last name is required.",
            "min_length": "Last name must contain at least 2 characters.",
            "max_length": "Last name cannot exceed 150 characters.",
        },
    )

    email = forms.EmailField(
        label="Email address",
        error_messages={
            "required": "Email address is required.",
            "invalid": "Enter a valid email address.",
        },
    )

    phone_number = forms.CharField(
        max_length=30,
        label="Phone number",
        error_messages={
            "required": "Phone number is required.",
            "max_length": "Phone number cannot exceed 30 characters.",
        },
    )

    password = forms.CharField(
        min_length=8,
        label="Password",
        widget=forms.PasswordInput,
        error_messages={
            "required": "Password is required.",
            "min_length": "Password must contain at least 8 characters.",
        },
    )

    password_confirm = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput,
        error_messages={
            "required": "Please confirm your password.",
        },
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email address already exists."
            )

        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email

    def clean_phone_number(self):
        phone = self.cleaned_data["phone_number"].strip()
        allowed_chars = "+-() "

        if not all(char.isdigit() or char in allowed_chars for char in phone):
            raise forms.ValidationError("Enter a valid phone number.")

        digits = "".join(char for char in phone if char.isdigit())

        if len(digits) < 7:
            raise forms.ValidationError(
                "Phone number must contain at least 7 digits."
            )

        return phone

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password:
            try:
                validate_password(password)
            except ValidationError as error:
                self.add_error("password", error)

        if password and password_confirm and password != password_confirm:
            self.add_error(
                "password_confirm",
                "Passwords do not match."
            )

        return cleaned_data


class LoginForm(forms.Form):
    email = forms.EmailField(
        label="Email address",
        error_messages={
            "required": "Email address is required.",
            "invalid": "Enter a valid email address.",
        },
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        error_messages={
            "required": "Password is required.",
        },
    )


class LoanCreateForm(forms.Form):
    reader_profile = forms.ModelChoiceField(
        queryset=ReaderProfile.objects.none(),
        label="Reader",
    )
    book = forms.ModelChoiceField(
        queryset=Book.objects.none(),
        label="Available book",
    )
    due_date = forms.DateField(
        label="Return date",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        from main.services.book_service import get_available_books

        self.fields["reader_profile"].queryset = (
            ReaderProfile.objects.select_related("user")
            .order_by("user__last_name", "user__first_name")
        )

        self.fields["book"].queryset = get_available_books()

        style_form_fields(self)


input_classes = (
    "block w-full min-h-[58px] rounded-xl "
    "border-2 border-[#C8C5B9] "
    "bg-white px-5 py-4 "
    "text-lg text-[#26382E] "
    "shadow-sm outline-none "
    "placeholder:text-[#A3A397] "
    "focus:border-[#526B58] "
    "focus:ring-4 focus:ring-[#526B58]/15 "
    "transition-all duration-200"
)


def style_form_fields(self):
    input_classes = (
        "w-full rounded-xl border border-[#EAE8E0] "
        "bg-white px-4 py-3 text-sm text-[#26382E] "
        "outline-none transition focus:border-[#526B58] "
        "focus:ring-2 focus:ring-[#E7EDE5]"
    )

    for name, field in self.fields.items():
        if isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs.update({
                "class": "h-5 w-5 cursor-pointer rounded border-[#EAE8E0] accent-[#26382E]",
            })
        elif isinstance(field.widget, (forms.FileInput, forms.ClearableFileInput)):
            field.widget.attrs.update({
                "class": "block w-full text-sm text-[#26382E] "
                         "file:mr-4 file:rounded-lg file:border-0 "
                         "file:bg-[#E7EDE5] file:px-4 file:py-2 "
                         "file:font-semibold file:text-[#26382E] "
                         "hover:file:bg-[#DCE5D9]",
            })
        elif name == "description":
            field.widget.attrs.update({
                "class": input_classes,
                "rows": 4,
            })
        else:
            field.widget.attrs.update({
                "class": input_classes,
            })