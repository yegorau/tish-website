import re
from typing import Any

from django import forms
from django.utils import timezone

from tish.models import BookingRequest, Cabin


class BookingRequestForm(forms.ModelForm):
    cabin = forms.SlugField(
        max_length=64,
        required=False,
        error_messages={
            'invalid': 'Выберите домик из списка.',
            'max_length': 'Выберите домик из списка.',
        },
    )
    consent = forms.TypedChoiceField(
        choices=[('1', 'Согласие дано')],
        coerce=lambda value: value == '1',
        error_messages={
            'required': 'Подтвердите согласие на обработку персональных данных.',
            'invalid_choice': 'Подтвердите согласие на обработку персональных данных.',
        },
    )

    class Meta:
        model = BookingRequest
        fields = ['name', 'phone', 'cabin', 'check_in', 'check_out', 'guests', 'comment', 'consent']
        error_messages = {
            'name': {'required': 'Введите имя.', 'max_length': 'Имя — не более 120 символов.'},
            'phone': {'required': 'Введите телефон.', 'max_length': 'Телефон — не более 40 символов.'},
            'check_in': {'invalid': 'Укажите корректную дату заезда.'},
            'check_out': {'invalid': 'Укажите корректную дату выезда.'},
            'guests': {
                'required': 'Укажите количество гостей.',
                'invalid': 'Введите целое число гостей.',
                'min_value': 'Количество гостей должно быть больше нуля.',
                'max_value': 'Количество гостей должно быть не больше %(limit_value)s.',
            },
            'comment': {'max_length': 'Комментарий — не более 2000 символов.'},
        }

    def clean_cabin(self) -> Cabin | None:
        slug = self.cleaned_data['cabin']
        if not slug:
            return None
        cabin = Cabin.objects.published().filter(slug=slug, cabin_type__is_published=True).first()
        if cabin is None:
            raise forms.ValidationError('Выберите домик из списка.')
        return cabin

    def clean_phone(self) -> str:
        phone = self.cleaned_data['phone']
        digits = re.sub(r'[^0-9]', '', phone)
        if not re.fullmatch(r'\+?[0-9(). -]+', phone) or not 7 <= len(digits) <= 15:
            raise forms.ValidationError('Введите телефон с 7–15 цифрами, например с кодом страны.')
        return phone

    def clean(self) -> dict[str, Any]:
        data = super().clean()
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        cabin = data.get('cabin')
        guests = data.get('guests')
        if cabin is not None and guests is not None and guests > cabin.max_guests:
            self.add_error('guests', f'В выбранном домике можно разместить до {cabin.max_guests} гостей.')

        today = timezone.localdate()

        if check_in and check_in < today:
            self.add_error('check_in', 'Дата заезда не может быть в прошлом.')
        if check_out and check_out < today:
            self.add_error('check_out', 'Дата выезда не может быть в прошлом.')

        if check_in and check_out and check_out <= check_in and not self.has_error('check_out'):
            self.add_error('check_out', 'Дата выезда должна быть позже даты заезда.')
        elif check_in and not check_out and not self.has_error('check_out'):
            self.add_error('check_out', 'Укажите дату выезда или оставьте обе даты пустыми.')
        elif check_out and not check_in and not self.has_error('check_in'):
            self.add_error('check_in', 'Укажите дату заезда или оставьте обе даты пустыми.')
        return data
