from django import forms
from .models import Event
from datetime import date

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        
        fields = ['title', 'description', 'date', 'location', 'image', 'time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control' , 'min': date.today().isoformat()}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows':4}),
        }