from django import forms
from .models import Booking, Table

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['table', 'date', 'time', 'guests', 'name', 'phone', 'email', 'comment']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        table = cleaned_data.get('table')
        date = cleaned_data.get('date')
        time = cleaned_data.get('time')
        if table and date and time:
            if Booking.objects.filter(table=table, date=date, time=time).exists():
                raise forms.ValidationError("Этот столик уже забронирован на выбранное время.")
        return cleaned_data